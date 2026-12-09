# CLAUDE.md — Rzemiosło (The Craft — Kolada Build)

> ## ⚠️ [KOPIA WENDOROWANA — TO NIE JEST KONSTYTUCJA TEGO PROJEKTU]
>
> Czytasz plik z paczki doktryny wpiętej w projekt-gospodarza jako `docs/rules/`. **Konstytucją
> gospodarza jest jego własny `CLAUDE.md` w rootcie — to jego czytaj i to on ma pierwszeństwo.**
> Ten plik opisuje **repo doktryny** (`ClaudeBuildCodex`), a nie projekt, w którym siedzi.
>
> Dlatego opisane niżej kroki **w kopii wendorowanej najczęściej nie mają zastosowania** —
> `test.py`, katalog `pl/` i `docs/plans/` zwykle w niej nie jadą (w tej kopii ich nie ma).
> Podróżuje wyłącznie **treść**: numerowane rozdziały + `intro.md` + `AI_README.md` + `guards/` + `skills/` + `settings/`.
>
> Chcesz zmienić regułę, pracując w projekcie-gospodarzu? **Nie edytuj tej kopii** — zmień regułę w kanonie
> (`ClaudeBuildCodex`, wraz z tłumaczeniem `pl/`) i odśwież kopię wendorowaną. Domyślny hook `protect-paths`
> blokuje edycje `docs/rules/` właśnie po to, żeby kopia się nie rozjechała; projekt, który świadomie edytuje
> swoją kopię, usuwa ten wzorzec (→ `settings/SETTINGS.md`).

> Konstytucja tego repozytorium. Instrukcje tutaj **mają pierwszeństwo** przed domyślnym
> zachowaniem agenta. Czytane co sesję — utrzymuj je aktualne (Przykazanie I).

## Czym jest ten projekt

**Rzemiosło — The Craft** (Kolada Build) to **doktryna budowania i prowadzenia aplikacji end-to-end
z Claude**: zwarty zestaw konkretnych **reguł, przykazań i antywzorców**. Nie podręcznik
frameworka — *doktryna współpracy* człowiek + agent przez całe życie projektu (od pierwszego
commita po prod z żywymi użytkownikami).

Sygnatura: **jakub.solutions** · Jakub Kolada — Insurance Systems Architect & IT Consultant.
Paleta (fiolet→cyan) i typografia (Playfair Display + Outfit) spójne z marką.

**Dwie role docelowe (projektuj treść pod obie):**
1. **Reuse jako `/docs/rules/`** — repo dołączane do każdego nowego projektu (np. git submodule),
   żeby agent miał te zasady w kontekście od Dnia 0.
2. **Materiał publiczny** — pomoc dla **każdej** osoby zaczynającej przygodę z Claude, nie tylko
   dla autora. Stąd treść ma być **generyczna**: reguły uniwersalne, a konkretne projekty służą
   tylko za ilustrację (jako „projekt referencyjny”) — nigdy za temat. Nie pisz doktryny „pod jeden projekt".

## To repo = zestaw reguł; prezentacja = The Craft Web

**To repozytorium jest TYLKO kanonicznym, zwartym rdzeniem reguł** (techniczna, zwięzła forma; EN baza + PL tłumaczenie) —
źródło prawdy, dołączane do projektów jako `docs/rules/`. **Nie jest produktem prezentacyjnym.**
`index.html` tutaj to **minimalny czytnik lokalny/dev**, nie publiczna witryna.

