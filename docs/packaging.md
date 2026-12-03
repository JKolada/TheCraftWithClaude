# Pakowanie `docs/rules/` — kontrakt z The Craft Web

> Dokument stanu bieżącego (nie plan). Podział ról: **to repo** trzyma kanoniczną treść w każdym języku
> (EN w rootcie = baza, PL w `pl/`), **Rzemiosło Web** renderuje witrynę, edycje i **składa paczki**.
> Tłumaczeń nie robi się po stronie Web w oderwaniu od źródła — parytet pilnuje `test.py`.

Paczka = przeglądalny pakiet doktryny: agent go grepuje (`AI_README`), człowiek przegląda czytnikiem
(dwuklik `index.html`). Wypada tylko meta utrzymania tego repo.

## Pakuj

- **Treść:** `AI_README.md`, wszystkie numerowane rozdziały `NN-*.md`, `intro.md`, **`guards/`** (szablony
  testów z rozdziału 17 — celowo bez nazw `test_*.py`, żeby pytest gospodarza ich nie zbierał), **`skills/`**
  (gotowe skille agenta — **wszystkie podfoldery**: `typography/`, `craft-day-0/`, `release/`, `parallel-batch/`;
  kopiowane do `.claude/skills/<nazwa>/` projektu), **`settings/`** (bazowe ustawienia Claude Code z rozdziału 16:
  `settings.json`, `hooks/*.mjs`, `SETTINGS.md` — scalane z `.claude/settings.json`, hooki do `.claude/hooks/`).
- **Języki:** `pl/` (i kolejne `<lang>/`) dla pełnego przełącznika w czytniku; paczka jednojęzyczna je pomija.
- **Stempel:** `craft.json` (`version`, `released`, `languages`, `edition`).
- **Czytnik:** `index.html` + `content.js` (działa po `file://`), `build.py` (odświeżenie snapshotu),
  `public/logo.png`.
- **Aktualizacja:** `update.py` (aktualizator — u gospodarza `docs/rules/update.py`), `manifest.json` (sha256 każdego
  pliku paczki; generuje go `release.py`, w repo go nie ma).

## Nie pakuj

`CLAUDE.md` (konstytucja tego repo — gospodarz ma własny), `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/`,
`test.py`, `test_*.py`, `add_chapter.py`, `release.py`, `automation/`, `dist/`, `en/`, `.claude/`, `.git*`, `__pycache__/`.

## Układ

```
docs/rules/
  AI_README.md  intro.md  craft.json  guards/  skills/  settings/
  00-commandments.md … NN-*.md                        # treść EN
  pl/  AI_README.md  intro.md  00-….md                 # treść PL
  index.html  content.js  build.py  public/logo.png   # czytnik
  update.py  manifest.json                            # aktualizacja
```

## Zasady

- **Cross-linki `[NN](NN-nazwa.md)` działają bez zmian** — jeden katalog, slugi wspólne dla języków.
- **Paczka EN+PL** = działający przełącznik języka; **jednojęzyczna** = mniejsza, czytnik bez drugiego języka.
- **Edycje** (techniczna / BIZ-TECH / biznesowa): ten sam zestaw plików, inny rejestr → pole `edition`; dziś
  wydawana jest tylko techniczna.
- **Wpięcie u gospodarza** (→ [07](../07-new-project-day-0.md)): submoduł albo kopia + zwykły wskaźnik
  (bez etykiet `SYSTEM`) na górze `CLAUDE.md` i `AGENTS.md` projektu. Rozesłanie nowej wersji = **pełna
  podmiana** `docs/rules/` (w środku nie ma treści własnej gospodarza) — dlatego domyślny hook `protect-paths`
  blokuje jej edycję u gospodarza; regułę zmienia się w kanonie (to repo), potem odświeża kopię.

## Wydania i aktualizacje

Od 1.2.0. Jedno wydanie GitHub na tag `vX.Y.Z` (repo `JKolada/TheCraftWithClaude`).

- **Assety:** `the-craft-X.Y.Z.zip` (wariant `full`, EN+PL), `the-craft-X.Y.Z-en.zip` (wariant `en`, bez `pl/`),
  `SHA256SUMS`, `latest.json` (`version`, `released`, `variants.{full,en}.{url,sha256}`, `changelog_url`,
  `notes` = sekcja wersji z `CHANGELOG.md`). `url` może być względny — liczony od położenia `latest.json`.
  Domyślne źródło aktualizatora: `https://github.com/JKolada/TheCraftWithClaude/releases/latest/download/latest.json`.
- **Zip:** pliki w rootcie zipa (bez folderu nadrzędnego — rozpakowujesz wprost do `docs/rules/`), zawartość wg
  „Pakuj"; deterministyczny (posortowane wpisy, stały znacznik czasu), budowany z tagu (`git archive`), nie z drzewa
  roboczego. `craft.json` w zipie dostaje `variant` (`full`/`en`; w `en` także `languages: ["en"]`).
- **`manifest.json`:** `{name, version, variant, files: {ścieżka: sha256}}`; pliki tekstowe hashowane po zamianie
  `CRLF` → `LF` (odporność na `autocrlf`), binarne surowo. Ta sama funkcja w `update.py` i `release.py`.
- **`update.py`** (stdlib, Python 3.9+): `check` → kod `0` aktualne · `10` jest nowa wersja · `1` błąd
  (`--json` dla maszyn). `apply` → **domyślnie dry-run**; `--execute` stosuje: weryfikuje sha256 zipa i manifest,
  potem pełna podmiana katalogu. Odmawia: lokalne zmiany względem manifestu albo brak manifestu (`2`; `--force` /
  `--adopt`), MAJOR bez `--allow-major` (`3`), submoduł (`4` — aktualizacja przez gita: `fetch --tags`, `checkout vX.Y.Z`
  i commit wskaźnika). `--branch NAME` / `--commit` robią gałąź i commit u gospodarza; **nigdy nie pushuje**.
  Źródło: `--source URL|ścieżka` albo `CRAFT_UPDATE_SOURCE`. Instalacja sprzed 1.2.0 nie ma `update.py`: pobierz go
  raz z `main` (raw), potem `apply --adopt` (README → „Keep it up to date”).
- **Tryby u gospodarza** (zapisane w jego `CLAUDE.md`, → [07](../07-new-project-day-0.md)): `off` / `notify` / `auto-PR`
  (szablon GitHub Actions `automation/craft-update.yml` — kopiowany do `.github/workflows/`, nie jedzie w paczce).
- **Procedura wydania:** podnieś `craft.json` + wpis w `CHANGELOG.md` → commit → annotated tag `vX.Y.Z` → push
  (za zgodą) → `python release.py` (buduje `dist/X.Y.Z/` lokalnie, sprawdź) → `python release.py --publish`
  (`gh release create` z zipami, `SHA256SUMS` i `latest.json`). Testy mechanizmu: `python -m unittest test_update test_release -v`.
