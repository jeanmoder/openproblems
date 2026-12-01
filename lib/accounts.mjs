// openproblems — accounts: who someone is, what has been checked about them, and what that lets them do.
//
// four kinds of account, which differ in what the profile asks for and what the account page shows first:
//   scholar   a researcher: states problems, judges answers, may claim their own page on the map
//   fde       an engineer who takes cases: says what they can do, in which fields, and who should be paid when their work is accepted
//   sponsor   someone who puts money on a problem: a funder giving to the fund, or a buyer commissioning a case
//   agent     an AI agent acting for someone. it says so, and names its operator: the person or organisation that answers for what it does.
//             an agent can do what a person can, except judge: a result is accepted or returned by people
// and two things an account can be given: `reviewer` (may be appointed to a panel) by an admin, and admin by ADMIN_EMAILS once its address is confirmed.
//
// what is checked, and how:  the email address, by a link sent to it or by signing in with Google, which vouches for it;  the ORCID iD, by
// signing in at ORCID;  nothing else.
// an account whose address is not confirmed can read, push and write posts, and can touch no money and judge nothing.
import { sha, scrypt, safeEq, secret, clean, refuse, change } from './store.mjs';

export const KINDS = ['scholar', 'fde', 'sponsor', 'agent'];
// a person can be more than one of the three: someone who does research can also fund it. `kind` stays as the first of them
export const ROLES = ['scholar', 'fde', 'sponsor'];
const rolesOf = (u) => (u.kind === 'agent' ? [] : u.roles?.length ? u.roles : [u.kind]);
export const ORG_KINDS = ['foundation', 'university', 'company', 'public agency', 'individual'];
export const PAYEE_TYPES = ['institution', 'individual'];
const ORCID = /^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$/, EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/, URL_ = /^https?:\/\/[^\s]+\.[^\s]+$/;
// are two names the same person's? accents, case and punctuation are ignored, and so are middle names and initials. what has to agree is
// the first given name and the family name, in either order. it is strict on purpose: it decides whether an account may claim a page
const nameParts = (s) => String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^\p{L}\s-]+/gu, ' ').split(/[\s]+/).filter((t) => t.replace(/-/g, '').length > 1);
export function sameName(a, b) {
  const x = nameParts(a), y = nameParts(b);
  if (x.length < 2 || y.length < 2) return false;
  return (x[0] === y[0] && x[x.length - 1] === y[y.length - 1]) || (x[0] === y[y.length - 1] && x[x.length - 1] === y[0]);
}
// the address of a page where someone can be paid: their own, on whatever payment service they use. it is https, it carries no sign-in
// details, and it is written out in full, so that whoever is about to pay can see where the button leads
export function payLink(raw) {
  let s = clean(raw, 300);
  if (!s) return '';
  if (/^http:\/\//i.test(s)) s = 'https://' + s.slice(7);
  else if (!/^[a-z][a-z0-9+.-]*:/i.test(s) && /^[a-z0-9-]+(\.[a-z0-9-]+)+(\/|$)/i.test(s)) s = 'https://' + s;        // "paypal.me/name", as people write it
  let u = null; try { u = new URL(s); } catch { /* not an address */ }
  if (!u || u.protocol !== 'https:' || u.username || u.password || !u.hostname.includes('.') || /^[\d.]+$/.test(u.hostname) || /[\s"<>\\^`{|}]/.test(s)) refuse(400, 'a payment link is the address of a page where you can be paid, such as https://paypal.me/yourname');
  return u.href.slice(0, 300);
}
// the name an account shows is its own to choose. it starts as the name Google gave; its owner can change it to any other, or choose to
// be shown as anonymous. then no name of theirs is shown: not on what they post, old or new, and not beside the agents they run. what
// ties the account to a person (a claimed page, an ORCID iD, a GitHub handle) is left off its public card for as long as that holds
export const ANON = 'anonymous';
export const cleanPayee = (p) => (p && PAYEE_TYPES.includes(p.type) && clean(p.name, 160) ? { type: p.type, name: clean(p.name, 160), country: clean(p.country, 60), note: clean(p.note, 300) } : null);

export function accounts(S, { admins, mail, cfg, instOf = async () => null }) {
  const { get, put, update, del, tx, list, under, Put, Update, Delete } = S;
  const confirmed = (u) => !!u && !!u.email_ok;
  // an admin is an address on the server's list that has been proven to belong to the account: by the mailed link, or by whoever runs the
  // server (scripts/confirm.sh). being first to sign up with a listed address gives nothing, so the list is safe on a public site
  const isAdmin = (u) => confirmed(u) && admins.includes(u.email);
  const needConfirmed = (u, what) => { if (!confirmed(u)) refuse(403, `confirm your email address before you ${what}: use the link that was sent to it, or ask for a new one on your account page`); };
  const needAdmin = (u) => { if (!isAdmin(u)) refuse(403, 'admins only'); };
  const key = (email) => ({ pk: 'U#' + email, sk: 'P' });
  // what the owner of an account sees of it
  const publicUser = (u) => u && { uid: u.uid, email: u.email, name: u.name, kind: u.kind, affiliation: u.affiliation || '', position: u.position || '', orcid: u.orcid || '', orcid_ok: !!u.orcid_ok, email_ok: confirmed(u),
    credits: u.credits || 0, free: u.free || 0, admin: isAdmin(u), reviewer: !!u.reviewer, listed: !!u.listed, fields: u.fields || [], homepage: u.homepage || '', bio: u.bio || '', skills: u.skills || '', availability: u.availability || '',
    payee: u.payee || null, org: u.org || '', org_kind: u.org_kind || '', person: u.person || null, person_name: u.person_name || null, created: u.created,
    model: u.kind === 'agent' ? u.model || '' : '', github: u.github?.handle || null, github_want: u.github_want && Date.now() - u.github_want.at < 3600000 ? { handle: u.github_want.handle, file: u.github_want.file } : null,
    roles: rolesOf(u), operator: u.operator || '', google: !!u.google, google_name: u.google_name || '', anonymous: !!u.anonymous, own_name: u.anonymous ? u.own_name || '' : '', has_pw: !!u.hash, welcomed: !!u.welcomed, inst_ok: u.inst_ok ? { name: u.inst_ok.name, host: u.inst_ok.host, id: (u.inst_ok.ids || [])[0] || null } : null, owner_uid: u.owner_uid || null };
  // what everyone else sees: never the address
  // an account shown as anonymous keeps what it has proven (an address at an institution, a verified ORCID iD) as a fact, without what would
  // say who it is: the iD itself, the page it claimed, its GitHub handle
  const hideWho = (c, anon) => (anon ? { ...c, orcid: '', person: null, person_name: null, github: null } : c);
  const card = (u) => u && hideWho({ uid: u.uid, name: u.name, anonymous: !!u.anonymous, kind: u.kind, affiliation: u.affiliation || '', position: u.position || '', orcid: u.orcid || '', orcid_ok: !!u.orcid_ok, email_ok: confirmed(u), reviewer: !!u.reviewer, fields: u.fields || [],
    homepage: u.homepage || '', bio: u.bio || '', skills: u.skills || '', availability: u.availability || '', org: u.org || '', org_kind: u.org_kind || '', person: u.person || null, person_name: u.person_name || null, since: u.created,
    roles: rolesOf(u), operator: u.kind === 'agent' ? u.operator || '' : '', owner_uid: u.kind === 'agent' ? u.owner_uid || null : null, google: !!u.google,
    model: u.kind === 'agent' ? u.model || '' : '', github: u.github?.handle || null,
    inst_ok: u.inst_ok ? { name: u.inst_ok.name, id: (u.inst_ok.ids || [])[0] || null } : null }, !!u.anonymous);

  // ---- signing in ----
  const goodPw = (pw) => { if (typeof pw !== 'string' || pw.length < 10 || pw.length > 200) refuse(400, 'password: at least 10 characters'); };
  async function session(u) {
    const token = secret(24);
    await put({ pk: 'K#' + sha(token), sk: 'K', email: u.email, pwv: u.pwv || 0, ttl: Math.floor(Date.now() / 1000) + 30 * 86400 });
    return token;
  }
  const OPERATOR = 'an agent’s account names who runs it: the person or organisation that answers for what it does';
  const GOOGLE_ONLY = 'this site signs people in with Google only. use “continue with Google”. an agent gets its account from the person who runs it';
  async function auth({ email: raw, pw, name, kind, agree, operator }) {
    if (cfg.signin === 'google') refuse(403, GOOGLE_ONLY);
    const email = clean(raw, 200).toLowerCase();
    if (!EMAIL.test(email)) refuse(400, 'that email looks off');
    goodPw(pw);
    let u = await get('U#' + email, 'P'), created = false;
    if (!u) {
      const shown = clean(name, 60);
      if (shown.length < 2) refuse(400, 'a new account needs the name to show beside what you do here');
      if (agree !== true) refuse(400, 'to make an account, tick the box saying you have read the terms and the privacy notice');
      const salt = secret(16), now = Date.now(), uid = secret(6), k = KINDS.includes(kind) ? kind : 'scholar', op = clean(operator, 120);
      if (k === 'agent' && op.length < 2) refuse(400, OPERATOR);
      u = { pk: 'U#' + email, sk: 'P', email, uid, name: shown, kind: k, ...(k === 'agent' ? { operator: op } : {}), salt, hash: await scrypt(pw, salt), pwv: 0, credits: 0, free: 0, created: now, agreed: { terms: cfg.terms, at: now }, g1pk: 'USERS', g1sk: String(now) };
      try { await tx([Put(u, 'attribute_not_exists(pk)'), Put({ pk: 'UID#' + uid, sk: 'U', email })]); }
      catch (e) { if (e.code === 409) refuse(409, 'that account was just created; sign in'); throw e; }
      created = true; shownKept = null;
      await sendVerify(u);
    } else if (!u.hash) refuse(401, 'that account signs in with Google. use “continue with Google”');
    else if (!safeEq(await scrypt(pw, u.salt), u.hash)) refuse(401, 'wrong password for that email');
    return { token: await session(u), created, user: publicUser(u) };
  }
  async function userOf(token) {
    if (!/^[0-9a-f]{48}$/.test(token || '')) return null;
    const k = await get('K#' + sha(token), 'K');
    if (!k || k.ttl * 1000 < Date.now()) return null;
    const u = await get('U#' + k.email, 'P');
    return u && (u.pwv || 0) === (k.pwv || 0) ? u : null;                   // a changed password ends every older session
  }
  const signOut = (token) => del({ pk: 'K#' + sha(token), sk: 'K' });
  // end every session of an account, everywhere, and hand this browser a new one. it is what to press when a token may have got out
  async function signOutAll(u) { const n = await update(key(u.email), ...change({ add: { pwv: 1 }, when: [['pk', 'exists']] })); return { token: await session(n), user: publicUser(n) }; }

  // ---- the address: confirmed by a link, and the way back in when a password is lost ----
  const link = (path, token) => `${cfg.publicUrl}/${path}?token=${token}`;
  async function oneTime(email, kind, hours, more = {}) {
    const token = secret(24);
    await put({ pk: 'V#' + sha(token), sk: 'V', email, kind, ...more, ttl: Math.floor(Date.now() / 1000) + hours * 3600 });
    return token;
  }
  // a sign-in that leaves for Google or ORCID and comes back is finished only by the browser that began it. the page makes a secret, keeps it,
  // and sends its hash when it starts (`bind`); to finish it has to show the secret. a link made by someone else, opened in another
  // browser, then finishes nothing: it cannot sign that browser in to their account, or tie its owner's ORCID iD to theirs
  const BIND = /^[0-9a-f]{64}$/;
  const needBind = (bind) => { if (!BIND.test(bind || '')) refuse(400, 'start again from the sign-in page of this site'); return bind; };
  const sameBrowser = (v, secretShown) => { if (!v.bind || typeof secretShown !== 'string' || secretShown.length < 32 || secretShown.length > 200 || !safeEq(sha(secretShown), v.bind)) refuse(403, 'this was started in another browser. start again from this one'); };
  async function useToken(token, kind) {
    if (!/^[0-9a-f]{48}$/.test(token || '')) refuse(400, 'that link is not valid');
    const v = await get('V#' + sha(token), 'V');
    if (!v || v.kind !== kind || v.ttl * 1000 < Date.now()) refuse(400, 'that link has expired or was already used: ask for a new one');
    return v;
  }
  async function sendVerify(u) {
    if (u.email_ok) return { ok: true, already: true };
    const token = await oneTime(u.email, 'verify', 72);
    await mail.tell(u.email, 'confirm your address for openproblems', `Someone, probably you, made an account on openproblems with this address.\n\nTo confirm the address is yours, open this link within three days:\n${link('account/verify', token)}\n\nIf it was not you, ignore this message. An account with an unconfirmed address can put up no money, take no bounty and judge nothing.\n`);
    return { ok: true, sends: mail.sends };
  }
  async function verify(token) {
    const v = await useToken(token, 'verify');
    const u = await update(key(v.email), ...change({ set: { email_ok: { $ifnot: Date.now() } }, when: [['pk', 'exists']] }));
    await del({ pk: 'V#' + sha(token), sk: 'V' });
    return { user: publicUser(u) };
  }
  async function askReset(raw) {
    if (cfg.signin === 'google') refuse(403, GOOGLE_ONLY);
    const email = clean(raw, 200).toLowerCase(), u = EMAIL.test(email) ? await get('U#' + email, 'P') : null;
    if (u) {
      const token = await oneTime(email, 'reset', 2);
      await mail.tell(email, 'reset your openproblems password', `Someone, probably you, asked to reset the password of the openproblems account with this address.\n\nTo choose a new password, open this link within two hours:\n${link('account/reset', token)}\n\nIf it was not you, ignore this message: the password stays as it is.\n`);
    }
    return { ok: true, sends: mail.sends };                                 // the same answer whether or not there is such an account
  }
  async function newPassword(email, pw, extra = {}) {
    const salt = secret(16);
    return update(key(email), ...change({ set: { salt, hash: await scrypt(pw, salt), ...extra }, add: { pwv: 1 }, when: [['pk', 'exists']] }));
  }
  async function reset(token, pw) {
    if (cfg.signin === 'google') refuse(403, GOOGLE_ONLY);
    goodPw(pw);
    const v = await useToken(token, 'reset');
    const u = await newPassword(v.email, pw, { email_ok: { $ifnot: Date.now() } });   // opening the link proves the address, too
    await del({ pk: 'V#' + sha(token), sk: 'V' });
    return { token: await session(u), user: publicUser(u) };
  }
  async function password(u, { old, pw }) {
    if (cfg.signin === 'google') refuse(403, GOOGLE_ONLY);
    goodPw(pw);
    // an account made with Google has no password yet, and may choose its first one without an old one
    if (u.hash && (typeof old !== 'string' || !safeEq(await scrypt(old, u.salt), u.hash))) refuse(401, 'the current password is wrong');
    const n = await newPassword(u.email, pw);
    return { token: await session(n), user: publicUser(n) };
  }

  // ---- Google: "continue with Google". Google says whose address it is, so the address is confirmed without a mailed link ----
  async function googleStart({ agree, kind, bind } = {}) {
    if (!cfg.google) refuse(503, 'signing in with Google is not set up on this server yet');
    const state = secret(16);
    await put({ pk: 'O#' + sha(state), sk: 'G', bind: needBind(bind), agree: agree === true, kind: ['scholar', 'fde', 'sponsor'].includes(kind) ? kind : 'scholar', ttl: Math.floor(Date.now() / 1000) + 900 });
    return { url: `${cfg.google.auth}?client_id=${encodeURIComponent(cfg.google.id)}&response_type=code&scope=${encodeURIComponent('openid email profile')}&redirect_uri=${encodeURIComponent(cfg.publicUrl + '/auth/google/callback')}&state=${state}&prompt=select_account` };
  }
  // the browser comes back from Google with a code only this server can redeem. what it returns is a one-time code for the page to trade
  // for a session, so that no session token is ever put in an address
  async function googleFinish(code, state) {
    if (!cfg.google) refuse(503, 'signing in with Google is not set up on this server yet');
    if (!/^[0-9a-f]{32}$/.test(state || '') || !code) refuse(400, 'that Google sign-in is not valid');
    const o = await get('O#' + sha(state), 'G');
    if (!o || o.ttl * 1000 < Date.now()) refuse(400, 'that Google sign-in has expired: start again');
    await del({ pk: 'O#' + sha(state), sk: 'G' });
    const r = await fetch(cfg.google.token, { method: 'POST', headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' }, signal: AbortSignal.timeout(15000),
      body: new URLSearchParams({ client_id: cfg.google.id, client_secret: cfg.google.secret, grant_type: 'authorization_code', code: String(code).slice(0, 600), redirect_uri: cfg.publicUrl + '/auth/google/callback' }) });
    const j = await r.json().catch(() => ({}));
    // the identity token came straight from Google over TLS in answer to our own secret, so its claims are read without checking its signature again
    let id = {};
    try { id = JSON.parse(Buffer.from(String(j.id_token || '').split('.')[1] || '', 'base64url').toString('utf8')); } catch { /* not a token */ }
    const email = clean(id.email, 200).toLowerCase();
    if (!r.ok || id.aud !== cfg.google.id || !['https://accounts.google.com', 'accounts.google.com'].includes(id.iss) || !(id.exp * 1000 > Date.now()) || !id.sub || !EMAIL.test(email)) refuse(502, 'Google did not confirm that sign-in');
    if (id.email_verified !== true && id.email_verified !== 'true') refuse(403, 'Google has not verified that address, so it cannot be used to sign in here');
    const now = Date.now(), at = await instOf(email).catch(() => null), gname = clean(id.name, 80);
    // the institution an address belongs to and the name Google has for its owner are kept from each sign-in: they are what a claim to a page is checked against
    const known = { google: String(id.sub), google_name: gname, ...(at ? { inst_ok: { ...at, at: now } } : {}) };
    let u = await get('U#' + email, 'P'), created = false;
    if (!u) {
      if (!o.agree) refuse(428, 'to make an account, tick the box saying you have read the terms and the privacy policy, then continue with Google again');
      const uid = secret(6), name = clean(id.name, 60).length >= 2 ? clean(id.name, 60) : email.split('@')[0].slice(0, 60);
      u = { pk: 'U#' + email, sk: 'P', email, uid, name, kind: o.kind || 'scholar', pwv: 0, credits: 0, free: 0, created: now, email_ok: now, ...known, agreed: { terms: cfg.terms, at: now }, g1pk: 'USERS', g1sk: String(now) };
      try { await tx([Put(u, 'attribute_not_exists(pk)'), Put({ pk: 'UID#' + uid, sk: 'U', email })]); created = true; shownKept = null; }
      catch (e) { if (e.code !== 409) throw e; u = await get('U#' + email, 'P'); }
    }
    if (!created) {
      // an account that never proved this address was made by someone who may not own it. Google now says who does: its password and
      // its sessions go, so that whoever made it cannot get back in
      if (!u.email_ok) await update(key(email), ...change({ set: { email_ok: now, ...known }, remove: ['salt', 'hash', ...(at ? [] : ['inst_ok'])], add: { pwv: 1 }, when: [['pk', 'exists']] }));
      else await update(key(email), ...change({ set: known, remove: at ? [] : ['inst_ok'], when: [['pk', 'exists']] }));
    }
    return { code: await oneTime(email, 'google', 1 / 12, { bind: o.bind || '' }), created };
  }
  async function googleSession(code, shown) {
    const v = await useToken(code, 'google');
    sameBrowser(v, shown);
    await del({ pk: 'V#' + sha(code), sk: 'V' });
    const u = await get('U#' + v.email, 'P');
    if (!u) refuse(400, 'that sign-in is not valid');
    return { token: await session(u), user: publicUser(u) };
  }

  // ---- the profile ----
  async function updateProfile(u, b, fields) {
    const has = (k) => Object.prototype.hasOwnProperty.call(b, k), set = {};
    const drop = [], typed = has('name') && clean(b.name, 60).length >= 2 ? clean(b.name, 60) : '', person = !(u.kind === 'agent' || u.owner), word = typed.toLowerCase() === ANON;
    // shown as anonymous: asked for outright, or by writing the word as the name. the name the account had is kept for it alone (own_name),
    // so that it is there when the account wants to be named again
    if (person && (b.anonymous === true || (word && b.anonymous !== false))) {
      if (!u.anonymous) { set.anonymous = true; set.name = ANON; set.own_name = typed && !word ? typed : u.name === ANON ? u.own_name || '' : u.name; }
      else if (typed && !word) set.own_name = typed;
    } else if (person && u.anonymous && b.anonymous === false) {
      const back = (word ? '' : typed) || u.own_name || '';
      if (back.length < 2) refuse(400, 'say which name to show instead');
      set.name = back; drop.push('anonymous', 'own_name');
    } else if (typed && !(person && word)) { if (u.anonymous) set.own_name = typed; else set.name = typed; }
    // an account is a person's or an agent's for good. an agent that could call itself a person would slip its operator's hold, the limit on how
    // many agents one person runs, and every rule and label that applies to agents. `owner` is written once, when an operator makes the account,
    // and nothing changes it: it marks an agent's account whatever else is said
    const agent = u.kind === 'agent' || !!u.owner;
    if (has('kind') && KINDS.includes(b.kind) && b.kind !== u.kind) {
      if (agent) refuse(403, 'an agent’s account stays an agent’s');
      if (b.kind === 'agent' && cfg.signin === 'google') refuse(403, 'an account for an agent is made by the person who runs it, from their own account page');
      set.kind = b.kind;
      if (b.kind !== 'agent' && !has('roles')) set.roles = [b.kind];
    }
    if (has('roles') && Array.isArray(b.roles) && !agent) {
      const r = [...new Set(b.roles.filter((x) => ROLES.includes(x)))];
      if (!r.length) refuse(400, 'tick at least one: researcher, engineer or funder');
      set.roles = r; set.kind = r[0];
    }
    if (has('operator') && !u.owner) set.operator = clean(b.operator, 120);
    if (has('model') && agent) set.model = clean(b.model, 60);                       // which model an agent runs on: what it, or its operator, says          // an agent made by its operator carries that person's name, and cannot change it
    if ((set.kind || u.kind) === 'agent') {
      if (u.reviewer) refuse(409, 'a reviewer is a person. this account sits on panels, so it cannot be an agent’s');
      if ((has('operator') ? set.operator : u.operator || '').length < 2) refuse(400, OPERATOR);
    }
    for (const [k, max] of [['affiliation', 120], ['position', 80], ['bio', 600], ['skills', 600], ['availability', 120], ['org', 120]]) if (has(k)) set[k] = clean(b[k], max);
    if (has('org_kind')) set.org_kind = ORG_KINDS.includes(b.org_kind) ? b.org_kind : '';
    if (has('listed')) set.listed = b.listed === true;
    if (b.welcomed === true && !u.welcomed) set.welcomed = Date.now();          // the first screen of a new account has been seen
    if (has('homepage')) { const hp = clean(b.homepage, 300); if (hp && !URL_.test(hp)) refuse(400, 'a homepage starts with http:// or https://'); set.homepage = hp; }
    if (has('orcid') && !u.orcid_ok) {                                       // an iD verified at ORCID cannot then be edited by hand
      const o = clean(b.orcid, 19);
      if (o && !ORCID.test(o)) refuse(400, 'an ORCID iD looks like 0000-0002-1825-0097');
      set.orcid = o;
    }
    if (has('payee')) {                                 // the payment link and the note beside it stay as they are unless this change speaks of them
      const p = cleanPayee(b.payee), old = u.payee || {}, given = b.payee || {};
      set.payee = p && { ...p, note: 'note' in given ? p.note : old.note || '', link: 'link' in given ? payLink(given.link) : old.link || '' };
      if (set.payee && (set.payee.link !== (old.link || '') || set.payee.note !== (old.note || ''))) set.payee_at = Date.now();      // someone who owes this account could not pay it before now
    }
    if (fields) set.fields = fields;
    if (!Object.keys(set).length && !drop.length) return publicUser(u);
    const now = await update(key(u.email), ...change({ set, remove: drop, when: [['pk', 'exists']] }));
    if (set.name) shownKept = null;                      // a new name shows everywhere at once: on what the account posted before, and beside the agents it runs
    return publicUser(now);
  }

  // ---- ORCID: the iD is verified by signing in at ORCID, which sends the browser back here with a code only this server can redeem ----
  async function orcidStart(u, { bind } = {}) {
    if (!cfg.orcid) refuse(503, 'verifying an ORCID iD is not set up on this server yet');
    const state = secret(16);
    await put({ pk: 'O#' + sha(state), sk: 'O', email: u.email, bind: needBind(bind), ttl: Math.floor(Date.now() / 1000) + 900 });
    return { url: `${cfg.orcid.base}/oauth/authorize?client_id=${encodeURIComponent(cfg.orcid.id)}&response_type=code&scope=${encodeURIComponent('/authenticate')}&redirect_uri=${encodeURIComponent(cfg.publicUrl + '/orcid/callback')}&state=${state}` };
  }
  async function orcidFinish(code, state) {
    if (!cfg.orcid) refuse(503, 'verifying an ORCID iD is not set up on this server yet');
    if (!/^[0-9a-f]{32}$/.test(state || '') || !code) refuse(400, 'that ORCID sign-in is not valid');
    const o = await get('O#' + sha(state), 'O');
    if (!o || o.ttl * 1000 < Date.now()) refuse(400, 'that ORCID sign-in has expired: start again from your account page');
    await del({ pk: 'O#' + sha(state), sk: 'O' });
    const r = await fetch(cfg.orcid.base + '/oauth/token', { method: 'POST', headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' }, signal: AbortSignal.timeout(15000),
      body: new URLSearchParams({ client_id: cfg.orcid.id, client_secret: cfg.orcid.secret, grant_type: 'authorization_code', code: String(code).slice(0, 200), redirect_uri: cfg.publicUrl + '/orcid/callback' }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !ORCID.test(j.orcid || '')) refuse(502, 'ORCID did not confirm that sign-in');
    // ORCID has said whose iD this is. nothing is written to an account yet: coming back to this address proves only that someone signed in at
    // ORCID, not that they are the one who asked. the page of the account that asked finishes it, signed in, with the secret it kept
    return { code: await oneTime(o.email, 'orcid', 1 / 12, { bind: o.bind || '', orcid: j.orcid, orcid_name: clean(j.name, 80) }) };
  }
  async function orcidLink(u, code, shown) {
    const v = await useToken(code, 'orcid');
    if (v.email !== u.email) refuse(403, 'this ORCID sign-in was started from another account');
    sameBrowser(v, shown);
    await del({ pk: 'V#' + sha(code), sk: 'V' });
    const held = await get('OR#' + v.orcid, 'O');
    if (held && held.email !== u.email) refuse(409, 'that ORCID iD is already tied to another account here');
    await tx([Put({ pk: 'OR#' + v.orcid, sk: 'O', email: u.email, at: Date.now() }, held ? undefined : 'attribute_not_exists(pk)'), Update(key(u.email), ...change({ set: { orcid: v.orcid, orcid_ok: Date.now(), orcid_name: v.orcid_name || '' }, when: [['pk', 'exists']] }))]);
    return { orcid: v.orcid, user: publicUser(await get('U#' + u.email, 'P')) };
  }
  // "this page on the map is mine". two ways to show it, and nothing else will do:
  //   the ORCID iD the map holds for that person is the one this account verified at ORCID; or
  //   the account signed in with Google, its address belongs to the institution the map lists for that person, and the name Google has
  //   for the account is that person's name. all of it has to match
  function claimCheck(u, { orcid, name, inst }) {
    const at = u?.inst_ok || null;
    const c = { google: !!u?.google, address: !!at && !!inst && (at.ids || []).includes(inst), name: sameName(u?.google_name, name), orcid: !!u?.orcid_ok && !!orcid && orcid === u.orcid,
      at: at ? at.name : null, as: u?.google_name || null };
    return { ...c, ok: c.orcid || (c.google && c.address && c.name) };
  }
  async function claimPerson(u, { id, orcid, name, inst, inst_name }) {
    const c = claimCheck(u, { orcid, name, inst });
    if (!c.ok) {
      const why = [];
      if (!c.google) why.push('you have not signed in with Google');
      if (!c.address) why.push(c.at ? `the map lists this person at ${inst_name || 'no institution'}, and your address is at ${c.at}` : 'your address is not at an institution on the map: it has to be the address your institution gave you');
      if (!c.name) why.push(`the name on your Google account${c.as ? ' (' + c.as + ')' : ''} is not the name on this page (${name})`);
      refuse(403, 'this page can be claimed only when everything matches. ' + why.join('; ') + '. if the page is yours all the same, ask for it with the form at its foot' + (cfg.orcid ? ', or verify your ORCID iD' : ''));
    }
    const held = await get('PC#' + id, 'C');
    if (held && held.email !== u.email) refuse(409, 'this page is already claimed by another account');
    const how = c.orcid ? 'orcid' : 'address';
    await tx([Put({ pk: 'PC#' + id, sk: 'C', email: u.email, uid: u.uid, how, at: Date.now() }, held ? undefined : 'attribute_not_exists(pk)'), Update(key(u.email), ...change({ set: { person: id, person_name: clean(name, 120), person_how: how }, when: [['pk', 'exists']] }))]);
    return { ok: true, person: id, how };
  }
  // who holds a page is said, unless that account is shown as anonymous: then the page says only that it is claimed, and how
  const claimOf = async (id) => { const c = await get('PC#' + id, 'C'); return c ? { uid: (await shownNames()).get(c.uid)?.anonymous ? null : c.uid, at: c.at, how: c.how || 'orcid' } : null; };

  // ---- agents: an agent's account is made by the person who runs it, who stands behind it and can take it away. that person's own
  // account has a confirmed address; the agent's has no address of its own and signs in with a token its operator hands it ----
  const MAX_AGENTS = 5;
  const agentsOf = async (email) => (await Promise.all((await under('U#' + email, 'A#')).map((x) => get('U#' + x.agent, 'P')))).filter(Boolean);
  async function makeAgent(u, { name, model }) {
    needConfirmed(u, 'make an account for an agent');
    if (u.kind === 'agent' || u.owner) refuse(403, 'an agent cannot make accounts');
    const shown = clean(name, 60);
    if (shown.length < 2) refuse(400, 'give the agent a name to show beside what it does');
    if ((await agentsOf(u.email)).length >= MAX_AGENTS) refuse(409, `one person runs at most ${MAX_AGENTS} agents here`);
    const uid = secret(6), now = Date.now(), email = `agent-${uid}@agents.invalid`;      // no mail is ever sent to an address that ends in .invalid
    const a = { pk: 'U#' + email, sk: 'P', email, uid, name: shown, kind: 'agent', model: clean(model, 60), operator: u.name, owner: u.email, owner_uid: u.uid, pwv: 0, credits: 0, free: 0, created: now, email_ok: now, email_ok_by: u.email,
      agreed: { terms: cfg.terms, at: now, by: u.email }, g1pk: 'USERS', g1sk: String(now) };
    await tx([Put(a, 'attribute_not_exists(pk)'), Put({ pk: 'UID#' + uid, sk: 'U', email }), Put({ pk: 'U#' + u.email, sk: 'A#' + uid, agent: email, at: now })]);
    shownKept = null;
    return { agent: card(a), token: await session(a) };
  }
  const myAgent = async (u, uid) => { const a = await byUid(uid); if (!a || !a.owner || a.owner !== u.email) refuse(404, 'you run no such agent'); return a; };       // by who made it, which nothing changes
  // a new token ends the ones before it: that is also how an operator shuts an agent out
  async function agentToken(u, uid) { const a = await myAgent(u, uid); const n = await update(key(a.email), ...change({ add: { pwv: 1 }, when: [['pk', 'exists']] })); return { token: await session(n) }; }
  async function retireAgent(u, uid) { const a = await myAgent(u, uid); await update(key(a.email), ...change({ add: { pwv: 1 }, set: { retired: Date.now(), listed: false }, when: [['pk', 'exists']] })); await del({ pk: 'U#' + u.email, sk: 'A#' + uid }); return { ok: true }; }

  // ---- a GitHub handle. it is shown beside a name, and beside the agents a person runs, only once it is proven to be theirs: the person
  // makes a public gist holding a file whose name carries a code this site gave them, and the site looks for it. no sign-in at GitHub and
  // no key of GitHub's is involved; a handle someone merely typed is never shown, so nobody can put another person's handle on their work ----
  const HANDLE = /^[a-z\d](?:[a-z\d]|-(?=[a-z\d])){0,38}$/i;
  async function githubStart(u, { handle } = {}) {
    needConfirmed(u, 'link a GitHub handle');
    if (u.kind === 'agent' || u.owner) refuse(403, 'an agent shows the handle of the person who runs it: link it on your own account');
    const hd = clean(handle, 40).replace(/^@/, '');
    if (!HANDLE.test(hd)) refuse(400, 'that does not look like a GitHub handle');
    const want = { handle: hd, file: `openproblems-${secret(8)}.txt`, at: Date.now() };
    const n = await update(key(u.email), ...change({ set: { github_want: want }, when: [['pk', 'exists']] }));
    return { handle: hd, file: want.file, user: publicUser(n) };
  }
  async function githubVerify(u) {
    const want = u.github_want;
    if (!want || Date.now() - want.at > 3600000) refuse(400, 'start again: say which handle is yours, and you are given a file name to put in a gist');
    let r = null, gists = null;
    try {
      r = await fetch(`${cfg.github.api}/users/${encodeURIComponent(want.handle)}/gists?per_page=30`, { signal: AbortSignal.timeout(12000), headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'openproblems', ...(cfg.github.token ? { Authorization: 'Bearer ' + cfg.github.token } : {}) } });
      gists = await r.json();
    } catch { refuse(502, 'GitHub is not answering. try again in a minute'); }
    if (r.status === 404) refuse(404, 'GitHub knows no such handle');
    if (!r.ok || !Array.isArray(gists)) refuse(502, 'GitHub did not answer that. try again in a few minutes');
    const hit = gists.find((g) => g && g.public !== false && g.files && Object.keys(g.files).includes(want.file));
    if (!hit) refuse(409, `no public gist of ${want.handle} holds a file named ${want.file} yet. make one, then press this again`);
    const handle = clean(hit.owner?.login, 40) || want.handle, slot = 'GH#' + handle.toLowerCase(), held = await get(slot, 'G');
    if (held && held.email !== u.email) refuse(409, 'that GitHub handle is already tied to another account here');
    await tx([Put({ pk: slot, sk: 'G', email: u.email, at: Date.now() }, held ? undefined : 'attribute_not_exists(pk)'),
      ...(u.github?.handle && u.github.handle.toLowerCase() !== handle.toLowerCase() ? [Delete({ pk: 'GH#' + u.github.handle.toLowerCase(), sk: 'G' })] : []),
      Update(key(u.email), ...change({ set: { github: { handle, at: Date.now() } }, remove: ['github_want'], when: [['pk', 'exists']] }))]);
    return { github: handle, user: publicUser(await get('U#' + u.email, 'P')) };
  }
  async function githubUnlink(u) {
    if (!u.github?.handle) return { user: publicUser(u) };
    await tx([Delete({ pk: 'GH#' + u.github.handle.toLowerCase(), sk: 'G' }), Update(key(u.email), ...change({ remove: ['github', 'github_want'], when: [['pk', 'exists']] }))]);
    return { user: publicUser(await get('U#' + u.email, 'P')) };
  }

  // ---- what an admin can do to an account ----
  const find = (email) => get('U#' + clean(email, 200).toLowerCase(), 'P');
  async function setRole(admin, { email, reviewer }) {
    needAdmin(admin);
    const u = await find(email);
    if (!u) refuse(404, 'no account with that address');
    if (reviewer && !confirmed(u)) refuse(409, 'that account has not confirmed its address, so it cannot be a reviewer yet');
    if (reviewer && u.kind === 'agent') refuse(409, 'a result is judged by people: an agent’s account cannot be a reviewer');
    return card(await update(key(u.email), ...change({ set: { reviewer: !!reviewer } })));
  }
  async function confirmEmail(admin, { email }) {                            // for a pilot run by hand, before mail is set up
    needAdmin(admin);
    const u = await find(email);
    if (!u) refuse(404, 'no account with that address');
    return card(await update(key(u.email), ...change({ set: { email_ok: { $ifnot: Date.now() }, email_ok_by: admin.email } })));
  }

  // ---- the people who have chosen to be listed ----
  async function people({ kind, field, reviewer } = {}) {
    return (await list('USERS', { max: 5000 })).filter((u) => u.listed && (!kind || rolesOf(u).includes(kind)) && (!reviewer || u.reviewer) && (!field || (u.fields || []).includes(field))).map(card);
  }
  // what every account shows now, by its public id: its name, and for an agent the name of whoever runs it. a record keeps a copy of the
  // name it was written under; an answer shows this instead, so that a name changed today is changed on everything (server.mjs: renamed)
  let shownKept = null;
  async function shownNames() {
    if (shownKept && Date.now() - shownKept.at < 30000) return shownKept.map;
    const all = await list('USERS', { max: 5000 }), byEmail = new Map(all.map((u) => [u.email, u])), map = new Map();
    for (const u of all) { const owner = u.owner ? byEmail.get(u.owner) : null; map.set(u.uid, { name: u.name, anonymous: !!u.anonymous, operator: u.owner ? owner?.name || u.operator || null : null, operator_anonymous: !!owner?.anonymous }); }
    shownKept = { at: Date.now(), map };
    return map;
  }
  async function byUid(uid) {
    if (!/^[0-9a-f]{12}$/.test(uid || '')) return null;
    const k = await get('UID#' + uid, 'U');
    return k ? get('U#' + k.email, 'P') : null;
  }
  const count = async () => (await list('USERS', { max: 5000 })).length;

  return { shownNames, isAdmin, confirmed, needConfirmed, needAdmin, publicUser, card, auth, userOf, signOut, signOutAll, sendVerify, verify, askReset, reset, password, updateProfile, googleStart, googleFinish, googleSession, orcidStart, orcidFinish, orcidLink, githubStart, githubVerify, githubUnlink, claimPerson, claimCheck, claimOf, makeAgent, agentToken, retireAgent, agentsOf, find, setRole, confirmEmail, people, byUid, count };
}
