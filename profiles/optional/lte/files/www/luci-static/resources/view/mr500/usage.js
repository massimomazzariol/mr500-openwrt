// SPDX-License-Identifier: GPL-2.0-only
'use strict';
'require form';
'require fs';
'require poll';
'require uci';
'require view';

// The two colors stay apart for color-blind readers on the light and on the dark theme.
const css = `
.mr500-usage { --down: #257de0; --up: #f47230; }
[data-darkmode="true"] .mr500-usage { --down: #338ced; --up: #e76624; }
.mr500-usage .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(11em, 1fr)); gap: 1em; margin: 1em 0; }
.mr500-usage .card { border: 1px solid var(--border-color-medium); border-radius: 8px; padding: 1em; }
.mr500-usage .card b { display: block; font-size: 1.8em; line-height: 1.4; }
.mr500-usage .key::before { content: ""; display: inline-block; width: .7em; height: .7em; border-radius: 2px; margin-right: .4em; background: var(--c); }
.mr500-usage .down { --c: var(--down); }
.mr500-usage .up { --c: var(--up); }
.mr500-usage .key { margin-right: 1em; white-space: nowrap; }
.mr500-usage .plot { position: relative; display: flex; height: 11em; margin: 2em 0 2em 5.5em; border-bottom: 1px solid var(--border-color-medium); }
.mr500-usage .grid { position: absolute; left: 0; right: 0; border-top: 1px solid var(--border-color-low); }
.mr500-usage .grid span { position: absolute; right: 100%; top: -.8em; margin-right: .6em; white-space: nowrap; font-size: .85em; }
.mr500-usage .slot { position: relative; flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; }
.mr500-usage .slot:hover { background: var(--border-color-low); }
.mr500-usage .bar { width: 70%; max-width: 24px; background: var(--c); }
.mr500-usage .bar:first-child { border-radius: 4px 4px 0 0; }
.mr500-usage .bar.up + .bar { margin-top: 2px; }
.mr500-usage .slot i { position: absolute; top: 100%; margin-top: .3em; font-style: normal; font-size: .85em; white-space: nowrap; }
.mr500-usage .tip { display: none; position: absolute; z-index: 1; bottom: 100%; left: 50%; transform: translateX(-50%); padding: .5em .7em; border-radius: 6px; white-space: nowrap; background: var(--background-color-high); border: 1px solid var(--border-color-medium); }
.mr500-usage .slot:hover .tip { display: block; }
.mr500-usage .slot:nth-last-child(-n+4) .tip { left: auto; right: 0; transform: none; }
`;

const bytes = (n) => '%1024.1mB'.format(n);
const total = (row) => row.rx + row.tx;

// Dates are the router's local ones. UTC here only avoids shifting them to the time zone of the browser.
const periods = {
	hour: {
		title: _('Last 24 hours'), count: 24, every: 3, args: ['h', '24'],
		date: (y, m, d, h, back) => new Date(Date.UTC(y, m - 1, d, h - back)),
		label: { hour: '2-digit', minute: '2-digit' }, name: { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }
	},
	day: {
		title: _('Last 31 days'), count: 31, every: 5, args: ['d', '31'],
		date: (y, m, d, h, back) => new Date(Date.UTC(y, m - 1, d - back)),
		label: { day: 'numeric', month: 'short' }, name: { weekday: 'short', day: 'numeric', month: 'long' }
	},
	month: {
		title: _('Last 12 months'), count: 12, every: 1, args: ['m', '12'],
		date: (y, m, d, h, back) => new Date(Date.UTC(y, m - 1 - back)),
		label: { month: 'short' }, name: { month: 'long', year: 'numeric' }
	}
};
const show = (date, options) => new Intl.DateTimeFormat(undefined, { ...options, hour12: false, timeZone: 'UTC' }).format(date);

// One entry for every hour, day or month up to the last update, oldest first. Missing ones count as zero.
function series(iface, name) {
	const { count, date } = periods[name];
	const { date: { year, month, day }, time: { hour } } = iface.updated;
	const known = new Map((iface.traffic[name] ?? []).map((row) =>
		[date(row.date.year, row.date.month, row.date.day ?? 1, row.time?.hour ?? 0, 0).getTime(), row]));
	return Array.from({ length: count }, (_unused, i) => {
		const when = date(year, month, day, hour, count - 1 - i);
		const { rx = 0, tx = 0 } = known.get(when.getTime()) ?? {};
		return { when, rx, tx };
	});
}

// Round the top of the scale up to 1, 2, 5, 10, ... of the unit in use.
function ceiling(value) {
	const unit = 1024 ** Math.max(1, Math.floor(Math.log2(Math.max(value, 1)) / 10));
	return unit * [1, 2, 5, 10, 20, 50, 100, 200, 500, 1024].find((step) => step * unit >= value);
}

const split = (row) => [
	E('span', { 'class': 'key down' }, `${_('Down')} ${bytes(row.rx)}`),
	E('span', { 'class': 'key up' }, `${_('Up')} ${bytes(row.tx)}`)
];

function card(title, row) {
	return E('div', { 'class': 'card' }, [title, E('b', {}, bytes(total(row))), E('small', {}, split(row))]);
}

