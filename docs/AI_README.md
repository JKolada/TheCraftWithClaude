# AI_README — `docs/`

Dokumentacja „cięższa niż mapa katalogu" **o samym repo Rzemiosło** — nie treść doktryny (ta żyje
w numerowanych rozdziałach `NN-*.md` w rootcie i w `pl/`). Konwencja z rozdziałów [01](../01-documentation-and-ai-readme.md) i [05](../05-git-and-deployments.md).

## Zawartość

| Ścieżka | Po co |
|---------|-------|
| `packaging.md` | **Kontrakt z Web:** co trafia do paczki `docs/rules/`, a co nie; układ; zasady rozsyłania do gospodarzy. Dokument stanu bieżącego. |
| `plans/` | **Backlog repo** — jeden plik na otwartą pozycję: `<obszar>-<rezultat>.md`. `ls docs/plans/doctrine-*` = backlog doktryny. Tylko pozycje — raporty i audyty szłyby do `docs/reports/<RRRR-MM-DD>-<temat>.md` (dziś brak). |

## Backlog (reguła z rozdziału 05, pilnowana przez `test.py`)

- **Obszary:** `doctrine` (rozdziały), `reader` (`index.html`), `web` (pakowanie / witryna), `repo` (narzędzia: `build.py`, `test.py`, `add_chapter.py`, `guards/`, `skills/`). Nowy obszar = dopisz go do listy w `test.py`.
- **Każda pozycja:** tytuł = rezultat, `Status: open | in progress (<gałąź>[ @ <worktree>]) | blocked (<przez co>)`, `Priority: P0–P3`, dlaczego, `Done when:`. Pozycja = feature; epik jako `Type: epic`.
- **Zmiana w tym samym commicie co praca:** start ustawia `in progress (<gałąź>)` (z `@ <worktree>`, gdy praca toczy się w worktree), koniec **usuwa plik** — historia w `git log --all -- docs/plans/`.
- **Zastała pozycja to decyzja:** zrób, przytnij albo usuń. Bez numerów porządkowych i bez wspólnego `BACKLOG.md`.
