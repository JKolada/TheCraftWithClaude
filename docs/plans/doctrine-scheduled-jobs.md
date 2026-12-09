# Zadania cykliczne: rejestr, jedna definicja, niezależny strażnik (1.4.0)

Status: open
Priority: P1

**Dlaczego:** reguła 9 w [14](../../14-operational-resilience.md) upycha harmonogramy w jednym akapicie. Projekt
referencyjny miał trzy harmonogramy (cron serwera, harmonogram systemu, aplikacja agenta), tę samą kopię nocną
z trzema godzinami startu w trzech skryptach i wyłączone zadanie opisane w `CLAUDE.md` jako działające.

Źródło (blok 6, S1–S6): `WhiskyPolska/docs/reports/2026-12-08-the-craft-propozycje-worktree-crunch-harmonogramy.md`.

## Zakres

Reguła 9 rozbita na sekcję „Scheduled jobs”, ściśnięta do pięciu reguł:

1. Jeden rejestr wszystkich zadań cyklicznych ze wszystkich harmonogramów: uruchamiacz i jego zależności
   („aplikacja otwarta, komputer nie śpi” — dawne S6), harmonogram, warunek wstępny, wyjście, strażnik, włączone/wyłączone.
2. Harmonogram zdefiniowany w jednym miejscu; instalatory go czytają; przy wdrożeniu porównaj żywy harmonogram z repo.
3. Brak raportu zauważa coś, co nie jest tym zadaniem.
4. W harmonogramie jednolinijkowy wskaźnik; przepis żyje w repo.
5. Okna według wspólnych zasobów (piszący do bazy, CPU, budżet użycia), odporne na rozrzut i spóźniony start.

Antywzorce: trzy instalatory i trzy godziny startu; prompt tylko w ustawieniach harmonogramu; „brak raportu to alarm”
bez słuchającego; zadanie wyłączone „na chwilę” i opisane jako działające.

## Uwagi z analizy

- Zostaje treść obecnej reguły 9 (ustawienia harmonogramu są produkcją poza repo; runner w chmurze albo na serwerze).
- Rejestru gospodarz jeszcze nie ma — reguła 1 jest tania, ale niesprawdzona; pisz ją bez narzucania formatu pliku.

Done when: 14 (EN + `pl/`) ma sekcję „Scheduled jobs” z antywzorcami, [16](../../16-driving-claude.md) wskazuje na nią
z reguły o przebiegu bez nadzoru i z „Night shift”, `AI_README` (oba) indeksują temat, `build.py` + `test.py`
zielone, wpis w `CHANGELOG.md` pod 1.4.0.
