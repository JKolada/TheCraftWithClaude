# 01 — Dokumentacja i AI_README

> Przykazanie I: *dokumentuj dla agenta, nie dla archiwum.* Cel: następna sesja rozumie katalog bez
> czytania całego jego kodu.

## Trzy warstwy, podzielone wg czytelnika

| Warstwa | Plik | Zawiera |
|---|---|---|
| **Konstytucja** | `CLAUDE.md` (root) | czym jest projekt, dokładne komendy uruchomienia, **polityki nadpisujące domyślne zachowanie**, datowany „Stan bieżący" z liczbami. Ładowany co sesję. |
| **Mapa katalogu** | `AI_README.md` w każdym katalogu z kodem | indeks modułów, kluczowe API (sygnatura + kontrakt), pułapki, liczby, indeks grep. Czytany **zanim** dotkniesz katalogu. |
| **Referencja / plany** | `docs/` | architektura, model danych, runbooki, `plans/`. |

`README.md` to publiczne drzwi wejściowe (czym jest, jak zacząć) — nie warstwa dla agenta. **Gdzie wpisać
fakt? Zapytaj, kto go czyta** — i wpisz raz; pozostałe pliki linkują.

## Reguły

1. **`CLAUDE.md` wskazuje na mapy `AI_README.md`** — bez tego wskaźnika nowa sesja nie wie, że istnieją.
2. **Linia trafia do `CLAUDE.md` tylko wtedy, gdy agent nie wyczyta jej z repo** (albo nie wpadłby, żeby
   tam szukać). Reszta rozwadnia linie, które się liczą: bez podkreśleń WIELKIMI LITERAMI, bez esejów
   o architekturze — te idą do `docs/`.
3. **Instrukcje dla jednego obszaru mieszkają przy nim** — w pliku reguł z zakresem ścieżek (np.
   `.claude/rules/` z filtrem ścieżek) albo w zagnieżdżonym `CLAUDE.md` — nie w jednym, wiecznie rosnącym
   pliku w rootcie. Ładują się, gdy agent tam pracuje.
4. **`AI_README.md` aktualizujesz przed commitem**, w tym samym commicie co kod. Indeksu pilnuje test
   (każdy moduł wymieniony, sufit rozmiaru) → [17](17-language-and-guards.md).
5. **Indeks pisz pod `grep`, nie do czytania.** Gęste od słów kluczowych jednolinijkowce: konkretne nazwy,
   synonimy, oba języki w projekcie dwujęzycznym. `grep -i <temat>` ma trafić **jedną linię** wskazującą **jeden plik**.
6. **Jeden plik = jeden temat.** Temat rozsypany po pięciu plikach to pięć trafień i spalony kontekst.
7. **Stan, nie intencja.** Opisuj, co kod robi teraz; kasuj wpisy usuniętego kodu — martwy wpis jest gorszy
   niż żaden. Liczby (rekordy, testy) się starzeją → aktualizuj je.
8. **`docs/` opisuje wyłącznie bieżącą wersję.** Historia żyje w gicie i `CHANGELOG`; aktualizujesz dokument,
   nie trzymasz starej wersji obok.
9. **`docs/plans/` to backlog — jeden plik na otwartą pozycję i nic więcej** (nazewnictwo, status, nośniki → [05](05-git-and-deployments.md)).
   Raporty i audyty → `docs/reports/<RRRR-MM-DD>-<temat>.md`; decyzja → ADR / dokument, którym rządzi. Gdy pozycja
   wejdzie, wpisz decyzję do jej dokumentu / `CLAUDE.md` i **usuń plik** — git trzyma zapis.
10. **Nowy katalog powstaje razem ze swoim `AI_README.md`** — nigdy „później".
11. **Artefakty generowane (HTML, snapshoty) to pochodne:** commituj, nigdy nie edytuj ręcznie, regeneruj na
   polecenie (skill), nie przy każdym commicie.

Aktualizuj docsy przy: nowym module/funkcji/skrypcie/fladze, zmianie schematu, zmianie zachowania (próg,
fallback), zmianie liczb. Nie przy: czystym bugfixie bez zmiany API, literówkach.

## Antywzorce
- 🚫 „Uzupełnię docsy na końcu" — koniec nie nadchodzi, docsy kłamią.
- 🚫 `AI_README` opisujący życzenia zamiast stanu.
- 🚫 Ten sam stan skopiowany do pięciu plików — jedno źródło prawdy, reszta linkuje.
- 🚫 Ogólnikowe opisy („helpery", „różne reguły") — grep pudłuje, agent czyta wszystko.
- 🚫 `CLAUDE.md` w rootcie rosnący z każdą lekcją — setki linii wielkimi literami, których nikt, łącznie z agentem, nie przestrzega.
