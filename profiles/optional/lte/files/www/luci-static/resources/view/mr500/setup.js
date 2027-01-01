// SPDX-License-Identifier: GPL-2.0-only
'use strict';
'require form';
'require fs';
'require rpc';
'require uci';
'require ui';
'require view';

const configs = ['dhcp', 'firewall', 'mwan3', 'network', 'umdns', 'wireless'];
const reserved = ['loopback', 'lan', 'wan', 'wan6', 'wwan0'];
const secure = ['psk2', 'psk2+ccmp', 'sae', 'sae-mixed'];

const dump = rpc.declare({ object: 'network.interface', method: 'dump', expect: { interface: [] } });
const failover = rpc.declare({ object: 'mwan3', method: 'status', params: ['section'], expect: { interfaces: {} } });
const revert = rpc.declare({ object: 'uci', method: 'revert', params: ['config'] });

const enabled = (section) => section != null && section.disabled !== '1' && section.auto !== '0';
const band = (radio) => radio.band === '2g' ? '2.4 GHz' : '5 GHz';

// Find the parts this page manages. A setup it does not fully understand is refused, never guessed.
function survey() {
	const sections = (config, type) => uci.sections(config, type);
	const zone = (name) => sections('firewall', 'zone').filter((s) => s.name === name);
	const interfaces = sections('network', 'interface');
	const wifi = sections('wireless', 'wifi-iface');
	const radios = sections('wireless', 'wifi-device');
	const stas = wifi.filter((s) => s.mode === 'sta');
	const relays = interfaces.filter((s) => s.proto === 'relay');
	const find = (name) => interfaces.find((s) => s['.name'] === name);

	const now = {
		radios, sta: stas[0], relay: relays[0], lan: find('lan'), sim: find('wwan0'),
		uplink: L.toArray(stas[0]?.network)[0] ?? 'wwan',
		aps: radios.map((radio) => wifi.filter((s) =>
			s.device === radio['.name'] && s.mode === 'ap' && L.toArray(s.network).includes('lan'))),
		zones: { lan: zone('lan')[0], wan: zone('wan')[0] }
	};
	const uplink = find(now.uplink);
	const refuse = [
		[now.lan?.proto !== 'static', _('the LAN has no static address')],
		[now.sim?.proto !== 'ncm', _('the SIM connection is not the default one')],
		[radios.length !== 2 || new Set(radios.map(band)).size !== 2, _('the two radios were not found')],
		[stas.length > 1, _('there is more than one Wi-Fi client')],
		[now.aps.some((list) => list.length > 1), _('a radio has more than one access point for the LAN')],
		[relays.length > 1, _('there is more than one bridge')],
		[reserved.includes(now.uplink) || L.toArray(stas[0]?.network).length > 1, _('the Wi-Fi client shares the interface of another connection')],
		[uplink != null && (uplink.proto !== 'dhcp' || uplink.device != null), _('the interface of the Wi-Fi client is not a plain DHCP client')],
		[now.relay != null && L.toArray(now.relay.network).sort().join() !== ['lan', now.uplink].sort().join(), _('the bridge connects other networks')],
		[zone('lan').length !== 1 || zone('wan').length !== 1, _('the firewall zones were changed')],
		[!L.toArray(now.zones.lan?.network).includes('lan'), _('the LAN is not in its firewall zone')],
		[uci.get('dhcp', 'lan', 'interface') !== 'lan', _('the LAN has no DHCP section')],
		[['wan', now.uplink, 'wwan0'].some((name) => uci.get('mwan3', name) == null), _('a connection is missing in mwan3')]
	].find(([wrong]) => wrong);
	now.refused = refuse?.[1];

	const joined = enabled(now.sta) && enabled(radios.find((s) => s['.name'] === now.sta.device));
	now.mode = joined ? (enabled(now.relay) ? 'extend' : enabled(now.sim) ? 'both' : 'wifi') : 'sim';
	return now;
}

function member(config, section, name, wanted) {
	const others = L.toArray(uci.get(config, section, 'network')).filter((n) => n !== name);
	uci.set(config, section, 'network', wanted ? [...others, name] : others);
}

