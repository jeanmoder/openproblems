// finds the mathematics in a piece of text, so that it can be typeset. nothing here touches the page: ui.js draws what this finds.
//
// what counts as mathematics:
//   $$ … $$  and  \[ … \]   set apart, on a line of their own
//   \( … \)  and  $ … $     within a line
// a dollar sign is also money. "it costs $5 and $10" is not mathematics, and "we show $x^2 \le n$" is. so a pair of single dollar signs is
// taken as mathematics only when what stands between them reads as such, and when neither sign is doing a currency's work.

// letters and signs that mathematics is written with when it is typed directly: Greek, the letter-like signs (ℝ, ℓ), arrows, operators (≤, ∈, ∞)
const SYMBOL = /[\u0370-\u03ff\u2100-\u214f\u2190-\u21ff\u2200-\u22ff±×·]/;
const PLAIN = /^[A-Za-z0-9\s+\-*/=<>()[\]|.,:;!'&~\u0370-\u03ff\u2100-\u214f\u2190-\u21ff\u2200-\u22ff±×·]{1,40}$/;
const FN = new Set(['sin', 'cos', 'tan', 'log', 'ln', 'exp', 'max', 'min', 'sup', 'inf', 'lim', 'mod', 'gcd', 'det', 'dim', 'ker', 'deg', 'arg', 'Pr']);

function escaped(s, at) {
  let start = at;
  while (s[start - 1] === '\\') start--;
  return (at - start) % 2 === 1;
}

// does the text between two single dollar signs read as mathematics?
export function looksLikeMath(s) {
  if (!s || s !== s.trim() || s.length > 300) return false;
  if (/^\d+(\.\d+)?$/.test(s)) return true;                      // "$2$": a number closed at once is a number. money is not written so
  if (/^\d[\d,.]*(\s|$)/.test(s)) return false;                 // "5 and", "1,200": an amount of money, then prose or nothing
  if (/[\\^_{}]/.test(s)) return true;                           // a command, a power, a subscript, a group
  if (!PLAIN.test(s)) return false;
  if (!/[A-Za-z]/.test(s) && !/[=<>+*/]/.test(s) && !SYMBOL.test(s)) return false;   // a bare number is not worth setting
  // a symbol, or symbols with operators between them: no run of letters long enough to be a word, save the names of functions
  return (s.match(/[A-Za-z]+/g) || []).every((w) => w.length <= 2 || FN.has(w));
}

// [{ text }] and [{ math, display }] in the order they stand. `math` is the source without its delimiters
export function splitMath(text) {
  const s = String(text ?? ''), out = [];
  let from = 0, i = 0;
  const flush = (to) => { if (to > from) out.push({ text: s.slice(from, to) }); };
  const take = (start, end, math, display) => { flush(start); out.push({ math, display }); from = i = end; };
  while (i < s.length) {
    const c = s[i];
    if (c === '\\' && (s[i + 1] === '[' || s[i + 1] === '(')) {
      const display = s[i + 1] === '[', close = s.indexOf(display ? '\\]' : '\\)', i + 2);
      if (close > i + 2 && close - i <= 3000) { take(i, close + 2, s.slice(i + 2, close).trim(), display); continue; }
      i += 2; continue;
    }
    if (c !== '$' || escaped(s, i)) { i++; continue; }      // a dollar sign written as \$ is a dollar sign
    if (s[i + 1] === '$') {
      const close = s.indexOf('$$', i + 2);
      if (close > i + 2 && close - i <= 3000) { take(i, close + 2, s.slice(i + 2, close).trim(), true); continue; }
      i += 2; continue;
    }
    // one dollar sign. it opens mathematics only if it is not a currency's ("US$5", "A$7"), a matching one closes it on the same line,
    // that one is not itself the start of an amount ("… and $10"), and what lies between reads as mathematics
    const line = s.indexOf('\n', i + 1);
    let close = s.indexOf('$', i + 1);
    while (close >= 0 && (line < 0 || close < line) && escaped(s, close)) close = s.indexOf('$', close + 1);
    const inside = close > i ? s.slice(i + 1, close) : '';
    if (close > i + 1 && (line < 0 || close < line) && !/[A-Za-z0-9]/.test(s[i - 1] || '') && !/\d/.test(s[close + 1] || '') && looksLikeMath(inside)) { take(i, close + 1, inside, false); continue; }
    i++;
  }
  flush(s.length);
  return out;
}
