// openproblems — the one DynamoDB table the platform side is kept in, and the small tools its modules share.
// One table (pk, sk, and gsi1 on g1pk/g1sk for listings). Every change that touches money or two records is a transaction.
//
//   U#<email>    P                 a user: name, kind (scholar | sponsor | fde), password hash, prepaid balance, profile, what is verified
//   U#<email>    L#<ts>#<id>       one line of that user's prepaid balance
//   U#<email>    PM#<id> / AW#<id> / RF#<id>    pointers to their payments, awards and refund requests
//   UID#<uid>    U                 the public handle of a user -> their email (emails are never shown)
//   K#<sha256>   K                 a session token (expires by ttl)
//   V#<sha256>   V                 a one-time link: confirm an address, or reset a password (expires by ttl)
//   O#<sha256>   O                 an ORCID sign-in in progress (expires by ttl);   OR#<orcid> O   the account an ORCID iD is tied to
//   T#<target>   C                 tallies for a thing: pushes n, review counts rv_*        (g1: COUNT)
//   T#<target>   V#<who>           one push
//   T#<target>   P#<id>            a post under it                                           (g1: FEED)
//   T#<target>   R#<email>         one reviewer's verdict on it
//   T#<target>   B#<id> / D#<id>   pointers to bounties / cases on it
//   B#<id>       M                 a bounty                                                  (g1: BOUNTY)
//   B#<id>       F#<id>            one contribution of money to it
//   B#<id>       G#<email>         one person's pledge to it: a promise to give when a result is accepted;   U#<email> G#<bounty>  the pointer to it
//   Q#<id>       M                 a problem someone submitted themselves (its target is ask:<id>)        (g1: ASK);   U#<email> Q#<id>  the pointer to it
//   C#<id>       M                 a case                                                    (g1: CASE)
//   C#<id>       E#<ts>            one event on a case's timeline
//   C#<id>       RV#<round>#<email>  one panel member's vote on the result submitted in that round
//   P#<id>       M                 a payment someone owes or has made                        (g1: PAYMENT)
//   W#<id>       M                 an award: money owed to whoever did accepted work         (g1: AWARD)
//   RF#<id>      M                 a request to have a prepaid balance returned              (g1: REFUND)
//   LG#<scope>   <ts>#<id>         one line of the money ledger: from, to, amount            (g1: LEDGER)
//   FUND         POOL              the fund's money that is tied to no problem
//   SEQ          <name>            a counter (award numbers)
//   REQ#<id>     M                 a request about a person's page: correct it, remove it   (g1: REQUEST)
//   HIDE         author:<id>       a person's page taken down at their request
import crypto from 'node:crypto';
import { DynamoDBClient } from '@aws-sdk/client-dynamodb';
import { DynamoDBDocumentClient, GetCommand, PutCommand, QueryCommand, TransactWriteCommand, UpdateCommand, DeleteCommand } from '@aws-sdk/lib-dynamodb';

export const sha = (s) => crypto.createHash('sha256').update(s).digest('hex');
export const scrypt = (pw, salt) => new Promise((res, rej) => crypto.scrypt(pw, salt, 32, (e, k) => (e ? rej(e) : res(k.toString('hex')))));
export const safeEq = (a, b) => a.length === b.length && crypto.timingSafeEqual(Buffer.from(a), Buffer.from(b));
export const newId = () => Date.now().toString(36) + crypto.randomBytes(4).toString('hex');
export const secret = (n = 24) => crypto.randomBytes(n).toString('hex');
export const stamp = (now = Date.now()) => String(now).padStart(15, '0') + '#' + crypto.randomBytes(3).toString('hex');
export const clean = (s, max) => String(s ?? '').normalize('NFKC').replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max);
export class Refused extends Error { constructor(code, msg) { super(msg); this.code = code; } }
export const refuse = (code, msg) => { throw new Refused(code, msg); };
export const dollars = (n) => '$' + Number(n).toLocaleString('en-US');

// one update, written as plain objects. every attribute name is aliased, so a reserved word (status, name, hash, free, method, ref…) cannot break it.
//   change({ set: { status: 'open', seen: { $ifnot: now } }, add: { funded: 50 }, remove: ['case'], when: [['status', '=', 'awaiting funds'], ['pk', 'exists']] })
// returns [expression, values, names, condition] to spread into update(key, …) or Update(key, …)
export function change({ set, add, remove, when } = {}) {
  const names = {}, values = {}; let i = 0;
  const N = (k) => { names['#' + k] = k; return '#' + k; }, V = (v) => { const a = ':v' + i++; values[a] = v; return a; };
  const parts = [];
  if (set && Object.keys(set).length) parts.push('set ' + Object.entries(set).map(([k, v]) => (v && typeof v === 'object' && '$ifnot' in v ? `${N(k)} = if_not_exists(${N(k)}, ${V(v.$ifnot)})` : `${N(k)} = ${V(v)}`)).join(', '));
  if (add && Object.keys(add).length) parts.push('add ' + Object.entries(add).map(([k, v]) => `${N(k)} ${V(v)}`).join(', '));
  if (remove && remove.length) parts.push('remove ' + remove.map(N).join(', '));
  const cond = (when || []).map(([k, op, v]) => (op === 'exists' ? `attribute_exists(${N(k)})` : op === 'missing' ? `attribute_not_exists(${N(k)})` : op === 'in' ? `${N(k)} in (${v.map(V).join(', ')})` : `${N(k)} ${op} ${V(v)}`)).join(' and ');
  return [parts.join(' '), Object.keys(values).length ? values : undefined, Object.keys(names).length ? names : undefined, cond || undefined];
}

