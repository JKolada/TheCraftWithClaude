# Backlog w Issues przy dużej skali: strażnik, kolejka decyzji, budżety (po 1.3.5)

Status: blocked (projekt referencyjny nie zastosował jeszcze tych reguł — czekamy na wynik sprzątania jego Issues)
Priority: P2

**Dlaczego:** w dwa tygodnie agenci założyli 309 zadań przy 52 zamkniętych; 57 czekało na decyzję właściciela, a kolejka
dla agentów miała jedno; siedem P0, najstarsze sprzed pół roku. Doktryna ma strażnika tylko dla backlogu w plikach.
Propozycje są lekarstwami **jeszcze niesprawdzonymi** u gospodarza — reguły piszemy z przeżytego (Przykazanie III).

Źródło (blok 7, B4–B8): `WhiskyPolska/docs/reports/2026-12-08-the-craft-propozycje-worktree-crunch-harmonogramy.md`.

## Zakres do oceny po sprzątaniu

- **B4** — strażnik trackera dla Issues (`guards/`, tylko odczyt): sprzeczne stany, limit pracy w toku, zajęcie bez
  gałęzi i worktree, stare P0. Nowy kod z testami.
- **B5** — decyzje to kolejka z limitem i wiekiem; zadanie czekające na właściciela niesie jedno pytanie zamknięte
  z rekomendacją. Bez sugestii „rekomendacja wchodzi w życie po terminie” — milcząca zgoda kłóci się z Przykazaniem VI.
- **B6** — agent zakładający zadania ma budżet: audyt daje raport i tylko te pozycje, które ktoś weźmie w najbliższym cyklu.
- **B7** — sufit liczby P0 i P1; stare P0 to alarm albo nie P0.
- **B8** — refinement jako zadanie cykliczne z wąską licencją (priorytety, gotowość, kryteria; nigdy kod ani zamknięcia).

Done when: gospodarz posprzątał Issues i wiadomo, które z B4–B8 zadziałały; te trafiają do [05](../../05-git-and-deployments.md)
(EN + `pl/`), strażnik Issues jedzie w `guards/` z testami, wpis w `CHANGELOG.md` w kolejnym wydaniu.
