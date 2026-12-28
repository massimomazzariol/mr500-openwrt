// SPDX-License-Identifier: GPL-2.0-only
'use strict';
'require fs';
'require ui';
'require view';

const tool = '/usr/sbin/mr500-lte';

// sms_tool writes one byte for each letter (Latin-1) and a zero for the euro sign, which it does not know.
function messages(bytes) {
	const joined = new Map();
	for (const { index, sender, timestamp, content, reference, part = 1, total } of JSON.parse(new TextDecoder('latin1').decode(bytes)).msg) {
		let id = total > 1 ? `${sender} ${reference} ${total}` : index;
		// Phones reuse the reference: the same part again belongs to another message.
		while (joined.get(id)?.parts[part - 1] !== undefined)
			id += ' again';
		const entry = joined.get(id) ?? { sender, timestamp, indexes: [], parts: new Array(total > 1 ? total : 1) };
		entry.indexes.push(index);
		entry.parts[part - 1] = content.replaceAll('\0', '\u20ac');
		joined.set(id, entry);
	}
	return [...joined.values()].map(({ parts, ...rest }) => ({ ...rest, text: Array.from(parts, (text) => text ?? ' [?] ').join('') }))
		.sort((a, b) => b.timestamp.localeCompare(a.timestamp));
}

// USSD answers keep the letter codes of the GSM alphabet.
const readable = (text) => text.replaceAll('\x1be', '\u20ac').replace(/[\x01-\x09\x7f]/g, (c) => '\u00a3$\u00a5\u00e8\u00e9\u00f9\u00ec\u00f2\u00c7'[c.charCodeAt() - 1] ?? '\u00e0');

// What sms_tool can send: the letters that take one place in the GSM alphabet, in one message.
const sendable = (text) => /^[\n -Z_a-z]{1,160}$/.test(text);
const dialable = (number) => /^(\+[1-9]\d{6,14}|\d{3,5})$/.test(number);

const run = (...args) => fs.exec(tool, args).then(({ code, stdout, stderr }) => {
	if (code)
		throw new Error(stderr?.trim() || _('The modem did not answer.'));
	return stdout ?? '';
});
const failed = (error) => ui.addNotification(null, E('p', {}, [error.message ?? error]), 'danger');
const field = (title, node, help) => E('div', { 'class': 'cbi-value' }, [
	E('label', { 'class': 'cbi-value-title', 'for': node.id }, [title]),
	E('div', { 'class': 'cbi-value-field' }, [node, ...(help ? [E('div', { 'class': 'cbi-value-description' }, [help])] : [])])
]);
const button = (label, action, kind = 'action') => E('button', { 'class': `btn cbi-button-${kind}`, 'click': ui.createHandlerFn(null, () => action().catch(failed)) }, [label]);

return view.extend({
	render: function() {
		const inbox = E('div', {});
		const refresh = () => {
			inbox.replaceChildren(E('p', { 'class': 'spinning' }, [_('Reading the messages')]));
			return fs.exec_direct(tool, ['sms'], 'blob').then((blob) => blob.arrayBuffer()).then(messages).then((list) => {
				inbox.replaceChildren(!list.length ? E('p', {}, [_('No messages.')]) : E('table', { 'class': 'table' }, [
					E('tr', { 'class': 'tr table-titles' }, [_('From'), _('Date'), _('Message'), ''].map((text) => E('th', { 'class': 'th' }, [text]))),
					// Always as lists: a plain string would be read as HTML, and anybody can send a message.
					...list.map(({ sender, timestamp, text, indexes }) => E('tr', { 'class': 'tr' }, [
						E('td', { 'class': 'td', 'data-title': _('From') }, [sender]),
						E('td', { 'class': 'td', 'data-title': _('Date') }, [timestamp]),
						E('td', { 'class': 'td', 'data-title': _('Message'), 'style': 'white-space:pre-wrap;overflow-wrap:anywhere' }, [text || _('This message cannot be shown.')]),
						E('td', { 'class': 'td cbi-section-actions' }, [button(_('Delete'), () => !confirm(_('Delete this message from the SIM?')) ? Promise.resolve() :
							indexes.reduce((done, index) => done.then(() => run('sms', 'delete', String(index))), Promise.resolve()).then(refresh), 'negative')])
					]))
				]));
			}).catch(() => inbox.replaceChildren(E('p', { 'class': 'alert-message warning' }, [_('The modem did not answer. Is there a SIM? Try again in a moment.')])));
		};

		const number = E('input', { 'id': 'sms-number', 'type': 'tel', 'class': 'cbi-input-text', 'placeholder': '+39...' });
		const text = E('textarea', { 'id': 'sms-text', 'class': 'cbi-input-textarea', 'rows': 4, 'maxlength': 160 });
		const send = () => {
			const to = number.value.replace(/[\s-]/g, '').replace(/^00/, '+');
			if (!dialable(to))
				return Promise.reject(new Error(_('Write the number with the country code, for example +39, or a service number of 3 to 5 digits.')));
			if (!sendable(text.value))
				return Promise.reject(new Error(_('Write 1 to 160 plain characters, without accents and symbols such as the euro sign.')));
			return run('sms', 'send', to, text.value).then(() => {
				text.value = '';
				ui.addNotification(null, E('p', {}, [_('Message sent to %s.').format(to)]), 'info');
			});
		};

		const code = E('input', { 'id': 'ussd-code', 'type': 'text', 'class': 'cbi-input-text', 'placeholder': '*123#' });
		const reply = E('pre', { 'style': 'white-space:pre-wrap', 'hidden': '' });
		const call = () => {
			if (!/^[\d*#]{1,30}$/.test(code.value.trim()))
				return Promise.reject(new Error(_('A code has only digits, * and #.')));
			reply.hidden = true;
			return run('ussd', code.value.trim()).then((answer) => {
				reply.textContent = readable(answer).trim() || _('The operator did not answer this code.');
				reply.hidden = false;
			});
		};

		refresh();
		return E('div', {}, [
			E('h2', {}, [_('SMS and USSD')]),
			E('div', { 'class': 'cbi-section' }, [
				E('h3', {}, [_('Messages')]), inbox,
				E('p', {}, [button(_('Refresh'), refresh), ' ', E('small', {}, [_('The SIM has little space, often 50 messages. When it is full, new ones do not arrive.')])])
			]),
			E('div', { 'class': 'cbi-section' }, [
				E('h3', {}, [_('Send a message')]),
				field(_('Number'), number), field(_('Text'), text, _('Up to 160 characters. The operator may charge for it.')),
				field('', button(_('Send'), send, 'apply'))
			]),
			E('div', { 'class': 'cbi-section' }, [
				E('h3', {}, [_('USSD code')]),
				field(_('Code'), code, _('Codes of the operator, for example to read the credit. Some codes change paid services.')),
				field('', button(_('Send'), call, 'apply')), reply
			])
		]);
	},
	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