**Prezentacją zajmuje się osobny projekt `ClaudeBuildCodexWeb` (marka „Rzemiosło Web").** To on — nie to
repo — odpowiada za publiczną stronę, **edycje** (rejestr podania) i **wersje językowe + pakowanie**:

- **Edycje** (ten sam rdzeń, inny rejestr): **TECHNICZNA** (to repo) → **BIZ-TECH** (pomost) → **BIZNESOWA**
  (nietechniczna). To warstwa podania, którą **buduje Web**, nie treść trzymana tutaj.
- **Języki**: **EN (kanon, root) + PL (`pl/`)** — równoległy zestaw numerowanych rozdziałów o tych samych
  nazwach plików (PL = tłumaczenie, nie osobna doktryna). **Angielski jest bazą** (domyślny w czytniku).
  Pisz reguły **przekładalnie**; zmiana reguły w EN pociąga aktualizację PL (parytet → [10](10-seo-and-translations.md)).
  Czytnik ma pełny **przełącznik EN/PL**. Paczki `docs/rules/<lang>/` per język montuje Web z treści tego repo.

Tu, w rdzeniu: **nie dodawaj badge'y edycji ani marketingu** (to warstwa Web). Konwencja i18n i pakowania
→ [docs/packaging.md](docs/packaging.md).

## Stack i charakter repo

| Warstwa | Tech | Lokalizacja |
|---------|------|-------------|
| Treść (źródło prawdy) | Markdown, ręcznie pisany (EN root = baza + PL `pl/`) | `NN-*.md` (00–19), `intro.md`, `README.md` |
| Przeglądarka treści | Jeden statyczny plik, SPA | `index.html` |
| Render markdown | `marked` z CDN (jsdelivr), hash-routing | inline w `index.html` |
| Snapshot treści (artefakt) | `.md` osadzone w JS, by działało po `file://` | `content.js` (generowany) |
| Build snapshotu | Skrypt łączący `.md` → `content.js` | `build.py` |
| Czcionki | Google Fonts (Playfair Display, Outfit, JetBrains Mono) | `<link>` w `index.html` |

**Jedyny build to `build.py`** (concat `.md` → `content.js`) — żadnego bundlera, package.json ani
backendu. Narzędzia: `test.py` (smoke), `add_chapter.py` (wpinanie rozdziału), `guards/` (szablony testów
dla projektów, rozdz. 17), `skills/` (gotowe skille agenta, np. `typography/` z rozdz. 10), `settings/` (bazowe ustawienia Claude Code, rozdz. 16),
`update.py` (aktualizator — jedzie w paczce jako `docs/rules/update.py`), `release.py` (buduje wydanie z tagu → `dist/`, nie jedzie),
`test_update.py`/`test_release.py` (`python -m unittest test_update test_release -v`), `automation/` (szablon
GitHub Actions `craft-update.yml` dla gospodarzy, nie jedzie). Kontrakt wydań → [docs/packaging.md](docs/packaging.md). To repozytorium **dokumentacji**; trzymaj prosto (→ [12](12-flexibility-and-scalability.md)).

## Jak uruchomić / podejrzeć

`index.html` ładuje treść **dwutorowo**: najpierw świeży `.md` przez `fetch()` (gdy strona jest
serwowana — zawsze aktualne), a gdy fetch jest zablokowany (`file://`), z osadzonego snapshotu
`content.js`. Dzięki temu działa **i z dwukliku, i z serwera**:

```bash
# podgląd z serwerem (zawsze świeże .md):
python -m http.server 8080      # → http://localhost:8080/   (albo: npx serve .)

# dwuklik index.html (file://) działa, o ile content.js jest aktualny:
python build.py                 # regeneruje content.js z plików .md
python test.py                  # smoke: parytet PL/EN, martwe linki, świeżość content.js, spójność metadanych + nawigacja/i18n index.html
```

- Po `http(s)://` (localhost, GitHub Pages, hosting) — render z **żywych** `.md`.
- Po `file://` (dwuklik) — render ze snapshotu `content.js` (dlatego regeneruj go po edycji `.md`).
- Na GitHubie pliki `.md` renderują się natywnie (linki w kartach działają z palca).

## Polityki (nadpisują domyślne zachowanie)

- **Treść = pliki `.md`.** `index.html` ich nie zawiera — czyta je przez `fetch` (świeże) lub ze
  snapshotu `content.js` (file://). Jedno źródło prawdy. Edytujesz rozdział → edytujesz `.md`, nie HTML.
- **Parytet EN↔PL.** EN (root) jest kanonem/bazą; **`pl/` to tłumaczenie** o tych samych nazwach plików.
  Zmiana reguły w EN → zaktualizuj odpowiednik w `pl/` w tym samym kroku (inaczej PL kłamie). Nie
  lokalizuj nazw plików — tylko treść w środku.
- **Podział plików meta (mała duplikacja, wg odbiorcy →[01](01-documentation-and-ai-readme.md)):**
  `README.md` = opis dla GitHuba (publiczny, **EN**). **`AI_README.md` tłumaczony per język** (EN root +
  `pl/AI_README.md`) — mapa + grep-index, podróżuje w `docs/rules/<lang>/`. **`CLAUDE.md` (ten plik) =
  konstytucja repo, jeden język, NIE tłumaczona.** Fakt piszesz raz, w pliku jego odbiorcy.
- **Po edycji `.md` uruchom `python build.py`** — regeneruje `content.js` (snapshot dla `file://`).
  `content.js` jest **generowany** (commituj go, ale nie edytuj ręcznie — nadpisze go build).
- **Przed commitem uruchom `python test.py`** — smoke test (parytet PL↔EN, martwe linki, świeżość
  `content.js`, spójność `CHAPTERS`/tabel/`craft.json`, **statyczna nawigacja `index.html`**: linki
  `href="#..."`, klucze `data-i18n`↔`UI`, `data-bf-label`↔`BRIEF_FIELDS`). Zielone = struktura i ścieżki
  spójne; nie łapie **zachowania** runtime JS (od tego podgląd w przeglądarce, Przykazanie III).
- **Lista rozdziałów żyje w jednym miejscu** — tablica `CHAPTERS` w `<script>` w `index.html`.
  Nowy rozdział wpina **`python add_chapter.py NN slug …`** (dry-run → `--execute`): `CHAPTERS`/`CH_EN`,
  tabelę w `README.md`, oba `AI_README`, `chapters` w `craft.json`, potem `build.py` + `test.py`. **Wersji
  i CHANGELOG skrypt nie rusza** — numer wydania nadaje autor (wspólna oś wersji z Web).
- **Numeracja i slugi są stabilne** — `NN-nazwa.md`. Nie zmieniaj istniejących nazw plików bez
  potrzeby; są kotwicami (`#NN-nazwa`) i celami linków względnych między rozdziałami.
- **Linki między rozdziałami:** względne, w formie `[NN](NN-nazwa.md)` — `index.html` przepisuje
  je na hash-route w locie, a na GitHubie działają natywnie. Nie wpisuj `#`-linków w `.md`.
- **Ton i forma:** twarde reguły, nie wykład. Każdy rozdział = jeden temat w formacie: jednolinijkowy wstęp
  (które przykazanie) → **Reguły** (numerowane, jedna linia + „dlaczego") → **Antywzorce**. Bez zakończeń
  „W praktyce" (jedyna checklista to `07`). Wiedza, którą współczesny model ma i tak (definicje, podstawy
  SEO/SQL), zostaje poza rdzeniem; **wyjaśnienia, przykłady i historie idą na stronę (Rzemiosło Web).**
- **Dwa języki:** **EN (kanon, root, baza)** i PL (`pl/`). Nazwy, które drukuje narzędzie (komendy, flagi, statusy, tagi),
  zostają po angielsku w obu (→ [17](17-language-and-guards.md)). Pisz reguły **przekładalnie** (bez nieprzekładalnych gier słownych
  w samym sednie). Zmiana w EN → aktualizacja `pl/` (parytet, [10](10-seo-and-translations.md)).
- **Marka:** zachowaj paletę CSS (`--accent` fiolet, `--accent-2` cyan), Playfair w nagłówkach,
  minimalistyczny styl. Tryb jasny/ciemny: domyślnie wg systemu (`prefers-color-scheme`),
  z ręcznym przełącznikiem (`[data-theme]` na `<html>`, zapis w `localStorage`).
- **Commituj swobodnie i często** (wiele małych, spójnych commitów) — bez pytania o zgodę do każdego.
  Warunek: każdy commit **aktualizuje AI_README** zgodnie ze zmianą i najlepiej odnosi się do numeru
  taska. **Wyraźnej zgody wymagają tylko:** deploy na produkcję, swap bazy na produkcji oraz
  **push/publikacja** do zdalnego repo. To sedno Przykazania VI — nie dotyczy lokalnych commitów.
- **Wersja Rzemiosła mieszka tutaj** (treść = to, co wersjonujemy): `craft.json` (`version` +
  `released`) i `CHANGELOG.md`. Wydanie = podnieś `craft.json`, dopisz wpis w `CHANGELOG.md` z datą
  publikacji, commit + **annotated tag** `vX.Y.Z` (Przykazanie VIII). `version` musi zgadzać się z
  najwyższym wpisem changeloga. Po pushu tagu (za zgodą): `python release.py --publish` — GitHub Release
  z zipami (`full` + `en`), `SHA256SUMS` i `latest.json`, z których korzysta `update.py` u gospodarzy. Witryna `ClaudeBuildCodexWeb` (Rzemiosło Web) konsumuje to przy buildzie i stempluje.

## Stan bieżący (2026-12-09, v1.3.5)

- **20 rozdziałów** (`00`–`19`) + `intro.md` + `README.md`. Rdzeń: 00–08; pogłębienie: 09–19.
  Treść EN ~83 tys. znaków (po przejściu tnącym w 1.1.1 z Claude Opus 5.5, regułach backlogu 1.1.4–1.1.7, aktualizacjach 1.2.0, regułach 1.3.0
  i regułach pracy równoległej 1.3.5: worktree, bramka baseline'u, zadania cykliczne, stany backlogu).
- **Paczka niesie też narzędzia:** `guards/` (strażnicy z rozdz. 17 + `plans_guard.py` z rozdz. 05), `skills/` (gotowe
  skille agenta: `typography/` — rozdz. 10; od 1.3.0 `craft-day-0/` — rozdz. 07 jako procedura, `release/` — deploy
  z rozdz. 05/18/19 z preflightem, `parallel-batch/` — paczki pracy z rozdz. 05), od 1.3.0 `settings/` (bazowe
  ustawienia Claude Code z rozdz. 16: deny/ask + hooki `protect-paths`/`block-secrets` w Node ≥ 18) i od 1.2.0
  `update.py` (aktualizator: `check`/`apply`, weryfikacja `manifest.json`). Skille cytują rozdziały ścieżką gospodarza
  (`docs/rules/NN-*.md`), nie linkiem względnym — kopiuje się je do `.claude/skills/`. Wydanie = tag +
  `python release.py --publish` (GitHub Release: zip `full` i `en`, `SHA256SUMS`, `latest.json`).
- **Dwa języki:** **EN kanonicznie w rootcie (baza)**, PL w `pl/` (te same nazwy plików). `content.js`
  trzyma oba: `{lang:{slug:md}}`.
- `index.html` — SPA-czytnik: strona główna (dekalog + karty) i widok rozdziału (render `.md`,
  select rozdziałów, prev/next, responsywny, przełącznik jasny/ciemny **i przełącznik treści PL/EN**).
  Treść: fetch świeżych `.md` (EN z rootu / PL z `pl/`), a po `file://` — snapshot `content.js`.
- `build.py` → `content.js` (snapshot dla `file://`). `CLAUDE.md` + `AI_README.md` — dokumentacja repo.
- **Backlog repo:** `docs/plans/<obszar>-<rezultat>.md` (obszary: `doctrine`, `reader`, `web`, `repo`), pilnowany
  przez `test.py` — ta sama reguła, którą doktryna daje projektom (rozdz. 05). Pozycję zmieniasz w commicie z pracą.
- Wersja żywa — rozszerzana po projektach, które czegoś nauczyły.

## Dla agenta zaczynającego sesję tutaj

0. **Szukasz konkretnego tematu (tu albo w docelowym projekcie z `docs/rules/`)?** `grep -i <keyword>`
   po **„Indeks tematów → plik"** w [AI_README.md](AI_README.md) → właściwy rozdział; czytaj tylko jego.
   Oszczędność kontekstu (reguła → [01](01-documentation-and-ai-readme.md)).
1. Przeczytaj [00 — Dekalog](00-commandments.md) — cała doktryna na jednym ekranie.
2. Zmiana treści → odpowiedni plik `.md`. Zmiana wyglądu/nawigacji → `index.html`.
3. Nowy rozdział → `python add_chapter.py` (wpina wszystko naraz); wersję i CHANGELOG ustawiasz sam.
4. **Po edycji `.md` → `python build.py`** (regeneruje `content.js`).
5. Sprawdź render przez lokalny serwer, zanim uznasz, że „działa" (Przykazanie III).
