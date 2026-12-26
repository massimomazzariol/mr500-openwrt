'use strict';
'require baseclass';
'require fs';

// limits: lowest value for excellent, good and fair, anything below is poor. LTE values from
// https://wiki.teltonika-networks.com/view/Mobile_Signal_Strength_Recommendations
// range: bottom and top of the chart.
const metrics = {
	RSRP: { unit: 'dBm', limits: [-80, -90, -100], range: [-130, -70] },
	RSRQ: { unit: 'dB', limits: [-10, -15, -20], range: [-22, -3] },
	SINR: { unit: 'dB', limits: [20, 13, 0], range: [-10, 30] }
};
const colors = ['success', 'primary', 'warn', 'error'];

function rate(name, value) {
	if (value === '-')
		return [value];
	const { unit, limits } = metrics[name];
	const labels = [_('Excellent'), _('Good'), _('Fair'), _('Poor')];
	const index = limits.findIndex((limit) => Number(value) >= limit);
	// No match gives -1, which is the last level.
	const color = colors.at(index);
	return [
		`${value} ${unit} `,
		E('span', {
			'class': 'label',
			'style': `background-color:var(--${color}-color-high);color:var(--on-${color}-color)`
		}, labels.at(index)),
		E('br'),
		E('small', {}, _('Excellent from %d, good from %d, fair from %d').format(...limits))
	];
}

// Line chart of the last 24 hours, one unit of width every five minutes. Dashed lines mark the limits.
function chart(name, points, end) {
	const { unit, limits, range: [low, high] } = metrics[name];
	const y = (value) => (60 * (high - Math.min(high, Math.max(low, value))) / (high - low)).toFixed(1);
	let path = '', previous = null;
	const shown = points.filter(([time, value]) => time <= end && time > end - 86400 && !isNaN(value));
	for (const [time, value] of shown) {
		const x = (288 - (end - time) / 300).toFixed(1);
		// Leave a gap where samples are missing.
		path += time - previous > 900 ? `M${x} ${y(value)}h0` : `L${x} ${y(value)}`;
		previous = time;
	}
	if (!path)
		return [];
	const line = 'fill="none" vector-effect="non-scaling-stroke"';
	const values = shown.map(([, value]) => value);
	return [
		E(`<svg viewBox="0 0 288 60" preserveAspectRatio="none" style="display:block;width:100%;height:5em;margin:.5em 0">${
			limits.map((limit, i) => `<path d="M0 ${y(limit)}H288" ${line} stroke-dasharray="4 4" style="stroke:var(--${colors[i]}-color-high)"/>`).join('')
		}<path d="${path}" ${line} stroke-width="2" stroke-linecap="round" style="stroke:currentColor"/></svg>`),
		E('small', {}, _('Last 24 hours: from %s to %s').format(Math.min(...values), `${Math.max(...values)} ${unit}`))
	];
}

return baseclass.extend({
	title: _('Mobile network'),
	load: function() {
		return Promise.all(['', '.history'].map((suffix) => L.resolveDefault(fs.read(`/var/run/mr500-lte${suffix}`), '')));
	},
	render: function([sample, history]) {
		const fields = sample.trim().split(/\s+/);
		if (fields.length !== 7)
			return E('p', {}, _('Waiting for a modem sample'));
		const [time, mode, primary, secondary, ...signal] = fields;
		const samples = history.trim().split('\n').map((row) => row.split(' ').map(Number));
		const table = E('table', { 'class': 'table' });
		const rows = [
			[_('Last sample'), new Date(Number(time) * 1000).toLocaleString()],
			[_('Radio'), mode],
			[_('Primary LTE band'), primary],
			[_('Secondary LTE band'), secondary]
		];
		[['RSRP', _('Signal strength (RSRP)')], ['RSRQ', _('Signal quality (RSRQ)')], ['SINR', _('Signal to noise (SINR)')]]
			.forEach(([name, label], i) => rows.push([label, [
				...rate(name, signal[i]), ...chart(name, samples.map((row) => [row[0], row[i + 1]]), Number(time))
			]]));
		for (const [label, value] of rows)
			table.appendChild(E('tr', { 'class': 'tr' }, [
				E('td', { 'class': 'td left' }, label),
				E('td', { 'class': 'td left' }, value)
			]));
		return table;
	}
});