function plot(rows, name) {
	const { title, every, label, name: full } = periods[name];
	const top = ceiling(Math.max(...rows.map(total)));
	const bar = (kind, value) => value ? [E('div', { 'class': `bar ${kind}`, 'style': `height:${100 * value / top}%` })] : [];
	return E('div', { 'class': 'cbi-section' }, [
		E('h3', {}, title),
		E('div', { 'class': 'plot' }, [
			...[1, 0.5].map((part) => E('div', { 'class': 'grid', 'style': `bottom:${100 * part}%` }, E('span', {}, bytes(top * part)))),
			...rows.map((row, i) => E('div', { 'class': 'slot' }, [
				...bar('up', row.tx), ...bar('down', row.rx),
				...((rows.length - 1 - i) % every ? [] : [E('i', {}, show(row.when, label))]),
				E('div', { 'class': 'tip' }, [E('strong', {}, `${show(row.when, full)}: ${bytes(total(row))}`), E('br'), ...split(row)])
			]))
		]),
		E('details', {}, [
			E('summary', {}, _('Show as a table')),
			E('table', { 'class': 'table' }, [
				E('tr', { 'class': 'tr table-titles' }, [_('Period'), _('Down'), _('Up'), _('Total')].map((text) => E('th', { 'class': 'th' }, text))),
				...rows.filter(total).reverse().map((row) => E('tr', { 'class': 'tr' },
					[show(row.when, full), bytes(row.rx), bytes(row.tx), bytes(total(row))].map((text) => E('td', { 'class': 'td' }, text))))
			])
		])
	]);
}

// Written every minute by mr500-plan: bytes used, bytes of the plan, day of the last renewal, used up, SIM off.
function meter(text) {
	const [used, limit, since, over, off] = (text ?? '').trim().split(' ');
	if (!off)
		return [];
	const gb = (n) => '%.1f GB'.format(n / 1e9), share = Math.round(100 * used / limit);
	return [
		E('h3', {}, _('Data plan')),
		E('div', { 'class': 'cbi-progressbar', 'title': `${gb(used)} / ${gb(limit)} (${share}%)` }, E('div', { 'style': `width:${Math.min(share, 100)}%` })),
		E('p', {}, _('Since %s. An estimate, only the count of the operator is valid.').format(since)),
		...(off === '1' ? [E('p', { 'class': 'alert-message warning' }, _('The data plan is used up, so the SIM is off until the renewal. To use it now, choose a larger plan or "Only show it" below.'))] :
			over === '1' ? [E('p', { 'class': 'alert-message warning' }, _('The data plan is used up. The SIM stays on.'))] : [])
	];
}

function settings() {
	const map = new form.Map('mr500', null, _('An estimate, not a bill: the router and the operator count in different ways, and use of the SIM in another device is missing here. Only the count of the operator is valid, so enter a little less than the real plan.'));
	const s = map.section(form.NamedSection, 'plan', 'plan', _('Plan of the SIM'));
	let o = s.option(form.Value, 'gigabytes', _('Data per month (GB)'), _('Empty means no limit. 1 GB is 1000 MB, as operators count.'));
	o.validate = (_id, value) => !value || (/^\d{1,5}([.]\d{1,3})?$/.test(value) && +value > 0) || _('Use a number such as 100 or 7.5.');
	o = s.option(form.Value, 'day', _('Renewal day'), _('Day of the month, 1 to 28.'));
	o.validate = (_id, value) => /^([1-9]|1\d|2[0-8])$/.test(value) || _('Use a whole number from 1 to 28.');
	o.default = '1';
	o = s.option(form.ListValue, 'action', _('When it is used up'), _('Checked every minute. After a restart of the router the SIM may be on for some minutes.'));
	o.value('warn', _('Only show it'));
	o.value('off', _('Turn the SIM off until the renewal'));
	return map.render();
}

function draw(iface) {
	if (!iface)
		return E('p', { 'class': 'alert-message warning' }, _('vnStat has no data yet. The first totals appear within 15 minutes.'));
	const [hours, days, months] = Object.keys(periods).map((name) => series(iface, name));
	const { date, time } = iface.updated;
	return E('div', {}, [
		E('div', { 'class': 'cards' }, [
			card(_('Today'), days.at(-1)), card(_('Yesterday'), days.at(-2)),
			card(_('This month'), months.at(-1)), card(_('Last month'), months.at(-2))
		]),
		E('div', {}, E('small', {}, _('Updated at %02d:%02d, every 15 minutes. Counting since %04d-%02d-%02d. The operator may count differently.')
			.format(time.hour, time.minute, iface.created.date.year, iface.created.date.month, iface.created.date.day))),
		plot(hours, 'hour'), plot(days, 'day'), plot(months, 'month')
	]);
}

function read() {
	return Promise.all(Object.values(periods).map(({ args }) =>
		L.resolveDefault(fs.exec('/usr/bin/vnstat', ['--json', ...args]), {}))).then((results) => {
		// Three answers for the same interface, each with one kind of period.
		const parts = results.map(({ stdout }) => {
			try { return JSON.parse(stdout).interfaces.find((iface) => iface.name === 'usb0'); } catch (e) { return null; }
		});
		return parts.every((part) => part?.updated?.time) ?
			{ ...parts[0], traffic: Object.assign({}, ...parts.map((part) => part.traffic)) } : null;
	});
}

const load = () => Promise.all([read(), L.resolveDefault(fs.read('/var/run/mr500-plan'), '')]);
const page = ([iface, plan]) => [...meter(plan), draw(iface)];

return view.extend({
	load: () => Promise.all([load(), uci.load('mr500')]),
	render: async function([data]) {
		const body = E('div', {}, page(data));
		let shown = JSON.stringify(data);
		poll.add(() => load().then((next) => {
			if (JSON.stringify(next) === shown)
				return;
			shown = JSON.stringify(next);
			body.replaceChildren(...page(next));
		}), 60);
		return E('div', { 'class': 'mr500-usage' }, [E('style', {}, css), E('h2', {}, _('SIM data usage')), body, await settings()]);
	}
});
