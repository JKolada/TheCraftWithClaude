# Skill `parallel-batch` v2: baseline, trzy werdykty, szablon raportu (1.4.0)

Status: open
Priority: P2

**Dlaczego:** skill z 1.3.0 opisuje podział na rozłączne pliki i scalanie przez recenzenta. Dziewięć sprintów
wieloagentowych w projekcie referencyjnym dołożyło to, czego w nim nie ma: pomiar baseline przed startem, werdykt
„kod dobry, brakuje decyzji człowieka”, czerwone testy, które pojawiają się dopiero po zintegrowaniu, i sposób na
kilka zadań w jednym pliku.

Źródło (blok 4, P1–P8): `WhiskyPolska/docs/reports/2026-12-08-the-craft-propozycje-worktree-crunch-harmonogramy.md`.

## Zakres (`skills/parallel-batch/SKILL.md` + `reviewer-checklist.md`)

- **P1** — role według modelu (jedna linia, odsyła do reguły o modelu w rozdz. 16).
- **P2** — co wywołanie autoryzuje (zajęcia, agenci, scalenie do gałęzi integracyjnej) i czego nie (prod, środowisko
  próbne, płatności, poczta, teksty prawne, zamykanie zadań).
- **P3** — krok 0: baseline pełnych suit w worktree bazowym (→ `doctrine-baseline-test-gate`).
- **P4** — wspólny brief jako trzecia opcja, gdy zadań nie da się rozdzielić plikami. Dowód z jednego przebiegu —
  oznacz jako opcję, nie domyślną drogę.
- **P5** — recenzent naprawia (najpierw test) i raportuje, co naprawił. **Dopisz granicę:** większa poprawka
  recenzenta to kod, którego nikt nie recenzował — powyżej drobnej zmiany wraca do wykonawcy albo dostaje drugą parę oczu.
- **P6** — trzy werdykty: PASS / HOLD / FAIL.
- **P7** — PASS zadania to nie PASS partii: pełne suity na zintegrowanym drzewie; zmiana po stronie klienta →
  suita w przeglądarce częścią bramki.
- **P8** — szablon raportu z listą „wymaga ludzkich oczu” (sugestia, nie bramka: pozycja dostaje automatyczne
  sprawdzenie albo jest przyjęta jako niezweryfikowana, z nazwy) i follow-upami jako pozycjami backlogu.
- Zajęcie zadania w briefie wykonawcy podaje gałąź i worktree (→ `doctrine-backlog-states-and-claims`).

Done when: skill i checklista recenzenta zawierają P1–P8 z granicą dla P5, cytują rozdziały ścieżką gospodarza
(`docs/rules/NN-*.md`), `AI_README` (oba) opisują zmianę, `test.py` zielony, wpis w `CHANGELOG.md` pod 1.4.0.
