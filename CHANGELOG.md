# Changelog — Rzemiosło (The Craft)

Wszystkie istotne zmiany doktryny **Rzemiosło — The Craft (Kolada Build)**. Wersjonowanie **semantyczne**
(MAJOR.MINOR.PATCH). **Data wpisu = dzień publikacji** — wtedy wersja została zdeployowana na
[thecraft.jakub.solutions](https://thecraft.jakub.solutions) i gotowa do pobrania.

Zasada: jedno źródło prawdy. `version` w [craft.json](craft.json) zawsze odpowiada najwyższemu
wpisowi poniżej. Każde wydanie tagujemy w gicie (`vMAJOR.MINOR.PATCH`) — Przykazanie VIII.

> **Wspólna oś wersji z witryną Rzemiosło Web.** Rdzeń reguł i witryna dzielą numerację, więc numer
> **pominięty tutaj oznacza wydanie po stronie witryny** — `1.0.1` i `1.0.2` należały do Web, dlatego
> rdzeń idzie `1.0.0 → 1.0.3`. `1.1.0` istniało tylko w kopiach u gospodarzy (powstało tam, zanim trafiło
> do kanonu), więc kanon wydaje tę treść jako `1.1.1`. Luki są zamierzone, nie brakiem.

> **MAJOR** — przebudowa/usunięcie reguł lub rozdziału (zmiana niekompatybilna z dotychczasowym
> rozumieniem). **MINOR** — nowy rozdział lub istotna nowa reguła. **PATCH** — doprecyzowanie,
> przykład, literówka, drobna korekta.

## 1.3.5 — 2026-12-09

Praca równoległa, która się nie wywraca: worktree jako środowisko, bramka „zero nowych czerwonych", zadania cykliczne
i stany backlogu — reguły z dwóch tygodni sprintów wieloagentowych i nocnych zmian w projekcie referencyjnym.

### Dodane
- **[03] reguła 10: bramką merge'a jest „zero nowych czerwonych względem baseline'u"** zmierzonego w tym samym
  środowisku w tym samym przebiegu; każdy znany czerwony ma nazwę i pozycję w backlogu, lista może się tylko skracać.
  **Reguła 11:** zmianę po stronie klienta weryfikuje prawdziwa przeglądarka; to, czego nie pokrywa żadna warstwa,
  raportuje się jako niezweryfikowane. + 3 antywzorce.
- **[16] sekcja „Worktrees — what the isolation does not cover"** (5 reguł): skrypt przygotowujący w repo; bazę
  kopiuj, nie linkuj; porty, `stash`, konta testowe, CPU i RAM zostają wspólne; wykonawcy puszczają testy celowane,
  pełny suite raz przy integracji z limitem obciążenia; jedno miejsce, jeden schemat nazw, sprzątanie częścią „zrobione".
- **[16] Night shift, reguły 9–11:** przebieg sam sprawdza warunki wstępne (okno, baseline, rezerwacje); ta sama
  odmowa dwa razy z rzędu to alarm z właścicielem; pierwszy przebieg nowego zadania to nadzorowana próba w dzień.
- **[14] sekcja „Scheduled jobs"** (5 reguł): jeden rejestr zadań ze wszystkich schedulerów, harmonogram zdefiniowany
  w jednym miejscu, brak raportu zauważa coś spoza zadania, przepis w repo, okna według wspólnych zasobów. + 3 antywzorce.
- **[05] backlog, reguły 11–12:** z gałęzią integracyjną pozycja ma jeden stan naraz i zamyka się na produkcji
  (`refs` na gałęzi integracyjnej, zamyka procedura deployu); follow-up z przeglądu staje się pozycją albo jest
  z nazwy odrzucony. **Wdrożenia, reguła 8:** skrypt zmieniający dane produkcyjne nie jest skończony w chwili merge'a —
  pozycja „zastosuj na prodzie" z warunkiem opisanym jako stan danych. + 4 antywzorce.

### Zmienione
- **[16] Night shift, reguła 1:** solo zgoda w `CLAUDE.md` może objąć merge do gałęzi integracyjnej — tylko z niezależnym
  recenzentem, bramką baseline'u i środowiskiem próbnym przed prod; w zespole żaden agent nie merguje. Reguła 5:
  „wszystkie testy zielone" → „zero nowych czerwonych względem baseline'u nocy". Antywzorzec o mergującym agencie
  nocnym zawężony do merge'a bez zgody i zabezpieczeń. To samo mówią teraz [06] (wyjątek od środkowej kolumny mapy
  uprawnień) i szablon linii o agencie nocnym w [07].