// Encryption for joining a scanned network. Without a scan result the client accepts WPA2 and WPA3.
function cipher(encryption) {
	if (encryption == null)
		return 'sae-mixed';
	if (!encryption.enabled)
		return 'none';
	const kinds = L.toArray(encryption.authentication);
	if (!L.toArray(encryption.wpa).some((version) => version >= 2))
		return null;
	return kinds.includes('sae') ? (kinds.includes('psk') ? 'sae-mixed' : 'sae') : kinds.includes('psk') ? 'psk2' : null;
}

/*
 * want: mode, name, password, address, country, wps, apn and, for a new network to join,
 * home = { device, ssid, encryption, key }. Everything not named here stays as it is.
 */
function configure(now, want) {
	const extend = want.mode === 'extend', client = want.mode !== 'sim';
	uci.unset('network', 'lan', 'disabled');
	uci.unset('network', 'lan', 'auto');

	for (const [i, radio] of now.radios.entries()) {
		const ap = now.aps[i][0]?.['.name'] ?? uci.add('wireless', 'wifi-iface');
		uci.unset('wireless', radio['.name'], 'disabled');
		uci.set('wireless', radio['.name'], 'country', want.country);
		uci.unset('wireless', ap, 'disabled');
		if (!now.aps[i].length) {
			uci.set('wireless', ap, 'device', radio['.name']);
			uci.set('wireless', ap, 'mode', 'ap');
			uci.set('wireless', ap, 'network', 'lan');
		}
		uci.set('wireless', ap, 'ssid', want.name);
		uci.set('wireless', ap, 'key', want.password);
		if (!secure.includes(now.aps[i][0]?.encryption))
			uci.set('wireless', ap, 'encryption', 'sae-mixed');
		// WPS cannot hand out a WPA3-only network.
		if (want.wps === '1' && now.aps[i][0]?.encryption !== 'sae')
			uci.set('wireless', ap, 'wps_pushbutton', '1');
		else
			uci.unset('wireless', ap, 'wps_pushbutton');
	}

	let sta = now.sta?.['.name'];
	if (client && want.home) {
		if (sta)
			uci.remove('wireless', sta);
		sta = uci.add('wireless', 'wifi-iface');
		uci.set('wireless', sta, 'mode', 'sta');
		uci.set('wireless', sta, 'network', now.uplink);
		for (const [option, value] of Object.entries(want.home))
			uci.set('wireless', sta, option, value);
	}
	// While its network is missing, a Wi-Fi client keeps the access point of the same radio off the air.
	if (sta && client)
		uci.unset('wireless', sta, 'disabled');
	else if (sta)
		uci.set('wireless', sta, 'disabled', '1');

	if (client) {
		if (uci.get('network', now.uplink) == null) {
			uci.add('network', 'interface', now.uplink);
			uci.set('network', now.uplink, 'proto', 'dhcp');
		}
		uci.unset('network', now.uplink, 'disabled');
		uci.unset('network', now.uplink, 'auto');
		// An Ethernet cable in the WAN port (0) comes first, then Wi-Fi, then the SIM (20).
		if (!extend)
			uci.set('network', now.uplink, 'metric', '10');
		uci.set('network', 'wwan0', 'metric', '20');
	}
	// mwan3 moves the devices between these. A bridge has no other way out, and the router itself must not use the SIM then.
	for (const [name, on] of [['wan', true], ...(uci.get('mwan3', 'wan6') ? [['wan6', true]] : []), [now.uplink, client], ['wwan0', want.mode !== 'wifi']])
		uci.set('mwan3', name, 'enabled', on && !extend ? '1' : '0');
	member('firewall', now.zones.lan['.name'], now.uplink, extend);
	member('firewall', now.zones.wan['.name'], now.uplink, !extend);

	let relay = now.relay?.['.name'];
	if (extend && !relay) {
		relay = uci.add('network', 'interface', 'repeater');
		uci.set('network', relay, 'proto', 'relay');
		uci.set('network', relay, 'network', ['lan', now.uplink]);
		uci.set('network', relay, 'ipaddr_network', now.uplink);
	}
	if (relay) {
		uci.unset('network', relay, 'auto');
		if (extend)
			uci.unset('network', relay, 'disabled');
		else
			uci.set('network', relay, 'disabled', '1');
		member('firewall', now.zones.lan['.name'], relay, extend);
	}
	for (const section of uci.sections('umdns', 'umdns'))
		member('umdns', section['.name'], now.uplink, extend);

	if (extend) {
		uci.set('dhcp', 'lan', 'ignore', '1');
		return;
	}
	uci.unset('dhcp', 'lan', 'ignore');
	if (want.address !== address(now)) {
		uci.set('network', 'lan', 'ipaddr', `${want.address}/24`);
		uci.unset('network', 'lan', 'netmask');
	}
	if (want.mode === 'wifi') {
		uci.set('network', 'wwan0', 'disabled', '1');
	} else {
		uci.unset('network', 'wwan0', 'disabled');
		uci.unset('network', 'wwan0', 'auto');
		uci.set('network', 'wwan0', 'apn', want.apn ?? '');
	}
}

