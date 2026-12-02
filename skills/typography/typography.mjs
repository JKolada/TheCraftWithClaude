/**
 * Typography glue — reference implementation for the `typography` skill (The Craft, chapter 10).
 * Pure ESM, no dependencies. Copy into a project's lib/ and wire it where ALL user-facing text passes
 * (see SKILL.md §3). This file is the spec: word lists live here, not in a parallel document.
 *
 * Correctness rules:
 *   1. The whitespace after a short word is REPLACED by U+00A0, never appended — a normal space left after the
 *      hard one is a fresh break opportunity and the orphan silently returns.
 *   2. Insert the U+00A0 CHARACTER, not the `&nbsp;` entity — escape-safe in every template engine.
 * Never touched: tag interiors/attributes, <script>/<style>/<pre>/<code>/<kbd>/<samp>/<textarea>, <head>.
 * Idempotent.
 */

export const NBSP = ' ';
const WS = '[ \\t\\r\\n]+';   // normal whitespace only — NOT U+00A0 (idempotence)
const MARK = '';        // placeholder for a masked tag/protected block (private-use char, not a letter)

// Polish: one-letter words a i o u w z (+ capitals). The next token may be a word, digit, opening bracket/quote or a tag.
const PL_ONE_LETTER = new RegExp(`(?<![\\p{L}\\p{N}_])([aiouwzAIOUWZ])${WS}(?=[\\p{L}\\p{N}(\\[„"«${MARK}])`, 'gu');
// Polish: number → unit / currency / percent / short abbreviation ("100 mleka" must NOT match "m"/"ml").
const PL_NUM_UNIT = new RegExp(
  `(\\d)${WS}(?=(?:zł|gr|%|‰|r\\.|w\\.|wiek|lata|lat|dni|godz\\.?|min\\.?|sek\\.?|tys\\.?|mln|mld|kg|dag|mg|ml|cl|hl|km|dm|cm|mm|nr|m|l|g|h|px|kB|MB|GB|ms|s)(?![\\p{L}.]))`,
  'gu',
);
// Polish: abbreviation or § → number (art. 8, § 4, nr 12, pkt 3).
const PL_ABBR_NUM = new RegExp(`(^|[\\s(${MARK}])((?:art|ust|pkt|poz|nr|str|tab|rys|par|rozdz)\\.?|§)${WS}(?=\\d)`, 'gu');
// English: short sentence starters.
const EN_STARTER = new RegExp(`(?<=[.!?][ \\t\\r\\n]|^|${MARK})(I|It|He|She|We|In|On|At|By|No|My|An|A)${WS}(?=[A-Za-z${MARK}])`, 'g');

/** Glue plain text (no tags) for a language code ("pl", "pl-PL", "en"…). Unknown languages pass through. */
export function glueText(t, lang) {
  if (lang.startsWith('pl')) {
    return t.replace(PL_ONE_LETTER, `$1${NBSP}`).replace(PL_NUM_UNIT, `$1${NBSP}`).replace(PL_ABBR_NUM, `$1$2${NBSP}`);
  }
  if (lang.startsWith('en')) return t.replace(EN_STARTER, `$1${NBSP}`);
  return t;
}

const PROTECTED = /<(script|style|pre|code|kbd|samp|textarea)\b[\s\S]*?<\/\1\s*>|<!--[\s\S]*?-->|<[^>]*>/gi;

/** Glue an HTML fragment: mask tags and protected blocks, glue the text, restore. */
export function glueHtml(html, lang) {
  const kept = [];
  const masked = String(html).replace(PROTECTED, (m) => { kept.push(m); return MARK; });
  let i = 0;
  return glueText(masked, lang).replace(new RegExp(MARK, 'g'), () => kept[i++]);
}

/** Glue a full page: only <body>; language from <html lang> (or the fallback). */
export function glueDocument(doc, fallbackLang = 'pl') {
  const lang = (doc.match(/<html[^>]*\blang="([^"]+)"/i)?.[1] ?? fallbackLang).toLowerCase();
  const m = doc.match(/<body[^>]*>/i);
  if (!m || m.index === undefined) return glueHtml(doc, lang);
  const cut = m.index + m[0].length;
  return doc.slice(0, cut) + glueHtml(doc.slice(cut), lang);
}

/** Test cases to copy into the project's test suite: [input, lang, expected]. */
export const CASES = [
  ['Mieszkam w Szkocji i z kotem.', 'pl', `Mieszkam w${NBSP}Szkocji i${NBSP}z${NBSP}kotem.`],
  ['od 2002 r. za 100 zł, art. 8 oraz § 4', 'pl', `od 2002${NBSP}r. za 100${NBSP}zł, art.${NBSP}8 oraz §${NBSP}4`],
  ['a\n      potem', 'pl', `a${NBSP}potem`],
  ['100 mleka', 'pl', '100 mleka'],
  ['<a title="w domu" href="/w a">link</a>', 'pl', '<a title="w domu" href="/w a">link</a>'],
  ['<code>git log -S w a</code>', 'pl', '<code>git log -S w a</code>'],
  ['w <strong>Szkocji</strong>', 'pl', `w${NBSP}<strong>Szkocji</strong>`],
  ['It works. I checked it.', 'en', `It${NBSP}works. I${NBSP}checked it.`],
  ['w domu', 'en', 'w domu'],
];
