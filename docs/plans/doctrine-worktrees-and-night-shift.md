# Worktree jako środowisko i nocna zmiana, która pracuje (1.4.0)

Status: open
Priority: P1

**Dlaczego:** [16](../../16-driving-claude.md) mówi „jedna sesja = jeden worktree”, ale nie mówi, czego worktree
**nie** izoluje — a projekt referencyjny zapłacił za to uszkodzoną bazą (podlinkowany plik), zawieszeniem maszyny
(kilka pełnych suit naraz) i 14 worktree w 4 lokalizacjach. Sekcja „Night shift” wymaga „wszystkich testów zielonych”,
przez co nocna zmiana odmówiła pracy trzy noce z rzędu i nikt nie był za to odpowiedzialny.

Źródło (gotowe brzmienie EN + PL, bloki 1 i 5): `WhiskyPolska/docs/reports/2026-12-08-the-craft-propozycje-worktree-crunch-harmonogramy.md`.

## Zakres

- **Nowa sekcja w 16 „Worktrees — what the isolation does not cover”** (W1–W5): skrypt przygotowujący w repo; bazę
  kopiuj, nie linkuj; wspólne zostają porty, `stash`, konta testowe, CPU/RAM; wykonawcy puszczają testy celowane,
  pełna suita raz przy integracji z limitem obciążenia; jedno miejsce i schemat nazw, usunięcie częścią „zrobione”.
  Reguła 8 zostaje i wskazuje na sekcję.
- **Night shift:** N1 — solo nocny agent może scalać (zgoda w `CLAUDE.md` + niezależny recenzent + bramka baseline +
  środowisko próbne przed prod), w zespole szkice PR; N2 — „zero nowych czerwonych” zamiast „wszystko zielone”
  (→ `doctrine-baseline-test-gate`); N3 — zadanie samo sprawdza warunki wstępne (okno, baseline, zajęcia);
  N4 — ta sama odmowa dwa razy z rzędu to alarm z właścicielem; N5 — pierwszy przebieg to nadzorowana próba w dzień.
- **Antywzorzec do zmiany:** „A night agent that picks its own work, merges, …” — po N1 „merges” obowiązuje tylko bez
  zgody i bez trzech warunków.

## Uwagi z analizy

- Odrzucone: T4 („maszyna deweloperska jest częścią stacku” w 08) — limit obciążenia niesie już W4.
- `skills/parallel-batch` trzyma worktree poza checkoutem; W5 wymaga tylko **jednego** miejsca na projekt — nie
  narzucaj, którego.
- N1 sprawdzono w sprincie dziennym; nocna zmiana z scalaniem nie dowiozła jeszcze żadnego zadania — N5 to pokrywa.

Done when: 16 (EN + `pl/`) ma sekcję o worktree i zmienione reguły nocnej zmiany z antywzorcami, `AI_README` (oba)
indeksują nowe tematy, `build.py` + `test.py` zielone, wpis w `CHANGELOG.md` pod 1.4.0.