const address = (now) => L.toArray(now.lan?.ipaddr)[0]?.split('/')[0];
// A private address that a /24 network can give to one device.
const usable = (ip) => /^(10\.\d+|172\.(1[6-9]|2\d|3[01])|192\.168)\.\d+\.\d+$/.test(ip) &&
	ip.split('.').every((part) => +part < 256 && String(+part) === part) && +ip.split('.')[3] % 255 !== 0;
const number = (ip) => ip.split('.').reduce((sum, part) => sum * 256 + +part, 0);
const overlaps = (ip, { address: other, mask }) => {
	const size = 2 ** (32 - Math.min(mask, 24));
	return Math.floor(number(ip) / size) === Math.floor(number(other) / size);
};

// The search runs on the router and may cut off this browser for some seconds, so ask for its result until it is there.
function search(radios) {
	const end = Date.now() + 60000;
	const collect = () => new Promise((done) => setTimeout(done, 3000)).then(() => fs.read('/var/run/mr500-scan')).catch((error) => {
		if (Date.now() > end)
			throw error;
		return collect();
	});
	return L.resolveDefault(fs.exec('/usr/sbin/mr500-scan')).then(collect).then((text) => text.trim().split('\n').flatMap((line) => {
		const [, name, json] = line.match(/^(\S+) (.*)$/), best = new Map();
		for (const bss of L.toArray(JSON.parse(json).results))
			if (bss.ssid && cipher(bss.encryption) && !(best.get(bss.ssid)?.signal >= bss.signal))
				best.set(bss.ssid, { ...bss, radio: radios.find((radio) => radio['.name'] === name) });
		return [...best.values()];
	}).sort((a, b) => b.signal - a.signal));
}

const modes = {
	both: [_('Wi-Fi with the SIM as backup'), _('Uses an existing Wi-Fi network and switches to the SIM when that Wi-Fi or its Internet is gone.')],
	wifi: [_('Wi-Fi only'), _('Uses an existing Wi-Fi network. The SIM stays off.')],
	sim: [_('SIM only'), _('Works anywhere with mobile coverage. No other network is needed.')],
	extend: [_('Extend the home network'), _('All devices stay in the network of the home router, for example for smart home devices. There is no SIM backup for them.')]
};

