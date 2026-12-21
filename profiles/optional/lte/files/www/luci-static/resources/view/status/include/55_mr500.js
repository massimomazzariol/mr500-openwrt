'use strict';
'require baseclass';
'require fs';

return baseclass.extend({
	title: _('Mobile network'),
	load: function() {
		return L.resolveDefault(fs.read('/var/run/mr500-lte'), '');
	},
	render: function(data) {
		const fields = data.trim().split(/\s+/);
		if (fields.length !== 7)
			return E('p', {}, _('Waiting for a modem sample'));
		const [time, mode, primary, secondary, rsrp, rsrq, sinr] = fields;
		const table = E('table', { 'class': 'table' });
		const rows = [
			[_('Last sample'), new Date(Number(time) * 1000).toLocaleString()],
			[_('Radio'), mode],
			[_('Primary LTE band'), primary],
			[_('Secondary LTE band'), secondary],
			['RSRP (dBm)', rsrp], ['RSRQ (dB)', rsrq], ['SINR (dB)', sinr]
		];
		for (const [label, value] of rows)
			table.appendChild(E('tr', { 'class': 'tr' }, [
				E('td', { 'class': 'td left' }, label),
				E('td', { 'class': 'td left' }, String(value))
			]));
		return table;
	}
});
