#!/usr/bin/env node
// SPDX-License-Identifier: GPL-2.0-only
// Run the four choices of the Quick setup page one after the other on a clean configuration, and join messages in parts.
'use strict';
const assert = require('assert'), fs = require('fs'), path = require('path');
const file = path.join(__dirname, '../profiles/optional/lte/files/www/luci-static/resources/view/mr500/setup.js');
const source = fs.readFileSync(file, 'utf8').replace('return view.extend(', 'return { survey, configure, cipher, overlaps, usable }; view.extend(');

const toArray = (v) => v == null ? [] : Array.isArray(v) ? v : String(v).split(/\s+/).filter(Boolean);
function load(state) {
	let next = 0;
	const uci = {
		sections: (c, type) => Object.values(state[c]).filter((s) => s['.type'] === type),
		get: (c, s, o) => o ? state[c][s]?.[o] : state[c][s],
		set: (c, s, o, v) => { assert(state[c][s], `${c}.${s}`); state[c][s][o] = v; },
		unset: (c, s, o) => { delete state[c][s][o]; },
		remove: (c, s) => { delete state[c][s]; },
		add: (c, type, name = `new${next++}`) => { state[c][name] = { '.name': name, '.type': type }; return name; }
	};
	return new Function('uci', 'rpc', 'L', '_', source)(uci, { declare: () => null }, { toArray }, (s) => s);
}
const config = (rows) => Object.fromEntries(rows.map(([name, type, values]) => [name, { '.name': name, '.type': type, ...values }]));
const clean = () => ({
	network: config([['lan', 'interface', { proto: 'static', ipaddr: '192.168.1.1', netmask: '255.255.255.0' }],
		['wan', 'interface', { proto: 'dhcp' }], ['wwan0', 'interface', { proto: 'ncm', auto: '0' }]]),
	wireless: config([['radio0', 'wifi-device', { band: '2g', disabled: '1' }], ['radio1', 'wifi-device', { band: '5g', disabled: '1' }],
		['default_radio0', 'wifi-iface', { device: 'radio0', mode: 'ap', network: 'lan', ssid: 'OpenWrt', encryption: 'none', disabled: '1' }]]),
	firewall: config([['z0', 'zone', { name: 'lan', network: ['lan'] }], ['z1', 'zone', { name: 'wan', network: ['wan', 'wwan0'] }]]),
	dhcp: config([['lan', 'dhcp', { interface: 'lan' }]]),
	mwan3: config(['wan', 'wwan', 'wwan0', 'wan6'].map((name) => [name, 'interface', {}])),
	umdns: config([['u0', 'umdns', { network: ['lan'] }]])
});

const state = clean(), page = load(state), { network, wireless, firewall, dhcp, umdns, mwan3 } = state;
const base = { name: 'Own', password: 'example-password', country: 'IT', address: '192.168.50.1', wps: '1', apn: 'example' };
const run = (want) => { page.configure(page.survey(), { ...base, ...want }); return page.survey(); };
const zone = (name) => (name === 'lan' ? firewall.z0 : firewall.z1).network;
const failover = () => {
	assert.strictEqual(mwan3.wan6.enabled, mwan3.wan.enabled);
	return ['wan', 'wwan', 'wwan0'].map((name) => mwan3[name].enabled).join('');
};
const routed = () => {
	assert(zone('wan').includes('wwan') && !zone('lan').includes('wwan') && !zone('lan').includes('repeater'));
	assert(dhcp.lan.ignore === undefined && !umdns.u0.network.includes('wwan'));
};

assert.strictEqual(page.survey().refused, undefined);

// SIM only from a clean installation: own Wi-Fi on both bands, encrypted, on a new LAN address.
let now = run({ mode: 'sim' });
assert.strictEqual(now.mode, 'sim');
assert(now.aps.every(([ap]) => ap.ssid === 'Own' && ap.key === base.password && ap.encryption === 'sae-mixed' && !ap.disabled));
assert(now.radios.every((radio) => !radio.disabled && radio.country === 'IT'));
assert(now.aps.every(([ap]) => ap.wps_pushbutton === '1'));
assert(run({ mode: 'sim', wps: '0' }).aps.every(([ap]) => ap.wps_pushbutton === undefined));
assert(network.lan.ipaddr === '192.168.50.1/24' && network.lan.netmask === undefined);
assert(network.wwan0.apn === 'example' && network.wwan0.auto === undefined && !now.sta);

// Wi-Fi with SIM backup: one client, preferred over the SIM, outside the LAN.
now = run({ mode: 'both', home: { device: 'radio0', ssid: 'Home', encryption: 'psk2', key: 'example-upstream' } });
assert(now.mode === 'both' && now.sta.network === 'wwan' && failover() === '111' && +network.wwan.metric < +network.wwan0.metric);
routed();

