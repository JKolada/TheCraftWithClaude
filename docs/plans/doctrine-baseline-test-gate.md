# Bramka scalenia „zero nowych czerwonych względem baseline” (1.4.0)

Status: open
Priority: P1

**Dlaczego:** [03](../../03-testing-and-verification.md) zna tylko „zielone”. Na gałęzi integracyjnej, która nigdy
nie jest cała zielona, taka bramka albo blokuje wszystko (nocna zmiana: trzy odmowy z rzędu), albo jest ignorowana.
W tym samym sprincie 440 zielonych testów w symulowanym DOM i sześć werdyktów PASS przepuściło trzy regresje, które
złapała dopiero prawdziwa przeglądarka.

Źródło (blok 2, T1–T3): `WhiskyPolska/docs/reports/2026-12-08-the-craft-propozycje-worktree-crunch-harmonogramy.md`.

## Zakres

- **T1 — nowa reguła w 03:** bramką jest „zero nowych czerwonych względem baseline zmierzonego w tym samym środowisku
  w tym samym przebiegu”; każdy znany czerwony jest wymieniony z nazwy i ma otwartą pozycję; lista może się tylko
  skracać (ta sama zapadka co w [17](../../17-language-and-guards.md)).
- **T2 — skrócone do tego, co nowe:** zmiana zachowania po stronie klienta jest weryfikowana w prawdziwej
  przeglądarce; to, czego nie pokrywa żadna warstwa, raportuje się jako niezweryfikowane, nigdy jako zrobione.
  Reszta propozycji powtarza Przykazanie III i regułę 2.
- **T3 — jedno zdanie w regule 8:** pełny przebieg ma budżet czasu; wolna albo niestabilna suita to usterka z pozycją.
- Antywzorce: „wszystko zielone” jako jedyna bramka na gałęzi, która nigdy nie jest zielona; rosnąca lista baseline;
  zmiana klienta sprawdzona tylko w symulowanym DOM; zrzut ekranu, którego nikt nie otworzył.

## Uwagi z analizy

- Uzgodnij z antywzorcem „Weakening a test or guard to make it green” — baseline nie może stać się legalnym
  sposobem na osłabienie; stąd „tylko się skraca” i pozycja na każdy czerwony.
- Część czerwonych u gospodarza to dryf lokalnej bazy — to reguła 5 (dryf danych nazwany po imieniu), nie baseline.

Done when: 03 (EN + `pl/`) ma regułę baseline, skrócone T2, budżet suity w regule 8 i nowe antywzorce; [16](../../16-driving-claude.md)
i `skills/parallel-batch` odwołują się do niej; `build.py` + `test.py` zielone, wpis w `CHANGELOG.md` pod 1.4.0.
