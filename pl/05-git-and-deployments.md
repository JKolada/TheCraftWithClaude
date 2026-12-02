# 05 — Git i wdrożenia

> Przykazania II, VI, VIII, IX. Git to pamięć projektu i przycisk cofania dla całej reszty; polityka
> deployu to miejsce, gdzie błąd kosztuje najwięcej. Próba na preprodzie → [18](18-release-rehearsal.md);
> swap bazy proda → [19](19-database-swap-runbook.md).

## Nawyki w gicie

1. **Szukaj w historii, zanim zaimplementujesz:**
   ```bash
   git log -S"symbol" --oneline     # gdzie narodził się symbol/flaga/kolumna
   git log -G"regex" --oneline      # commity, których diff pasuje
   git log --grep="słowo" --oneline # opisy commitów
   git blame <plik> -L a,b          # kto/kiedy/dlaczego
   ```
2. **Trzymaj `git status` czysty.** Jeden temat na commit. Śmieci (`.bak`, pliki tymczasowe, przypadkowe
   bazy) wcześnie do `.gitignore` (komentarz `#` w osobnej linii). Plik widoczny jako zmieniony przy pustym
   `git diff HEAD` to szum CRLF, nie praca — nie commituj go.
3. **Sieroty:** niezacommitowana praca, której nie pisałeś (innej sesji), **nigdy nie trafia do Twojego
   commita ani deployu** bez potwierdzenia — zapytaj, czy to skończona praca, czy eksperyment.
4. **Opisy commitów po angielsku**, co + dlaczego, `refs #N` / `fixes #N`.

## Cofanie: najprawdopodobniej tego nie straciłeś

Zacommitowana praca jest do odzyskania; git pamięta każdą pozycję gałęzi (~90 dni). **Commituj wcześnie** —
commit jest darmowy, prywatny do pushu i jest Twoim punktem zapisu.

| Sytuacja | Droga powrotna |
|---|---|
| Rozwalony plik, bez commita | `git restore <plik>` |
| Cofnij ostatni commit, zostaw pracę | `git reset --soft HEAD~1` |
| Commit na złej gałęzi | `git branch <właściwa>` tutaj, potem `git reset --hard HEAD~1` na złej |
| Skasowana gałąź / „zgubione" commity | `git reflog` → znajdź hash → `git branch <nazwa> <hash>` |
| Merge poszedł źle (bez pushu) | `git reset --hard ORIG_HEAD` |
| Potrzebny plik w dawnej wersji | `git show <commit>:<ścieżka>` · `git restore --source=<commit> -- <ścieżka>` |

Tylko trzy komendy niszczą pracę — i tylko **niezacommitowaną**: `git reset --hard`, `git restore .` /
`git checkout .`, `git clean -fd`. Git nie ma dla nich dry-runu: **wcześniejszy commit jest dry-runem** (→ IV).

## Praca równoległa: backlog i krótkie gałęzie

„Solo" to i tak wielu piszących: jeden developer rutynowo odpala **kilka sesji Claude** na jednym repo.
„Drugą stroną" jest zwykle inna sesja — czytaj „współpracownik" jako „inna sesja".

**Backlog to lista, nie pamięć — jeden nośnik na repo, dobrany do skali.** Przeżyje urwanie kontekstu tylko
wtedy, gdy leży tam, gdzie każda sesja go przeczyta (→ [06](06-collaboration-and-memory.md)):