// Wi-Fi only on another network: the old client is replaced, the SIM is off.
now = run({ mode: 'wifi', home: { device: 'radio1', ssid: 'Cafe', encryption: 'none' } });
assert(now.mode === 'wifi' && now.sta.ssid === 'Cafe' && failover() === '110' && network.wwan0.disabled === '1');
assert.strictEqual(Object.values(wireless).filter((s) => s.mode === 'sta').length, 1);
routed();

// Bridge and back. The access points keep a secure mode chosen elsewhere.
wireless.default_radio0.encryption = 'psk2';
now = run({ mode: 'extend' });
assert(now.mode === 'extend' && failover() === '000' && dhcp.lan.ignore === '1' && umdns.u0.network.includes('wwan'));
assert(zone('lan').includes('wwan') && zone('lan').includes('repeater') && !zone('wan').includes('wwan'));
assert.deepStrictEqual(network.repeater.network, ['lan', 'wwan']);
assert.strictEqual(run({ mode: 'extend' }).refused, undefined);
wireless.default_radio0.encryption = 'sae';
run({ mode: 'extend' });
assert(wireless.default_radio0.wps_pushbutton === undefined);
wireless.default_radio0.encryption = 'psk2';
now = run({ mode: 'both' });
assert(now.mode === 'both' && network.repeater.disabled === '1' && network.wwan0.disabled === undefined);
routed();
now = run({ mode: 'sim' });
assert(now.mode === 'sim' && now.sta.disabled === '1' && failover() === '101' && wireless.default_radio0.encryption === 'psk2');
assert(new Set(zone('wan')).size === zone('wan').length);

// A setup with parts the page does not manage is refused.
const refused = (config, section, values) => {
	const before = state[config][section];
	state[config][section] = { ...before, ...values };
	assert(page.survey().refused, JSON.stringify(values));
	if (before) state[config][section] = before; else delete state[config][section];
	assert.strictEqual(page.survey().refused, undefined);
};
const sta = now.sta['.name'];
refused('wireless', 'extra', { '.name': 'extra', '.type': 'wifi-iface', mode: 'sta', device: 'radio1' });
refused('wireless', sta, { network: 'wan' });
refused('network', 'wwan', { proto: 'static' });
refused('network', 'repeater', { network: ['lan', 'wan'] });
refused('firewall', 'z0', { network: ['guest'] });
refused('dhcp', 'lan', { interface: 'guest' });
const { wwan } = mwan3;
delete mwan3.wwan;
assert(page.survey().refused);
mwan3.wwan = wwan;

// Every setup turns a disabled LAN back on.
Object.assign(network.lan, { auto: '0', disabled: '1' });
run({ mode: 'sim' });
assert(network.lan.auto === undefined && network.lan.disabled === undefined);
assert(['192.168.50.1', '10.0.0.254', '172.16.0.1'].every(page.usable));
assert(!['127.0.0.1', '0.0.0.0', '192.168.50.0', '192.168.50.255', '172.32.0.1', '192.168.050.1', '192.168.300.1', '8.8.8.8', ''].some(page.usable));

const wpa = (versions, ...authentication) => ({ enabled: true, wpa: versions, authentication });
assert.deepStrictEqual([wpa([2], 'psk'), wpa([2, 3], 'psk', 'sae'), wpa([3], 'sae'), wpa([1], 'psk'), wpa([2], '802.1x'), { enabled: false }, undefined].map(page.cipher),
	['psk2', 'sae-mixed', 'sae', null, null, 'none', 'sae-mixed']);
assert(page.overlaps('192.168.1.1', { address: '192.168.1.40', mask: 24 }) && !page.overlaps('192.168.50.1', { address: '192.168.1.40', mask: 24 }));
assert(page.overlaps('10.9.9.1', { address: '10.1.2.3', mask: 8 }));

const sms = fs.readFileSync(path.join(path.dirname(file), 'sms.js'), 'utf8').replace('return view.extend(', 'return { messages }; view.extend(');
const { messages } = new Function('_', sms)((s) => s);
const row = (index, content, reference, part, total) => ({ index, sender: '49', timestamp: `2026-12-28 10:0${index}`, content, reference, part, total });
const inbox = (...msg) => messages(Buffer.from(JSON.stringify({ msg }), 'latin1')).map(({ text, indexes }) => [text, indexes]);
assert.deepStrictEqual(inbox(row(1, 'one '), row(2, 'b', 7, 2, 2), row(3, 'a', 7, 1, 2)), [['ab', [2, 3]], ['one ', [1]]]);
assert.deepStrictEqual(inbox(row(1, 'a', 7, 1, 2), row(2, 'b', 7, 2, 2), row(3, 'c', 7, 1, 2), row(4, 'd', 7, 2, 2)), [['cd', [3, 4]], ['ab', [1, 2]]]);
assert.deepStrictEqual(inbox(row(1, 'a', 7, 1, 2)), [['a [?] ', [1]]]);
console.log('Quick setup and messages: PASS');
