// what is mathematics in a line of text and what is money: node tests/tex.mjs
import { splitMath, looksLikeMath } from '../public/tex.js';

let ok = 0, bad = 0;
const check = (name, cond, info) => { cond ? ok++ : bad++; console.log((cond ? 'ok   ' : 'FAIL ') + name + (cond ? '' : ' · ' + JSON.stringify(info))); };
const maths = (t) => splitMath(t).filter((x) => x.math !== undefined).map((x) => (x.display ? '[' + x.math + ']' : x.math));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

check('a formula between dollar signs is found', same(maths('we show $x^2 \\le n$ for all $n$'), ['x^2 \\le n', 'n']), maths('we show $x^2 \\le n$ for all $n$'));
check('money is left alone', same(maths('it costs $5 and $10 a month'), []), maths('it costs $5 and $10 a month'));
check('also with a currency before the sign', same(maths('about US$5 million, or A$7 million'), []), maths('about US$5 million, or A$7 million'));
check('and a price beside a formula', same(maths('a prize of $1,000 for bounding $f(n)$'), ['f(n)']), maths('a prize of $1,000 for bounding $f(n)$'));
check('a lone dollar sign is text', same(maths('paid in $ or in kind'), []), maths('paid in $ or in kind'));
check('words between dollar signs are not mathematics', same(maths('from $ to $ in one step'), []) && !looksLikeMath('the price') && !looksLikeMath('and then some'), maths('from $ to $ in one step'));
check('a number that opens a formula is still a formula', same(maths('at most $2^n$ and $3x+1$ steps'), ['2^n', '3x+1']), maths('at most $2^n$ and $3x+1$ steps'));
const bound = String.raw`0 < t < 2/\varrho(B)`;
check('typesets the numeric bound from problem 441505680607', same(maths(`for all $${bound}$.`), [bound]), maths(`for all $${bound}$.`));
const comparisons = ['2 = x', '2 ≤ n', String.raw`2 \le n`, String.raw`2 \le3`, String.raw`3 \geq x`, String.raw`5 \neq n`];
check('recognizes spaced comparisons beginning with a number', comparisons.every(looksLikeMath), comparisons.map(looksLikeMath));
check('comparison detection leaves amounts and price text plain', !looksLikeMath('1,200') && !looksLikeMath('5 and') && !looksLikeMath('5 off list'), ['1,200', '5 and', '5 off list'].map(looksLikeMath));
check('short symbols and functions count', ['x', 'n+1', 'O(n log n)', 'p < 0.05', 'k = 3', 'a_i', '\\mathbb{R}^n'].every(looksLikeMath), ['x', 'n+1', 'O(n log n)', 'p < 0.05', 'k = 3'].map(looksLikeMath));
check('Greek and signs typed directly count too', same(maths('the $γ$-regret case, for $α ≤ β$ and $x ∈ ℝ$'), ['γ', 'α ≤ β', 'x ∈ ℝ']), maths('the $γ$-regret case, for $α ≤ β$ and $x ∈ ℝ$'));
check('a number closed at once is a number', same(maths('edge sizes strictly greater than $2$ , in dimension $2.5$'), ['2', '2.5']) && same(maths('costs $5,$10 or $20'), []) && same(maths('from $5-$10, or $5/$10, or $3M-$5M'), []), [maths('greater than $2$ .'), maths('costs $5,$10 or $20'), maths('from $5-$10, or $5/$10, or $3M-$5M')]);
check('amounts side by side on a page are left alone', ['$1,200 paid, $300 still due', '$12k · $30k', '$5 ($6 with fees)', '$5–$10', '5$ or 10$', 'earn 5 $ to 10 $', '$3M and A$5M', '$20bn ($15bn)', 'Bearer $TOKEN" $SITE/api'].every((t) => maths(t).length === 0), ['$1,200 paid, $300 still due', '$12k · $30k', '$5 ($6 with fees)', '$5–$10', '5$ or 10$', 'earn 5 $ to 10 $', '$3M and A$5M', '$20bn ($15bn)'].map((t) => maths(t)));
check('display mathematics, both ways of writing it', same(maths('so $$\\sum_{i=1}^n i = \\frac{n(n+1)}{2}$$ and \\[ e^{i\\pi} = -1 \\]'), ['[\\sum_{i=1}^n i = \\frac{n(n+1)}{2}]', '[e^{i\\pi} = -1]']), maths('so $$\\sum_{i=1}^n i$$'));
check('the bracket form within a line', same(maths('for \\(n \\ge 3\\) it holds'), ['n \\ge 3']), maths('for \\(n \\ge 3\\) it holds'));
check('a formula does not run over a line break', same(maths('costs $x\nand $y'), []), maths('costs $x\nand $y'));
check('an escaped dollar sign is a dollar sign', same(maths('priced at \\$5, where $x$ is the count'), ['x']), maths('priced at \\$5, where $x$ is the count'));
check('the text around the mathematics is kept whole, in order', same(splitMath('a $x$ b').map((p) => p.text ?? '<' + p.math + '>'), ['a ', '<x>', ' b']), splitMath('a $x$ b'));
check('text without mathematics comes back as it was', same(splitMath('nothing to set here'), [{ text: 'nothing to set here' }]) && same(splitMath(''), []) && same(splitMath(null), []), splitMath('nothing to set here'));
check('an unclosed formula is text', same(maths('the set $\\{x : x > 0'), []) && same(maths('starts \\( and never ends'), []), maths('the set $\\{x : x > 0'));
console.log(ok, 'passed,', bad, 'failed');
process.exit(bad ? 1 : 0);