- **[05]** rezerwacja pozycji podaje gałąź i — gdy praca toczy się w worktree — jego nazwę:
  `in progress (<branch> @ <worktree>)`; porzucona pozycja wraca do `open`. Limit „najwyżej 3 w toku" liczy
  skoordynowaną paczkę jako jedną. `fixes #N` tylko w PR do gałęzi deployu.
- **[03] reguła 8:** pełny przebieg ma budżet czasu; wolny albo niestabilny suite to usterka z pozycją w backlogu.
- **`guards/plans_guard.py`:** limit pracy w toku liczony paczkami (`WIP_LIMIT`, `BATCH_PREFIXES`); nowy test —
  rezerwacja podaje nazwę worktree, nie ścieżkę. Dotychczasowy format `in progress (<branch>)` nadal przechodzi.
- **`skills/parallel-batch/`:** role według modelu, zakres autoryzacji, najpierw baseline, wspólny brief dla pracy
  w jednym pliku, werdykty PASS / HOLD / FAIL, pełne testy raz na zintegrowanym drzewie, szablon raportu z listą
  „needs human eyes" i follow-upami.
- **`skills/release/`:** preflight wypisuje operacje danych czekające na prod; po wdrożeniu krok zamykania wdrożonych pozycji.

## 1.3.0 — 2026-12-03

Reguły bez wyjątków egzekwuje konfiguracja, nie zdanie w `CLAUDE.md` — z gotowymi ustawieniami i trzema skillami-procedurami.

### Dodane
- **[16] reguła 3: regułę bez wyjątków egzekwuje konfiguracja agenta** (deny/ask uprawnień, hooki, sandbox), nie
  sformułowanie w `CLAUDE.md` — to tylko wskazówka, którą model waży. Start: `settings/`.
- **[16] reguła 6: przebieg bez nadzoru** (headless, z harmonogramu) startuje tylko z definicją „gotowe", sprawdzeniem,
  które sam uruchomi, zakresem, twardymi limitami (tury, budżet) i znanym miejscem na wynik.
