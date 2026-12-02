# 16 — Prowadzenie Claude

> Funkcje agenta dokumentuje sam agent; ten rozdział ustala tylko **politykę projektu** ich użycia — kiedy
> są obowiązkowe i gdzie są granice.

## Reguły

1. **Plan mode jest obowiązkowy**, gdy kształt pracy jest otwarty, promień rażenia szeroki (migracja, rename
   po całym drzewie, URL-e/redirecty) albo zmianę trudno cofnąć. Plan nazywa pliki, kompromis i **jak wynik
   zostanie zweryfikowany**. Przy ograniczonym fixie — odpuść.
2. **Autopilot to default — w granicach mapy uprawnień** (→ [06](06-collaboration-and-memory.md)). Środkowa
   i prawa kolumna wciąż go zatrzymują; to właśnie czyni autopilota bezpiecznym.
3. **Regułę bez wyjątków egzekwuje konfiguracja agenta, nie sformułowanie w `CLAUDE.md`.** Reguły deny/ask uprawnień,
   hooki i sandbox trzymają niezależnie od tego, co uzna model; `CLAUDE.md` to wskazówka, którą model waży
   wobec całej reszty kontekstu. Zacznij od bazowej konfiguracji z [settings/](../settings/SETTINGS.md).
4. **Model wg stawki:** tańszy do pracy mechanicznej, najmocniejszy do architektury, trudnych bugów i
   wszystkiego, co może zgubić dane. Nigdy nie oszczędzaj na operacji, która może zgubić dane.
5. **Długa praca w tle; to, co ma przeżyć sesję — odpięte** (→ [14](14-operational-resilience.md)).
6. **Przebieg bez nadzoru (headless, z harmonogramu, zostawiony sam) startuje tylko z pięcioma rzeczami:**
   definicją „gotowe", sprawdzeniem, które sam uruchomi, dozwolonym zakresem, twardymi limitami (tury i budżet)
   i znanym miejscem na wynik. Bez nich albo nie kończy się nigdy, albo kończy tam, gdzie nikt nie patrzy.
7. **Rozpraszaj na subagentów**, gdy realnie pomaga szerokość, równoległe niezależne edycje albo
   adwersarialna weryfikacja — zostaje wniosek, nie zrzuty. Nie do poprawki na jedną linię.
8. **Jedna równoległa sesja = jeden `git worktree`.** Dwie sesje w jednym checkoucie dzielą index:
   stageują sobie pliki i wmiatają pół-gotowe edycje do commitów (→ [05](05-git-and-deployments.md); równoległa paczka
   z recenzentem o świeżym kontekście → [`skills/parallel-batch/`](../skills/parallel-batch/SKILL.md)).
9. **Czyść kontekst między niepowiązanymi zadaniami; po dwóch nieudanych poprawkach przestań łatać.** Resztki
   kontekstu sterują nową pracą. Wyczyść go i napisz prompt od nowa — z tym, czego nauczyły porażki.
10. **Powtarzalne procedury stają się skillami; „zawsze rób X po Y" staje się hookiem** (→ [02](02-skills-and-refactoring.md)).

## Antywzorce
- 🚫 Szeroka albo nieodwracalna zmiana bez plan mode — recenzujesz diff zamiast decyzji.
- 🚫 Ręczne potwierdzanie każdej bezpiecznej edycji — wolno i uczy przyklepywania.
- 🚫 Tani model na migracji, która może zgubić dane.
- 🚫 Dwie sesje w jednym checkoucie.
- 🚫 Zadanie, które ma przeżyć sesję, zostawione w tle sesji.
- 🚫 „NIGDY nie rób force-push" wielkimi literami w `CLAUDE.md` jako jedyna bariera — zdanie, które model waży, a nie reguła, którą egzekwuje konfiguracja.
- 🚫 Przebieg headless bez sprawdzenia, limitu tur i limitu budżetu — kończy się, gdy skończą się pieniądze.
