---
name: typography
description: Audit and fix text wrapping on a website — balanced headings, no single word left on a paragraph's last line, Polish one-letter "orphans" and number+unit pairs glued with non-breaking spaces, long strings that don't widen the page, one-line UI labels. Use when building or reviewing any user-facing page, template or email, after adding a language, or when someone says a word "hangs" at the end of a line.
---

# Typography: line wrapping (The Craft, chapter 10)

The rule (The Craft, chapter 10 — `docs/rules/10-seo-and-translations.md`): **line wrapping is part of localization.** CSS `text-wrap` is only a safety net; languages
with typographic rules get **non-breaking spaces inserted automatically at render time**, and a test guards it.
This skill is the recipe. Reference implementation: [`typography.mjs`](typography.mjs) (pure ESM, no dependencies).

## 1. Rules by place and length

| Where / length | Rule | Why |
|---|---|---|
| One-line UI (button, label, nav item, chip, ≲ 40 chars) | `white-space: nowrap`; if it may not fit: `text-overflow: ellipsis` + full text in `title` | A button broken over two lines looks broken. |
| Headings, card titles (h1–h4, ≲ 3 lines) | `text-wrap: balance` | Even lines, no lone word on line two. |
| Prose (paragraphs, list items, answers) | `text-wrap: pretty`; measure 60–75 characters (`max-width: ~65ch`) | No short word alone on the last line; readable measure. |
| Previews in cards (lead, description) | `line-clamp: 2–3` | Card grid keeps an even height. |
| Strings without spaces (URL, email, hash, file name, inline `code`) | `overflow-wrap: anywhere` in narrow containers | Otherwise the page scrolls sideways on a phone. |
| Long-form prose (articles) | Justify **only** at ≥ ~600 px and **always** with `hyphens: auto` + a correct `<html lang>`; never on mobile, never in UI | Long words without hyphenation open whitespace "rivers". Ragged-right is a fine default. |
| Code blocks | No wrapping; horizontal scroll **inside** the block | A wrapped command is no longer copy-pasteable. |
| Glue (independent of the browser) | Non-breaking space, see §2 | `text-wrap` isn't supported everywhere and email clients ignore it. |
| Email | Glue only | Mail clients don't know `text-wrap`. |

## 2. Glue rules (non-breaking space U+00A0)

- **Polish:** after one-letter words **a i o u w z** (and capitals); between a **number and its unit** (100 zł, 18 lat,
  2002 r., 5 kg, 30 min); between an **abbreviation and its number** (art. 8, § 4, nr 12, pkt 3).
- **English:** a short word that starts a sentence (I, A, It, We, In…) — light touch, optional.
- Other languages: add their rules to the same module (e.g. French: before `: ; ! ?` and inside « »).

Two correctness rules — the trap that costs the most:

1. **Replace the whitespace, never append.** A naive `w ` → `w&nbsp; ` leaves a normal space after the hard one — a fresh
   break opportunity, so the orphan silently returns while the fix looks deployed. Consume the whole whitespace run
   (source HTML often has `w\n      Szkocji`).
2. **Insert the U+00A0 character, not the `&nbsp;` entity** — it survives every escaping layer of every template engine.

Never touch: tag interiors and attributes, `<script>`, `<style>`, `<pre>`, `<code>`, `<kbd>`, `<samp>`, `<textarea>`,
the `<head>` (title, meta). The function must be idempotent.

## 3. Where to run the glue

Pick the layer that sees **all** user-facing text, not just markdown:

| Stack | Where |
|---|---|
| Static site (Astro, Eleventy, Hugo…) | Post-build pass over `dist/**/*.html` (`glueDocument`) — covers markdown, UI strings and data. |
| Server-rendered (Express/EJS, Django, Rails…) | A render wrapper on prose routes (`glueDocument(html)` before sending) and/or a template helper for single strings. |
| SPA (React, Vue…) | At the i18n layer (glue every translated string) — the DOM is built on the client. |
| Email | On the final HTML body, always (no CSS fallback exists). |

Locale comes from `<html lang>` (or the request locale) — never apply Polish rules to English pages.

## 4. Test it (the rule without a guard is a wish — chapter 17, `docs/rules/17-language-and-guards.md`)

- **Unit** (copy the cases from `CASES` in `typography.mjs`): glue happens, the space is replaced (output never contains
  U+00A0 followed by a normal space), idempotent, tags/attributes/code untouched, `<head>` untouched, English pages get no
  Polish rules, "100 mleka" is not a unit.
- **On built output** (static sites, smoke tests): mask tags and protected blocks, then fail if a Polish page still has
  `[aiouwz]` + normal space before a word, or any page has U+00A0 + normal space.
- **Visual:** a phone-width check (375 px) that nothing scrolls horizontally.

## 5. Procedure

1. Audit: grep the CSS for `text-wrap`, `hyphens`, `overflow-wrap`, `white-space`, `line-clamp`; grep templates for
   `&nbsp;`. Note which rows of §1 are missing.
2. Add the CSS net (§1) in one commented block in the global stylesheet.
3. Copy `typography.mjs` into the project (`lib/`), wire it per §3.
4. Add the tests from §4; run the build and the smoke test; check a page in the browser at 375 px.
5. Write it into the project's `AI_README` (where the glue runs, where the rules live). The module is the spec — keep
   word lists in code, not in a parallel document.