- **[16] reguła 9: higiena kontekstu** — czyść kontekst między niepowiązanymi zadaniami; po dwóch nieudanych poprawkach
  przestań łatać i napisz prompt od nowa. + 2 antywzorce („NIGDY" wielkimi literami jako jedyna bariera; headless bez limitów).
- **[01] reguła 2: linia trafia do `CLAUDE.md` tylko, gdy agent nie wyczyta jej z repo**; reguła 3: instrukcje dla
  obszaru mieszkają przy nim (`.claude/rules/` z zakresem ścieżek albo zagnieżdżony `CLAUDE.md`). + antywzorzec.
- **[05] reguły 4–7 (krótkie gałęzie): praca solo idzie paczkami** — każda paczka (sekwencyjna czy równoległa) na gałęzi
  paczki odciętej od gałęzi integracyjnej, przegląd sesją ze świeżym kontekstem, merge `--no-ff`; pojedynczy trywialny
  fix wprost. Pliki wspólne tylko przy integracji; w zespole nikt nie merguje własnej pracy; lokalny merge wolny, push
  i deploy czekają na „tak". + 3 antywzorce.
- **[07] Wpięcie, krok 4: scal bazowe ustawienia Claude Code** (`settings/settings.json` → `.claude/settings.json`,
  bez osłabiania `deny`).
- **`settings/`** — bazowe ustawienia Claude Code: `settings.json` (deny: force-push, `rm -rf /`, `.env*`/klucze; ask:
  push, `--execute`, deploy, ssh/rsync, publikacja), hooki `PreToolUse` w Node (≥ 18, bez zależności):
  `protect-paths.mjs` (`docs/rules/`, `.env*`, klucze) i `block-secrets.mjs` (żywe klucze/tokeny w zapisywanym tekście);
  `SETTINGS.md` — instalacja przez scalenie, sprawdzenie, kontrakt.
- **Skille:** `craft-day-0/` (rozdz. 07 jako procedura `/craft-day-0` — najpierw plan, idempotentnie, bez pusha),
  `release/` (rozdz. 05/18/19 — preflight tylko do odczytu `preflight.mjs`, STOP do „deploy", tag, changelog),
  `parallel-batch/` (rozdz. 05 — gałąź paczki, worktree na jednostkę, recenzent merguje; `reviewer-checklist.md`).

### Zmienione
- **[05]** drabina branchowania i linia o przeglądzie spięte z paczkami; [05], [16], [18], [19] wskazują skille
  `release/` i `parallel-batch/`. Numeracja reguł w [01] i [16] przesunięta (treść dotychczasowych reguł bez zmian).
- **Kopia wendorowana:** reguły zmienia się w kanonie (`ClaudeBuildCodex` + `pl/`) i odświeża kopię; domyślny hook
  blokuje edycję `docs/rules/`, żeby kopia się nie rozjechała (wyłączenie → `settings/SETTINGS.md`).
- Skille cytują rozdziały zwykłym tekstem ze ścieżką gospodarza (`docs/rules/NN-*.md`) — działają po skopiowaniu do
  `.claude/skills/`. Paczka zawiera `settings/` i wszystkie `skills/*` (→ `docs/packaging.md`); mapy `AI_README` (EN+PL).
- **Po scaleniu z 1.1.6–1.2.1:** [07] wpięcie ma teraz pięć kroków (4 — bazowe ustawienia, 5 — tryb aktualizacji);
  `/craft-day-0` pyta o tryb aktualizacji i wpisuje go do `CLAUDE.md`; `release.py` pakuje `settings/` do zipów wydania;
  domyślny hook `protect-paths` i reguła [05] „reguły wendorowane się aktualizuje, nie edytuje” mówią to samo —
  `update.py` podmienia `docs/rules/` poza edytorem agenta, więc hook mu nie przeszkadza.

## 1.2.1 — 2026-12-02

Poprawki aktualizatora znalezione w teście na żywym wydaniu 1.2.0. Treść reguł bez zmian.

### Naprawione
- **`update.py`:** klon z `autocrlf=true` zamieniał `skills/typography/typography.mjs` na CRLF i aktualizator
  brał go za lokalną edycję (kod `2`) — szersza lista rozszerzeń tekstowych (`.mjs`, `.ts`, `.svg`, `.sh`…), wspólna
  z `release.py`; zgodna z manifestem 1.2.0.
- **`release.py --publish`** na Windows z plikiem tymczasowym na innym dysku.

## 1.2.0 — 2026-12-02

Automatyczne aktualizacje The Craft w projektach — także u osób, które pobrały paczkę z sieci.

### Dodane
- **`update.py` w paczce** (`docs/rules/update.py`, sama biblioteka standardowa Pythona 3.9+): `check` (kod `0` aktualne /
  `10` jest nowsza wersja, `--json`) i `apply` (domyślnie na sucho, `--execute` wdraża). Weryfikuje sha256 paczki i jej
  `manifest.json`, chroni przed zip-slip, odmawia przy lokalnych zmianach w `docs/rules/` (kod `2`, `--force`), przy
  instalacji sprzed 1.2.0 wymaga `--adopt`, MAJOR tylko z `--allow-major` (kod `3`), submoduł aktualizuje się gitem (kod `4`);
  `--branch`/`--commit` tworzy gałąź i jeden commit tylko w `docs/rules/` — nigdy nie wypycha.
- **Wydania na GitHub Releases:** `the-craft-X.Y.Z.zip` (EN+PL), `the-craft-X.Y.Z-en.zip`, `SHA256SUMS`, `latest.json`
  (wersja, adresy, sumy, notatki z CHANGELOG). Zip deterministyczny, z `manifest.json` (sha256 plików, tekst
  normalizowany CRLF→LF). Buduje je `release.py` z taga (`--publish` → `gh release`).
- **`automation/craft-update.yml`:** szablon GitHub Actions — co tydzień `check`, nowa wersja → gałąź
  `craft/update-<wersja>` + PR z notatkami; MAJOR → issue dla człowieka, nigdy auto.
- **Testy:** `test_update.py` (25 przypadków) i `test_release.py` (budowa z taga, zakazane pliki, warianty, manifest,
  powtarzalność).

### Zmienione
- **[07]** instalacja: submoduł albo zip z Releases; **tryb aktualizacji** w `CLAUDE.md` (`off` / `notify` / `auto-PR`)
  + opcjonalna linia w szkielecie.
- **[05]** reguły wendorowane się aktualizuje, nie edytuje: aktualizacja jako osobna gałąź/PR z changelogiem, MAJOR tylko
  z człowiekiem, reguły projektu w jego własnym `CLAUDE.md`. + antywzorzec.
- **[16]** nocna zmiana może sprawdzić aktualizację i otworzyć ją jako draft PR; nigdy MAJOR.
- **`docs/packaging.md`:** sekcja „Wydania i aktualizacje”; `update.py` i `manifest.json` w paczce.
- **README:** instalacja z zipa i utrzymanie aktualności.

## 1.1.7 — 2026-12-02

Nocna zmiana dla agenta bez nadzoru oraz przegląd spójności całości w obu językach.

### Dodane
- **[16] Nocna zmiana:** agent pracuje na backlogu w nocy jako **zadeklarowany wyjątek** — pisemna zgoda w
  `CLAUDE.md` projektu, tylko pozycje `Agent: ready` wg priorytetu, okno i budżet jako konfiguracja (z realnie
  pozostałego budżetu), jeden agent = jedna pozycja = jeden worktree, niezależny agent-recenzent, wynik jako
  **draft PR** (nigdy merge, `main` ani deploy), stop zamiast improwizacji, **poranny raport** jako produkt. + 2 antywzorce.
- **[05] `Agent: ready`:** kryteria kwalifikacji (S/M, Zakładając/gdy/wtedy, bez blokady i decyzji człowieka, nic
  z kolumn „zapytaj"/„nigdy"); ustawia wyłącznie właściciel.
- **[06]** jedyny trwały wyjątek od środkowej kolumny mapy uprawnień: push `night/*` + draft PR, tylko z pisemną zgodą.
- **[14]** przebieg agenta bez nadzoru to zadanie cykliczne: runner w chmurze/na serwerze, brak raportu = alarm.
- **[07]** szkielet `CLAUDE.md`: opcjonalna linia zgody dla agenta nocnego; strażnik planów w kroku testów.
- **`guards/plans_guard.py`:** `Agent: ready` nie może stać przy pozycji `blocked`.

### Zmienione (przegląd spójności EN ↔ PL)
- **Logika:** [05] `refs <id>` zamiast samego `#N` (spójnie z backlogiem w plikach) i pełny opis strażnika planów;
  [17] „dwaj strażnicy z tego rozdziału" — trzeci (`plans_guard`) należy do 05; [03] kryteria historyjki to pierwsze
  testy; [intro] koordynacja = backlog, nie „issues"; brakujący wiersz `docs/` w `pl/AI_README`; liczby odświeżone.
- **Język (PL):** jednolicie „użytkownik" zamiast „user" (53 miejsca; „User Story" i nazwy techniczne bez zmian,
  `User-Agent` zostaje); „Zakładając / gdy / wtedy" zamiast „Dano…" (zgodne z polskimi słowami kluczowymi Gherkina);
  wzorzec nazwy testu po angielsku także w PL; poprawione kalki („boxie", „stageują", „Tykanie", „Skacz", „mało").

## 1.1.6 — 2026-12-02

Priorytet, zależności i hierarchia pracy — wnioski z analizy backlogu WhiskyPolska (42 issues: priorytety
w trzech miejscach, które się rozjechały; zależności tylko w prozie; epiki udawane prefiksami tytułów;
zero historyjek, kryteria w 17 z 42).

### Dodane
- **[05] Pozycją backlogu jest Feature** (wdrażalna zdolność: dni, gałąź, PR); nad nim **Epic** (mierzalny
  rezultat na tygodnie, `Type: epic` / issue-rodzic / milestone), pod nim **User Stories** jako plastry w środku
  featura. Mniej, pełniejszych pozycji zamiast pyłu mikro-zadań.
- **[05] Stała forma historyjki:** `Jako <konkretna rola>, chcę <zdolność>, żeby <wartość>` + kryteria
  `Dano / gdy / wtedy` — jedno kryterium = jeden test; `Done when:` featura = kryteria zielone.
- **[05] Priorytet = jedno pole w jednym miejscu** (`Priority: P0–P3` wg kosztu zwłoki, w Issues etykieta),
  bez osobnych dokumentów priorytetów; **limit 3 pozycji `in progress`**.
- **[05] Zależności = tylko twarde blokady**, zapisane natywnie (`Status: blocked (<id>)` / „blocked by");
  graf wyliczany z danych. + 4 antywzorce.
- **`guards/plans_guard.py`:** wymaga `Priority:`, sprawdza `Type:` (epic | feature | story) i limit WIP.
  Repo stosuje to u siebie (`test.py`, priorytety w `docs/plans/`).

## 1.1.5 — 2026-12-02

Reguła backlogu poprawiona po przeglądzie `docs/plans` w sześciu projektach-gospodarzach: 1.1.4 opisywała tylko
jeden z czterech rodzajów dokumentów, które tam realnie leżą, i była za ciasna w nazewnictwie.

### Zmienione
- **[05] Jeden nośnik na repo, dobrany do skali:** domyślnie pliki w `docs/plans/`; **GitHub Issues**, gdy pozycji
  są dziesiątki albo liczą się zależności (tak wybrały dwa najdojrzalsze projekty). Drugi nośnik trzyma tylko to,
  czego pierwszy nie umie (indeks, projekt).
- **[05] Obszar = zadeklarowany słownik dziedzin produktu**, także spoza kodu (`privacy`, `seo`, `legal`) — w Issues
  to samo jako etykiety `area:*`. Układ do wyboru, jeden na repo: prefiks `<obszar>-<rezultat>.md` albo
  **podkatalog** `<obszar>/<rezultat>.md` (lepiej się skaluje).
- **[05] Identyfikatory stabilne i bezkolizyjne** zamiast zakazu numerów: slug (opcjonalnie z datą) albo numer
  issue (nadaje serwer); zakazane są **lokalne liczniki**. **Identyfikatora cytowanego z kodu lub commitów nie
  przemianowuje się** — przenosi się plik.
- **[05, 01, 07] `docs/plans/` trzyma wyłącznie pozycje backlogu:** raporty i audyty → `docs/reports/<RRRR-MM-DD>-<temat>.md`
  (datowane, nieedytowane), projekty i architektura → `docs/` / ADR, artefakty (plany dry-run, JSON) → obok skryptów.
  Indeks mapujący pozycje jest OK; wspólna lista pozycji nie.
- **`guards/plans_guard.py`:** oba układy (`LAYOUT`), dawne identyfikatory jawnie jako zastane (`LEGACY`), rezultat
  musi zawierać słowo (nie goły licznik), żadnych artefaktów w `docs/plans/`. + 3 antywzorce.

## 1.1.4 — 2026-12-02

Backlog w repo — z adresem w nazwie pliku i strażnikiem.

### Dodane
- **[05] Backlog żyje w repo, jeden plik na otwartą pozycję:** `docs/plans/<obszar>-<rezultat>.md`. Obszar = produkt
  albo część systemu nazwana tak jak w repo, z zadeklarowanej listy; `ls docs/plans/<obszar>-*` to backlog obszaru.
  **Bez numerów porządkowych** (równoległe sesje zderzają się na tym samym numerze) i **bez wspólnego `BACKLOG.md`**
  (każda gałąź ma na nim konflikt). Kilka produktów w repo → każdy ma własne `docs/plans/` obok swojego kodu.
- **[05] Pozycja na jeden ekran:** `Status: open | in progress (<gałąź>) | blocked (<przez co>)` + `Done when:`.
  **Zmienia się w tym samym commicie co kod:** start = rezerwacja (`in progress`), koniec = usunięcie pliku.
  Gałąź i commity niosą `<obszar>-<rezultat>`. Zastała pozycja to decyzja, nie zombie.
- **`guards/plans_guard.py`** — strażnik kształtu backlogu (nazwa, obszar z listy, `Status:`, `Done when:`, brak `BACKLOG.md`).

### Zmienione
- **[05] GitHub Issues są opcjonalne** — na zgłoszenia z zewnątrz i dyskusję; jedno źródło prawdy na pozycję (issue
  **albo** plik). Antywzorzec „praca bez issue" → „praca bez pozycji w backlogu". Przywrócona reguła „backlog to
  lista, nie pamięć", zgubiona przy cięciu w 1.1.1.
- **[01, 07]** spięte z 05: `docs/plans/` to backlog; Dzień 0 zakłada go od razu ze strażnikiem.
- **Repo stosuje regułę u siebie:** `0002`/`0003` → `doctrine-payments`, `doctrine-authorization`,
  `doctrine-secrets-and-leak-runbook`, `doctrine-ci-cd`, `doctrine-accessibility` (FinOps usunięty — był „na razie
  skip", czyli nie otwarty); `test.py` pilnuje kształtu.

## 1.1.3 — 2026-12-02

Łamanie tekstu jako część lokalizacji — z gotowym skillem.

### Dodane
- **[10] reguła 10: łamanie tekstu jest częścią lokalizacji.** CSS `text-wrap` (balance w nagłówkach, pretty w prozie)
  to siatka; reguły typograficzne języka (polskie *a i o u w z*, liczba + jednostka, skrót + numer) dostają twarde
  spacje wstawiane automatycznie przy renderze. Spację się **zastępuje, nie dopisuje** (inaczej sierota wraca), znakiem
  U+00A0, nigdy w kodzie, tagach ani `<head>`; test pada na „twarda + zwykła spacja". + antywzorzec.
- **`skills/typography/`** — pierwszy gotowy skill w paczce: tabela reguł wg miejsca i długości tekstu (UI, nagłówki,
  proza, podglądy, długie ciągi, justowanie, kod, maile), reguły wiązań, gdzie je uruchomić w różnych stackach, testy
  i procedura; `typography.mjs` = wzorcowa implementacja (czysty ESM) z przypadkami testowymi. Wzorzec z projektu
  referencyjnego (`lib/typography.js`).

### Zmienione
- Paczka `docs/rules/` zawiera teraz także `skills/` (→ `docs/packaging.md`); mapy `AI_README` (EN+PL) — wiersz
  `skills/` i słowa kluczowe typografii przy rozdziale 10.

## 1.1.2 — 2026-11-21

Język dobierany do zadania (Python jako default, nie dogmat) i porządki w `docs/`.

### Zmienione
- **[08] Język wg dopasowania, nie z przyzwyczajenia.** Python zostaje domyślny (najszerszy ekosystem do
  skryptów, danych i spinania AI), ale nie jest dogmatem: **Go** (współbieżne usługi, jedna binarka),
  **Rust** (gorące ścieżki, bezpieczeństwo pamięci), **Kotlin** (JVM, Android), **TypeScript/Node** (web w JS),
  gdy wydajność, wdrożenie albo dostępność bibliotek przemawia za nimi — z ADR i pomiarem. + antywzorzec.
- **[17]** strażnicy w `guards/` to referencyjne implementacje w pyteście; projekt w innym języku przenosi
  specyfikację do własnego test runnera.

### Porządki w repo
- `docs/plans/0001` (i18n + pakowanie) usunięty jako zrealizowany: specyfikacja pakowania awansowała do
  stałego dokumentu **`docs/packaging.md`**; reszta planu była historią. Odświeżone `docs/AI_README.md` i
  odwołania w planach 0002/0003.

## 1.1.1 — 2026-11-21

**Przegląd całej doktryny i przejście tnące, wykonane z Claude Opus 5.5.** The Craft to twarde reguły dla
projektów prowadzonych z AI — więc rdzeń zawiera tylko reguły; wiedzę, którą współczesny model ma i tak,
oraz wyjaśnienia przeniesiono na stronę. Treść EN: ~160 → ~62 tys. znaków, **żadna twarda reguła nie
wypadła**. Do tego nowy rozdział 17 z projektu-gospodarza (tam jako `1.1.0`) oraz podział 05 na 05/18/19.
Wszystko w obu językach.

### Przebudowane
- **Jeden format rozdziału:** jednolinijkowy wstęp → **Reguły** (numerowane, jedna linia + dlaczego) →
  **Antywzorce**. Usunięte wykłady, definicje (np. litery SOLID, podstawy SEO/SQL, piramida testów) i
  zakończenia „W praktyce" — jedyną checklistą jest [07].
- **[05] podzielony** (23 kB łamało regułę „jeden plik = jeden temat" z [01]): 05 = git + cofanie + praca
  równoległa + polityka deployu; nowe **[18] Próba generalna wydania** (dev → preprod → prod) i
  **[19] Runbook swapu bazy**.
- **[intro]** skrócone do „czym jest / dla kogo / jak zacząć" — manifest idzie na stronę.

### Dodane
- **[17] Kod zawsze po angielsku** — identyfikatory, **także nazwy testów**, baza, CLI, klucze, opisy commitów;
  proza w języku projektu, zadeklarowanym raz w `CLAUDE.md`.
- **[17] „Reguła bez strażnika to życzenie"** — strażnik indeksu `AI_README` i strażnik języka kodu jako
  **zapadka**; gotowe pliki w **`guards/`** (celowo bez nazwy `test_*.py`, żeby pytest gospodarza nie zbierał
  ich z `docs/rules/`).
- **[01]** wskaźnik: indeksu pilnuje test. **[07]** dwa punkty checklisty Dnia 0 (polityka językowa, strażnicy).
- **`add_chapter.py`** — wpina nowy rozdział wszędzie naraz (dry-run domyślnie); **nie rusza wersji ani
  CHANGELOG** (wspólna oś wersji z Web).

### Zmienione
- **[00, 07] Reguła zerowa:** wskaźnik zwykłym językiem tylko w `CLAUDE.md` i `AGENTS.md` — **bez etykiet
  `SYSTEM`/`URGENT`** (dla współczesnego modelu to kształt prompt injection) i bez wpisu w publicznym `README.md`.
- **[00] Przykazanie VII uogólnione** — z przepisu na swap bazy na regułę: nie gub, nie wyciekaj, nie mutuj
  bez backupu, mapuj po stabilnym kluczu; szczegóły w [19].
- **[06] Pamięć:** jedna reguła zamiast własnego systemu — korzystaj z wbudowanej pamięci agenta, nie kopiuj
  do niej faktów z repo. Usunięte zachowania, które są już defaultem modelu.
- **[16]** tylko polityka projektu (kiedy plan mode jest obowiązkowy, autopilot w mapie uprawnień, model wg
  stawki, worktree na sesję) — bez opisu funkcji harnessu, które starzeją się z wydaniami.
- **[17, 06] Złagodzona reguła terminów:** po angielsku zostają **nazwy, które drukuje narzędzie**; zwykłe
  słowo na czynność może być w języku prozy („wdrożenie"). [06] nie wymaga już „docsów technicznych po angielsku".
- **[07]** brief zapisuje się jako `project-brief.md` (było: `brief-projektu.md` — sprzeczne z [17]);
  usunięta wzmianka o edycjach (to sprawa Web).
- **[08]** rozstrzygnięty konflikt Python vs Node: Python domyślnie, Node gdy warstwa web już jest w JS.
- **[09]** prawo właściwe = Twoja jurysdykcja (było: na sztywno Polska).
- **[12]** feature flagi z pierwszą ryzykowną zmianą dla żywych userów (było: w Dniu 0); ADR tylko przy
  odejściu od domyślnego stacku.
- **`CLAUDE.md` repo** zaktualizowany (zakres rozdziałów, EN jako baza, narzędzia, stan bieżący).

## 1.0.3 — 2026-08-24

Lekcje z pracy w projekcie referencyjnym, wpisane do istniejących rozdziałów (bez zmiany listy rozdziałów —
stąd PATCH), w obu językach (EN kanon + PL). Rdzeń: doktryna jest pisana pod **jednego developera z AI**,
gdzie „solo" i tak znaczy **kilka równoległych sesji Claude** na jednym repo — i to one, nie ludzki zespół,
wymuszają dyscyplinę koordynacji.

### Dodane
- **[intro] „Dla kogo to jest".** Pojedynczy developer + AI jako para; „solo" to i tak wielu piszących
  (równoległe sesje agenta) → reguły koordynacji istnieją już przy drugiej otwartej sesji.
- **[05] Koordynacja pracy równoległej.** Przeramowanie „pracy zespołowej" na **równoległe sesje Claude**;
  diff-przed-mergem do gałęzi deployu i pułapka **cherry-pick 3-way merge**; **`origin` vs lokalne** (deploy
  wypuszcza `origin`, sprawdź push przed deployem); **boot-check na celu przed reloadem**; pełna sekcja
  **próby generalnej deployu: dev → preprod → prod** (budowa preprodu z proda, anonimizacja PII, `SITE_URL`
  env-overridable, pułapki ACME/SSH/canonical). + nowe antywzorce.
- **[14 § 7] Zadania cykliczne: patrz na skutek, nie na runnera.** Czujka mierzy **wiek najświeższego
  rekordu per źródło**, nie kod wyjścia zadania; zielony raport pokrywa tylko to, o czym wie (druga
  ścieżka danych milczy); **konfiguracja harmonogramu to produkcja i żyje poza repo** (nadrabianie
  pominiętego uruchomienia, warunek bateryjny) → do runbooka. + 2 antywzorce.
- **[16] Tryb planowania** jako osobna sekcja (kiedy sięgać, kiedy odpuścić, plan = artefakt przeglądu)
  oraz **izolowany `git worktree` na równoległą sesję** (wspólny checkout = wspólny index). + 3 antywzorce.
- **[15] Serwis odpowiada dwa razy i te odpowiedzi mogą sobie przeczyć.** `robots.txt` to POLITYKA
  właściciela, tarcza antybotowa to MASZYNA, która nie czyta intencji — przedstawiasz się prawdziwie i
  pytasz właściciela, nie szukasz obejścia; 403 z serwera + 200 z innej sieci = blokada ADRESU, 403 z KAŻDEJ
  sieci = tarcza.
- **[03] Guard sprawdza się na incydencie, nie na fiksturze.** Kontrolę pisaną po awarii odtwórz na
  prawdziwych danych tej awarii, zanim jej zaufasz — fiksturę pisze ta sama głowa, która napisała błąd.
- **[04] Ścieżki absolutne na granicy narzędzi** (`/tmp` znaczy co innego w Git Bash / Pythonie / PowerShell)
  oraz **próba generalna masowej mutacji na kopii proda** (nie tylko dry-run).
- **[13] Mobile: viewport to ruchomy cel.** `100dvh` zamiast `100vh` (kolejność deklaracji), elementy nad
  klawiaturą kotwiczone do **`visualViewport`**, `flex-basis` z wiersza staje się wysokością w kolumnie,
  emulator kłamie → mierz geometrię DOM / testuj na profilu urządzenia. + nowe antywzorce.
- **[05] Cofanie: najprawdopodobniej tego nie straciłeś.** Sekcja ratunkowa dla osób niebiegłych w gicie —
  sześć typowych panik i droga powrotna dla każdej (`restore`, `reset --soft`, `reflog`, `ORIG_HEAD`,
  przywrócenie pliku ze starego commita), `reflog` jako przycisk cofania repo oraz **trzy jedyne komendy,
  które realnie niszczą pracę** — i to wyłącznie niezacommitowaną. Reguła spinająca: commituj wcześnie,
  bo destrukcyjne komendy gita nie mają dry-run.
- **[06] Mapa uprawnień — jedna tabela, trzy kolumny** (wolno / zapytaj / nigdy). Granica całej doktryny
  w jednym miejscu, zamiast rozsypki po `00`, `05`, `06` i `16`; lewa kolumna celowo szeroka (to ona czyni
  autopilota bezpiecznym), środkowa per-akcja, prawa nienegocjowalna.
- **[06] Przekazanie stanu, gdy urywa się kontekst.** Długa sesja nie kończy się — zostaje podsumowana,
  a podsumowanie gubi **dlaczego** i **pół-gotowy stan w drzewie**. Dowoź w commitach, nie w rozmowie;
  decyzję zapisz w chwili podjęcia; trwałe fakty do `memory/`; `git status` **jest** przekazaniem dla
  następcy; przy zbliżającym się suficie dowoź, nie zaczynaj. Test: czy następna sesja podniosłaby to
  z samego repo, bez tej rozmowy?
- **[00] Odstępstwo od reguły — i podłoga, która się nie rusza.** Doktryna to default, nie klatka:
  odstępuj **na głos** (nazwij regułę, uzasadnij, zaproponuj zamiennik), ciche pominięcie to grzech;
  precedencja `CLAUDE.md` gospodarza > `docs/rules` > defaulty agenta; reguła wciąż nadpisywana to bug
  doktryny do naprawienia w kanonie. Podłoga: **III, V, VI, VII**.

### Zmienione
- **[00] Reguła zerowa** — „przeczytaj każdy plik" → „przeczytaj Dekalog, resztę grepuj po indeksie
  tematów" (spójność z ekonomią kontekstu z [01]); jawnie: **wskaźnik, nie wklejka**, a kopia
  wendorowana **nie jest** konstytucją projektu-gospodarza.
- **[14 § 2] Runner dobierany do czasu życia zadania** — tło sesji jest trwałe *w* sesji (i należy z niego
  korzystać), ginie *z* sesją; co ma przeżyć sesję → proces odpięty albo harmonogram systemu. Poprzednie
  brzmienie („nie uruchamiaj z tła sesji") przeczyło rozdziałowi [16].
- **[07] Notka `[SYSTEM — READ FIRST]`** doprecyzowana (Dekalog → indeks tematów; **wskaźnik, nie wklejka**).
- **[AI_README, CLAUDE.md]** baner „kopia wendorowana ≠ konstytucja gospodarza", indeks tematów i liczby
  zsynchronizowane ze stanem bieżącym.

---

## 1.0.0 — 2026-06-19

Pierwsze publiczne wydanie — **kompletna doktryna The Craft**, gotowa do wpięcia jako `docs/rules/`
w nowym projekcie. Od pierwszego commita po prod: jak budować z Claude tak, żeby projekt został
zrozumiały, bezpieczny w zmianie i godny zaufania.

### Dodane
- **17 rozdziałów w dwóch językach** (EN kanon + PL — te same rozdziały, te same kotwice):
  **Dekalog** (00) + rdzeń (01–08) + pogłębienie (09–16) — od dokumentacji, testów, gita i wdrożeń,
  przez prawo, SEO i model danych, po wydajność, odporność operacyjną, scraping/AI i prowadzenie Claude.
- **Czytnik HTML** paczki — render `.md` z dwukliku (`file://`), tryb jasny/ciemny, przełącznik EN/PL.
- **Witryna** [thecraft.jakub.solutions](https://thecraft.jakub.solutions) — przyjazne opakowanie z pobieraniem.

---

<!--
Szablon kolejnego wpisu:

## 1.1.0 — RRRR-MM-DD
### Dodane
- …
### Zmienione
- …
### Usunięte
- …
-->