function status(now, links, tracked, plan) {
	const names = { wan: _('Ethernet cable'), [now.uplink]: _('Wi-Fi'), wwan0: _('SIM') };
	// The address of the SIM belongs to a child of its interface, wwan0_4.
	const online = links.map((link) => ({ ...link, interface: link.interface.replace(/_[46]$/, '') })).filter((link) => names[link.interface] && link.up &&
		link.route?.some((route) => route.target === '0.0.0.0' && route.mask === 0));
	const dead = (name) => tracked[name]?.status === 'offline';
	const first = online.filter((link) => !dead(link.interface)).sort((a, b) => (a.metric ?? 0) - (b.metric ?? 0))[0];
	const row = (label, value) => E('tr', { 'class': 'tr' }, [
		E('td', { 'class': 'td left', 'width': '33%' }, [label]), E('td', { 'class': 'td left' }, [value])
	]);
	const state = (name, on, detail) => !on ? _('Off') :
		online.some((link) => link.interface === name) ? [dead(name) ? _('Connected, no Internet') : _('Connected'), detail].filter(Boolean).join(': ') : _('Not connected');
	return E('table', { 'class': 'table' }, [
		row(_('Current setup'), modes[now.mode][0]),
		row(_('Wi-Fi'), state(now.uplink, now.mode !== 'sim', now.sta?.ssid)),
		row(_('SIM'), / 1\s*$/.test(plan) ? _('Off, the data plan is used up. See Status > Data usage') : state('wwan0', enabled(now.sim))),
		row(_('Internet through'), first ? names[first.interface] : _('Nothing, no connection works'))
	]);
}

// Restarting makes every device ask for a new address and starts each service in its new role.
function apply(now, want, hosts) {
	let staged = false;
	const failed = (error) => {
		if (staged)
			configs.forEach((config) => L.resolveDefault(revert(config)));
		ui.hideModal();
		ui.addNotification(null, E('p', {}, [_('Nothing was changed: %s').format(error.message ?? error)]), 'danger');
	};
	ui.showModal(_('Saving'), [E('p', { 'class': 'spinning' }, [_('Backing up the current configuration.')])]);
	// Another page may have left changes since this one was opened. Applying would save them too.
	return uci.changes().then((changes) => {
		if (Object.values(changes).some((list) => list.length))
			throw new Error(_('other changes are waiting, apply or revert them first'));
		return fs.exec('/sbin/sysupgrade', ['--create-backup', '/root/before-quick-setup.tar.gz']);
	}).then((result) => {
		if (result.code)
			throw new Error(result.stderr || _('the backup failed'));
		staged = true;
		configure(now, want);
		return uci.save();
	}).then(() => uci.callApply(0, false)).then((code) => {
		if (code)
			throw new Error(_('the router refused the new settings'));
		// One request saved everything. If this one gets lost, the router still loads the settings without a restart.
		L.resolveDefault(fs.exec('/sbin/reboot', ['-d', '1']));
	}).then(() => ui.showModal(_('The router restarts now'), [
		E('ol', {}, [
			E('li', {}, [_('Wait two minutes.')]),
			E('li', {}, [_('Connect to the Wi-Fi network "%s", or use a cable in a LAN port.').format(want.name)]),
			E('li', {}, [_('Open'), ' ', ...hosts.flatMap((host, i) => [...(i ? [' ', _('or'), ' '] : []), E('a', { 'href': `http://${host}/` }, [host])])])
		])
	]), failed);
}