export function makeStore({ region, table }) {
  const ddb = DynamoDBDocumentClient.from(new DynamoDBClient({ region }), { marshallOptions: { removeUndefinedValues: true } });
  const T = table;
  const get = async (pk, sk) => (await ddb.send(new GetCommand({ TableName: T, Key: { pk, sk }, ConsistentRead: true }))).Item || null;   // a stage or balance just written must be what the next request sees
  async function query(params, max = 2000) {
    const out = []; let ExclusiveStartKey;
    do {
      const r = await ddb.send(new QueryCommand({ TableName: T, ...params, ExclusiveStartKey }));
      out.push(...(r.Items || [])); ExclusiveStartKey = r.LastEvaluatedKey;
    } while (ExclusiveStartKey && out.length < max && !params.Limit);
    return out;
  }
  const under = (pk, prefix, opts = {}) => query({ KeyConditionExpression: 'pk = :p and begins_with(sk, :s)', ExpressionAttributeValues: { ':p': pk, ':s': prefix }, ScanIndexForward: !opts.desc, ConsistentRead: true, ...(opts.limit ? { Limit: opts.limit } : {}) }, opts.max || 2000);
  const fresh = (g1pk, opts = {}) => query({ IndexName: 'gsi1', KeyConditionExpression: 'g1pk = :p' + (opts.prefix ? ' and begins_with(g1sk, :s)' : ''),
    ExpressionAttributeValues: { ':p': g1pk, ...(opts.prefix ? { ':s': opts.prefix } : {}) }, ScanIndexForward: !!opts.asc, ...(opts.limit ? { Limit: opts.limit } : {}) }, opts.max || 2000);
  // a list read through the index can be thousands of records, and many pages that need no sign-in ask for one. so a list is kept for a few
  // seconds and handed to whoever asks next: a burst of readers makes one query, not one each. nothing is kept while something was written a
  // moment ago, since the index trails a write by an instant and whoever just wrote must see what they wrote; and every write drops what is kept
  const LIST_MS = process.env.LIST_CACHE_MS === undefined ? 10000 : Math.max(0, +process.env.LIST_CACHE_MS || 0), SETTLE_MS = 1500, kept = new Map();
  let wroteAt = 0;
  const wrote = () => { wroteAt = Date.now(); kept.clear(); };
  const list = (g1pk, opts = {}) => {
    const k = g1pk + '|' + JSON.stringify(opts), now = Date.now(), c = kept.get(k);
    if (c && now - c.at < LIST_MS) return c.rows.then((rows) => rows.slice());        // a copy of the list: the caller may sort or cut it
    const rows = fresh(g1pk, opts);
    if (LIST_MS > 0 && now - wroteAt > SETTLE_MS) { if (kept.size > 200) kept.clear(); kept.set(k, { at: now, rows }); rows.catch(() => kept.delete(k)); }
    return rows;
  };
  const tx = async (items) => {
    wrote();
    try { await ddb.send(new TransactWriteCommand({ TransactItems: items })); wrote(); }
    catch (e) { if (e.name === 'TransactionCanceledException') refuse(409, e.CancellationReasons?.some((r) => r.Code === 'ConditionalCheckFailed') ? 'that could not be done: the record changed, or the balance is too low' : 'try again'); throw e; }
  };
  // one write, and the same writes as items of a transaction
  const spec = (Key, expr, values, names, cond) => ({ TableName: T, Key, UpdateExpression: expr, ...(values ? { ExpressionAttributeValues: values } : {}), ...(names ? { ExpressionAttributeNames: names } : {}), ...(cond ? { ConditionExpression: cond } : {}) });
  const after = (p) => { wrote(); return p.finally(wrote); };       // dropped before the write and again once it has landed
  const put = (Item, cond) => after(ddb.send(new PutCommand({ TableName: T, Item, ...(cond ? { ConditionExpression: cond } : {}) })));
  const update = (Key, expr, values, names, cond) => after(ddb.send(new UpdateCommand({ ...spec(Key, expr, values, names, cond), ReturnValues: 'ALL_NEW' }))).then((r) => r.Attributes);
  const del = (Key) => after(ddb.send(new DeleteCommand({ TableName: T, Key })));
  const Put = (Item, cond) => ({ Put: { TableName: T, Item, ...(cond ? { ConditionExpression: cond } : {}) } });
  const Update = (Key, expr, values, names, cond) => ({ Update: spec(Key, expr, values, names, cond) });
  const Delete = (Key, cond) => ({ Delete: { TableName: T, Key, ...(cond ? { ConditionExpression: cond } : {}) } });
  const next = async (name) => (await update({ pk: 'SEQ', sk: name }, 'add n :one', { ':one': 1 })).n;      // a number that is never given out twice
  return { ddb, T, get, query, under, list, tx, put, update, del, Put, Update, Delete, next };
}
