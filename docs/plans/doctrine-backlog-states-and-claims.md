# Backlog: zajęcie z worktree, jeden stan naraz, zamknięcie przy wdrożeniu (1.4.0)

Status: open
Priority: P1

**Dlaczego:** w projekcie referencyjnym 105 z 285 otwartych zadań było już na produkcji, 13 miało naraz „w toku”
i „na produkcji”, a sesje dzienne nie zostawiały śladu, gdzie toczy się praca. Skrypt naprawiający dane leżał na
gałęzi produkcyjnej trzy miesiące nieuruchomiony, bo „zrobione” znaczyło „scalone”. Limit „najwyżej 3 w toku”
z [05](../../05-git-and-deployments.md) łamie każda skoordynowana partia.

Źródła: bloki 3 i 7 (G2, G3, B1–B3, B9) w `WhiskyPolska/docs/reports/2026-12-08-the-craft-propozycje-worktree-crunch-harmonogramy.md`
oraz `WhiskyPolska/docs/reports/2026-12-04-script-merged-not-run-lessons.md`.

## Zakres

- **B1 (rozszerza regułę 6 backlogu):** start zadania to jeden krok — status „w toku” plus gałąź **i worktree**,
  przed pierwszą linią kodu; zakończenie albo porzucenie zdejmuje zajęcie w tym samym kroku.
  Format: `Status: in progress (<branch> @ <worktree>)` — **nazwa** worktree, nie ścieżka z maszyny.
- **Jeden stan naraz, zamknięcie przy wdrożeniu (G2 + B2 + B3 jako jedna reguła):** gotowe → w toku → na gałęzi
  integracyjnej → na produkcji; wejście w stan zdejmuje poprzedni; na gałęzi integracyjnej `refs`, nigdy słowo
  zamykające; zadanie zamyka krok procedury wdrożenia.
- **Operacje danych czekające na prod:** skrypt zmieniający dane produkcyjne nie jest skończony w chwili merge'a —
  pozycja „zastosuj na prodzie” z warunkiem ukończenia opisanym jako stan danych; procedura wdrożenia pyta o czekające.
- **B9 (zmienia regułę 3 priorytetów):** limit pracy w toku liczy partie; „najwyżej 3” zostaje dla pracy bez koordynatora.
- **G3:** follow-up z recenzji albo staje się pozycją backlogu, albo jest jawnie odrzucony w raporcie — zanim partia się zamknie.
- **Narzędzia:** `guards/plans_guard.py` (format zajęcia z worktree, limit WIP liczony partiami) + ten sam wzorzec
  w `test.py`; `skills/release/` — krok zamykania wdrożonych zadań i pytanie o czekające operacje danych.

## Do rozstrzygnięcia

- **Konflikt z kanonem:** dziś `fixes #N` w PR zamyka pozycję (Git habits, reguła 4), a commit kończący usuwa plik
  (backlog, reguła 6). „Zamyka się na produkcji” ma sens dopiero na szczeblu z `develop` i preprodem — zawęź regułę
  do tego szczebla i powiedz, co znaczy dla trackera plikowego.
- **Odrzucone:** G1 (zakres commitów w raporcie zamiast `--no-ff`) — raport spoza gita nie jest historią; zostaje
  zadeklarowanym wyjątkiem gospodarza.

Done when: 05 (EN + `pl/`) ma powyższe reguły z antywzorcami i rozstrzygniętym konfliktem, `plans_guard.py` i `test.py`
przyjmują nowy format zajęcia i limit partii (z testami strażnika), `skills/release/` zamyka wdrożone zadania,
`build.py` + `test.py` zielone, wpis w `CHANGELOG.md` pod 1.4.0.