return view.extend({
	load: function() {
		return Promise.all([uci.changes(), dump(), L.resolveDefault(failover('interfaces'), {}), L.resolveDefault(fs.read('/var/run/mr500-plan'), ''), ...configs.map((config) => uci.load(config))]);
	},

	render: function([changes, links, tracked, plan]) {
		const now = survey();
		const title = E('h2', {}, [_('Quick setup')]);
		if (Object.values(changes).some((list) => list.length))
			return E('div', {}, [title, E('p', { 'class': 'alert-message warning' },
				[_('Other changes are waiting. Apply or revert them first with "Unsaved Changes" at the top, then open this page again.')])]);
		if (now.refused)
			return E('div', {}, [title, E('p', { 'class': 'alert-message warning' },
				[_('This router has a custom setup: %s. Use the other pages of this menu to change it.').format(now.refused)])]);

		const upstream = links.find((link) => link.interface === now.uplink && link.up)?.['ipv4-address']?.[0];
		let found = [];
		const chosen = (home) => found[/\d+$/.exec(home)?.[0]];
		const open = (bss) => cipher(bss.encryption) === 'none';
		const own = now.aps.flat().find((ap) => ap.key);
		const data = { setup: {
			mode: now.mode,
			home: now.sta ? 'keep' : 'none',
			band: now.radios.find((radio) => radio.band === '2g')['.name'],
			name: own?.ssid, password: own?.key, apn: now.sim.apn,
			address: address(now) === '192.168.1.1' ? '192.168.50.1' : address(now),
			country: now.radios[0].country ?? new Intl.Locale(navigator.language).region,
			wps: !own || now.aps.flat().some((ap) => ap.wps_pushbutton === '1') ? '1' : '0'
		} };

		const map = new form.JSONMap(data);
		const s = map.section(form.NamedSection, 'setup', 'setup');
		s.tab('setup', _('Setup'));
		s.tab('more', _('Advanced'));
		const on = (option, ...list) => list.forEach((mode) => option.depends(typeof mode === 'string' ? { mode } : mode));
		const value = (name) => map.lookupOption(name, 'setup')[0].formvalue('setup');
		let o;

		o = s.taboption('setup', form.ListValue, 'mode', _('How should it work?'));
		o.widget = 'radio';
		o.orientation = 'vertical';
		// Without DHCP of its own, a bridge to a network that was never reached would lock everybody out.
		const bridge = upstream != null || now.mode === 'extend';
		for (const [mode, [name, text]] of Object.entries(modes))
			if (mode !== 'extend' || bridge)
				o.value(mode, `${name}. ${text}`);
		if (!bridge)
			o.description = _('To extend a home network, choose "Wi-Fi only" first. Once connected, that choice appears here.');

		o = s.taboption('setup', form.ListValue, 'home', _('Wi-Fi to join'));
		on(o, 'both', 'wifi');
		o.value(...(now.sta ? ['keep', _('%s (saved)').format(now.sta.ssid)] : ['none', _('Search first')]));
		o.value('other', _('Another network...'));
		o.validate = (_id, home) => home !== 'none' || _('Choose a network.');

		o = s.taboption('setup', form.Button, 'search', ' ', _('Takes about 20 seconds. Devices on the Wi-Fi of this router may lose the connection for a moment.'));
		on(o, 'both', 'wifi');
		o.inputtitle = _('Search networks');
		o.onclick = () => search(now.radios).then((list) => {
			const before = chosen(value('home'));
			found = list;
			const select = document.getElementById(map.lookupOption('home', 'setup')[0].cbid('setup')).querySelector('select');
			select.querySelectorAll('.found').forEach((option) => option.remove());
			select.lastElementChild.before(...found.map((bss, i) => E('option', { 'class': 'found', 'value': `${open(bss) ? 'open' : 'lock'}${i}` },
				[`${bss.ssid} (${band(bss.radio)}, ${bss.signal} dBm${open(bss) ? `, ${_('open, not encrypted')}` : ''})`])));
			const again = found.findIndex((bss) => bss.ssid === before?.ssid && bss.radio === before.radio);
			if (before && again < 0) {
				select.value = now.sta ? 'keep' : 'none';
				map.lookupOption('key', 'setup')[0].getUIElement('setup').setValue('');
			} else if (before || (select.value === 'none' && found.length)) {
				select.value = select.querySelectorAll('.found')[Math.max(again, 0)].value;
			}
			select.dispatchEvent(new Event('change', { 'bubbles': true }));
		}, (error) => ui.addNotification(null, E('p', {}, [_('The search failed: %s').format(error.message ?? error)]), 'danger'));

		o = s.taboption('setup', form.Value, 'ssid', _('Name of that Wi-Fi'));
		on(o, { mode: 'both', home: 'other' }, { mode: 'wifi', home: 'other' });
		o.datatype = 'maxlength(32)';
		o.rmempty = false;

		o = s.taboption('setup', form.ListValue, 'band', _('Band of that Wi-Fi'));
		on(o, { mode: 'both', home: 'other' }, { mode: 'wifi', home: 'other' });
		now.radios.forEach((radio) => o.value(radio['.name'], band(radio)));

		o = s.taboption('setup', form.Value, 'key', _('Password of that Wi-Fi'), _('Only an open network has none.'));
		on(o, { mode: 'both', home: /^(lock|other)/ }, { mode: 'wifi', home: /^(lock|other)/ });
		o.password = true;
		o.datatype = 'wpakey';
		o.validate = (_id, key) => {
			return key || value('home') === 'other' ? true : _('This network needs a password.');
		};

		o = s.taboption('setup', form.Value, 'name', _('Own Wi-Fi name'), _('On both bands. To move freely around a home that you extend, use the name and password of the home Wi-Fi.'));
		o.datatype = 'maxlength(32)';
		o.rmempty = false;
		o.validate = (_id, name) => {
			const home = value('home'), mode = value('mode');
			const joined = home === 'keep' ? now.sta.ssid : home === 'other' ? value('ssid') : chosen(home)?.ssid;
			return !['both', 'wifi'].includes(mode) || name !== joined ||
				_('This is the name of the Wi-Fi to join. Here the router has a network of its own, so give it another name, for example "%s-2".').format(name);
		};

		o = s.taboption('setup', form.Value, 'password', _('Own Wi-Fi password'));
		o.password = true;
		o.datatype = 'wpakey';
		o.rmempty = false;

		o = s.taboption('setup', form.Value, 'apn', _('APN of the SIM'), _('From the mobile operator. Remove the PIN of the SIM with a phone first.'));
		on(o, 'both', 'sim');

		o = s.taboption('more', form.Value, 'address', _('Address of this router'), _('It must differ from the network of the Wi-Fi to join. 192.168.0.x and 192.168.1.x are common there.'));
		on(o, 'both', 'wifi', 'sim');
		o.rmempty = false;
		o.validate = (_id, ip) => !usable(ip) ? _('Use a private address such as 192.168.50.1.') : !upstream || value('mode') === 'sim' || value('home') !== 'keep' || !overlaps(ip, upstream) ||
			_('The Wi-Fi to join already uses these addresses.');

		o = s.taboption('more', form.Value, 'country', _('Country'), _('Two letters, for example IT. It sets the radio rules.'));
		o.rmempty = false;
		o.validate = (_id, code) => /^[A-Z]{2}$/.test(code) || _('Use two capital letters.');

		o = s.taboption('more', form.Flag, 'wps', _('WPS button'), _('A short press of WPS/RESET lets one device join the Wi-Fi without the password, within two minutes. Without WPS a short press does nothing.'));

		this.submit = () => map.save().then(() => {
			const { mode, home, ssid, band: device, key, ...rest } = data.setup;
			const want = { mode, ...rest };
			if (mode === 'both' || mode === 'wifi') {
				const bss = home === 'other' ? { ssid, radio: { '.name': device } } : chosen(home);
				if (bss)
					want.home = { device: bss.radio['.name'], ssid: bss.ssid, encryption: key ? cipher(bss.encryption) : 'none', ...(key ? { key } : {}) };
			}
			const hosts = mode === 'extend' ? [...(upstream ? [upstream.address] : []), 'mr500v1.local'] : [want.address];
			ui.showModal(_('Restart with the new setup?'), [
				E('p', {}, [modes[mode][0], '. ', modes[mode][1]]),
				E('p', {}, [_('The router restarts. Afterwards its Wi-Fi is "%s" and its page is at %s.').format(want.name, hosts[0])]),
				E('p', {}, [_('The current configuration is kept in /root/before-quick-setup.tar.gz.')]),
				E('div', { 'class': 'right' }, [
					E('button', { 'class': 'btn', 'click': ui.hideModal }, [_('Cancel')]), ' ',
					E('button', { 'class': 'btn cbi-button-positive important', 'click': ui.createHandlerFn(this, () => apply(now, want, hosts)) }, [_('Restart')])
				])
			]);
		});

		// Footstrap gives every choice the height of one line, so long ones overlap on a phone.
		const style = E('style', {}, ['.cbi-radio { height: auto !important }']);
		return map.render().then((nodes) => E('div', {}, [style, title, status(now, links, tracked, plan), nodes]));
	},

	addFooter: function() {
		return this.submit ? E('div', { 'class': 'cbi-page-actions' }, [
			E('button', { 'class': 'btn cbi-button-apply important', 'click': ui.createHandlerFn(this, 'submit') }, [_('Save and restart')])
		]) : E([]);
	}
});