1. **Domyślnie pliki w `docs/plans/`; GitHub Issues, gdy pozycji są dziesiątki albo liczą się zależności**
   („blocked by", etykiety, filtry). Jeden nośnik na repo — drugi trzyma tylko to, czego tamten nie umie: indeks,
   projekt. Ta sama pozycja nigdy nie żyje w obu (plik może linkować swoje issue; wtedy `fixes #N` w PR).
2. **Jeden plik na otwartą pozycję, z adresem obszaru:** `docs/plans/<obszar>-<rezultat>.md` albo
   `docs/plans/<obszar>/<rezultat>.md` — jeden układ na repo; podkatalogi lepiej się skalują. `<obszar>` pochodzi
   z **zadeklarowanego słownika dziedzin produktu** — części kodu i te spoza kodu (`web`, `api`, `privacy`,
   `seo`, `legal`); w Issues ta sama lista to etykiety `area:*`.
3. **Identyfikatory są stabilne i bezkolizyjne:** slug rezultatu (opcjonalnie z datą, `2026-12-02-…`) albo numer
   issue — nadaje go serwer. **Żadnych lokalnych liczników:** dwie równoległe sesje wezmą to samo `0008`.
   Identyfikatora już cytowanego z kodu lub commitów **nigdy się nie przemianowuje** — przenosisz plik, nazwa zostaje.
4. **Żadnego wspólnego pliku-listy** (`BACKLOG.md`, `TODO.md`): edytuje go każda sesja, każda gałąź ma na nim
   konflikt. Indeks, który *mapuje* pozycje (kolejność, zależności), jest OK; pozycje w nim nie mieszkają.
5. **Jeden ekran na pozycję:** rezultat jako tytuł, `Status: open | in progress (<gałąź>) | blocked (<przez co>)`,
   dlaczego, `Done when:` (kryteria zaliczenia). Etykiety pól zostają po angielsku — czyta je strażnik (→ [17](17-language-and-guards.md)).
6. **Backlog zmienia się w tym samym commicie co kod:** pierwszy commit na gałęzi ustawia
   `in progress (<gałąź>)` — to rezerwacja widoczna dla innych sesji; commit kończący pozycję **usuwa jej plik**.
   Historię trzyma git; osobny commit „aktualizacja backlogu" znaczy, że stan się rozjechał.
7. **Pozycja spina pracę:** gałąź `feat/<obszar>-<rezultat>` / `fix/…`, commity `refs <id>`.
8. **Zastała pozycja to decyzja, nie zombie:** nietknięta od tygodni → zrób, przytnij zakres albo usuń.
9. **`docs/plans/` trzyma wyłącznie pozycje backlogu.** Raporty i audyty to datowane zdjęcia stanu →
   `docs/reports/<RRRR-MM-DD>-<temat>.md`, potem już nieedytowane; projekty i architektura → `docs/` albo ADR;
   artefakty generowane (plany dry-run, JSON) leżą obok skryptów, które ich używają.
10. **Kształtu pilnuje strażnik:** [`guards/plans_guard.py`](../guards/plans_guard.py) — układ, zadeklarowany obszar,
    `Status:` i `Done when:`, brak wspólnej listy, dawne identyfikatory wymienione jawnie jako zastane.

**Krótkie gałęzie** żyjące godziny–dni; małe diffy (w zespole — PR); merge, kasuj, synchronizuj się z gałęzią integracyjną często:
1. **Diff przed mergem do gałęzi deployu** — merge wnosi *każdy* commit ze źródła, także pracę innych sesji:
   `git log <deploy>..<źródło> --oneline`. Pilny izolowany fix idzie **cherry-pickiem**.
2. **Po każdym cherry-picku sprawdź wynik:** `git diff <baza-deployu> HEAD --stat` ma pokazać tylko Twoją
   zmianę — fallback 3-way potrafi wciągnąć cudzy hunk (zabłąkany `require` → crash przy starcie → 502).
3. **Jedna równoległa sesja = jeden `git worktree`**, nigdy dwie sesje w jednym checkoucie (→ [16](16-driving-claude.md)).
4. **Solo każda paczka pracy (batch) idzie na gałęzi paczki — sekwencyjna czy równoległa.** Odetnij ją od gałęzi
   integracyjnej (`develop`, a gdy go nie ma — `main`); równoległe jednostki dostają własną gałąź + worktree odcięte
   od paczki. Sesja-recenzent ze **świeżym kontekstem** przegląda i merguje; zielona paczka wchodzi do gałęzi
   integracyjnej przez `--no-ff`. Pojedynczy trywialny fix może wejść wprost do gałęzi integracyjnej (→ [`skills/parallel-batch/`](../skills/parallel-batch/SKILL.md)).
5. **Pliki wspólne rusza się tylko przy integracji** — changelog, wersja, indeksy, pliki generowane. Wykonawcy
   siedzą w rozłącznych plikach; recenzent aktualizuje wspólne raz, po mergach.
6. **W zespole nikt nie merguje własnej pracy** — każda gałąź idzie przez PR i przegląd człowieka. Agent może
   otworzyć PR i odpowiadać na uwagi z review; nie merguje.
7. **Lokalny merge jest wolny; push i deploy nadal czekają na wyraźne „tak"** (→ VI, [06](06-collaboration-and-memory.md)).

**Branching rośnie z projektem — każdy szczebel dokładasz, gdy wymusi go metryka:**
1. Solo, brak żywych userów → sam `main`, commitowany z dyscypliną: praca wchodzi przejrzanymi paczkami (reguła 4).
2. Pierwsze wdrożenie produkcyjne → każda zmiana na krótkiej gałęzi, przejrzana, zmergowana do zawsze-wdrażalnego `main`, deploy otagowany.
3. Więcej osób / równoległe nurty → `develop` do integracji, wydania `develop → main`, najpierw sprawdzone
   na preprodzie — kopii proda (→ [18](18-release-rehearsal.md)).

Każda zmiana trafia do gałęzi integracyjnej przejrzana — solo przez sesję-recenzenta ze świeżym kontekstem (trywialny
fix: świadomy drugi przegląd własnego diffu); w zespole przez człowieka na PR.

## Wdrożenia — polityka nadrzędna

> ⛔ **Nigdy nie deployuj na prod automatycznie.** Pull na serwerze, reload, migracja, swap bazy, flaga
> maintenance — **tylko na wyraźne „wdrażaj" użytkownika.** Możesz zaproponować deploy; czekasz na „tak".
> Commit i push to nie deploy. Ta reguła bije każdy tryb auto.

Procedura — preflight, STOP przed „wdrażaj", tag, changelog → [`skills/release/`](../skills/release/SKILL.md).

1. **Serwer wdraża `origin/<gałąź>`, nie Twój laptop.** Przed każdym deployem: `git fetch`, potem
   `git log origin/<g>..<g>` (niewypchnięte commity → najpierw push) i `git log <g>..origin/<g>` (inna sesja
   wypchnęła → najpierw pull).
2. **Boot-check na celu przed reloadem:** po pullu uruchom nowy kod w jednorazowym procesie
   (`node -e "require('./src/app')"`, z `listen` za `require.main === module`); reload **tylko** na jego
   marker OK. Crash zostawia wtedy stary proces w pracy.
3. **Dwa typy deployu.** Sam kod → pull + boot-check + reload bez przestoju. Migracja / zmiana zależności /
   swap bazy → **okno maintenance** (firmowa strona 503), żeby nic nie działało na pół-zmigrowanym schemacie.
4. **Taguj każdy deploy:** `git tag -a deploy-$(date +%F) -m "<co idzie live>"` + `git push --tags`.
   Co jest live: `git describe --tags --abbrev=0 --match 'deploy-*'`. Rollback kodu = checkout tagu + reload;
   rollback schematu = przywrócenie backupu.
5. **Każdy deploy aktualizuje publiczny changelog** prostym językiem — co user zyskuje.
6. **Każdy incydent na prodzie staje się datowaną, numerowaną lekcją w runbooku** (`docs/`), czytaną przed
   kolejnym deployem (→ [14](14-operational-resilience.md)).
7. **Pierwsi realni userzy = nocny backup bazy, tagi deployów i firmowa strona maintenance — wszystko pierwszego dnia ruchu.**

## Antywzorce
- 🚫 Auto-deploy, „gotowe, więc idzie".
- 🚫 Deploy bez uzgodnienia lokalne ⇄ `origin` — niewypchnięte commity po cichu nie jadą.
- 🚫 Merge wspólnej gałęzi do gałęzi deployu bez przeczytania, co wnosi.
- 🚫 Długo żyjąca gałąź „wielki refaktor"; PR „wszystko naraz".
- 🚫 Równoległe sesje na jednej gałęzi albo w jednym checkoucie — każda potrzebuje własnej gałęzi + worktree.
- 🚫 Wykonawcy edytujący pliki wspólne (changelog, wersja, indeks) — wtedy każda gałąź konfliktuje z każdą.
- 🚫 Autor mergujący własną pracę bez przeglądu — solo recenzentem jest świeża sesja; w zespole żadnego self-merge.
- 🚫 Praca bez pozycji w backlogu — po miesiącu nikt nie wie „dlaczego".
- 🚫 Jeden wspólny `BACKLOG.md` albo identyfikatory z lokalnego licznika — równoległe sesje zderzają się na tym samym pliku lub numerze.
- 🚫 Przemianowanie identyfikatora, który cytują kod i commity — pęka każde odwołanie; przenieś plik, zostaw nazwę.
- 🚫 Audyty, raporty i projekty zaparkowane w backlogu — nie mają `Done when:`; ich miejsce to `docs/reports/` / `docs/`.
- 🚫 Skończone pozycje trzymane „dla porządku" albo backlog aktualizowany osobnym commitem — zapisem jest git.
- 🚫 To samo zadanie w issue i w pliku — dwa nośniki, dwie prawdy, jedna z nich nieaktualna.
- 🚫 Brak tagu deployu — „co jest live?" staje się zgadywanką.
- 🚫 Niezmiennik skryptu deployu bez testu (`$(date)` rozwinięty raz → każdy backup nadpisuje ten sam plik).
