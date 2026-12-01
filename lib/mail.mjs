// openproblems — the only place a message leaves the platform. It writes only to people who have an account, about their own account,
// their own money and the cases they are part of. It never writes to the authors of a paper or to anyone else.
//   MAIL_MODE=log   (default) nothing is sent. Outside production the message is written to the server log, so a link can be copied from there.
//   MAIL_MODE=test  nothing is sent. The last messages are kept in memory for the tests to read. Refused in production.
//   MAIL_MODE=ses   sent through Amazon SES from MAIL_FROM, which must be an identity verified in SES in MAIL_REGION.
export async function makeMailer({ mode = 'log', from = '', region = 'us-east-2', production = false, log = () => {} }) {
  if (mode === 'test' && production) throw new Error('MAIL_MODE=test keeps messages in memory for tests and is refused in production');
  if (mode === 'ses' && !from) throw new Error('MAIL_MODE=ses needs MAIL_FROM, an address or domain verified in SES');
  const box = [];
  let ses = null;
  if (mode === 'ses') {
    const { SESv2Client, SendEmailCommand } = await import('@aws-sdk/client-sesv2');
    const client = new SESv2Client({ region });
    ses = (to, subject, text) => client.send(new SendEmailCommand({ FromEmailAddress: from, Destination: { ToAddresses: [to] }, Content: { Simple: { Subject: { Data: subject, Charset: 'UTF-8' }, Body: { Text: { Data: text, Charset: 'UTF-8' } } } } }));
  }
  async function send(to, subject, text) {
    if (!to || /\.invalid$/.test(to)) return { ok: false };
    if (mode === 'test') { box.push({ to, subject, text, at: Date.now() }); if (box.length > 300) box.shift(); return { ok: true }; }
    if (mode === 'ses') { await ses(to, subject, text); return { ok: true }; }
    log(production ? { mail: subject, to: to.replace(/^(.).*(@.*)$/, '$1…$2') } : { mail: subject, to, text });
    return { ok: true };
  }
  // a notice that must never break the action it follows
  const tell = (to, subject, text) => send(to, subject, text).catch((e) => { log({ mail_failed: subject, err: String(e.message).slice(0, 200) }); return { ok: false }; });
  return { mode, sends: mode === 'ses', send, tell, box: () => box };
}
