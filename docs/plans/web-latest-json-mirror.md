# Lustro `latest.json` i zipów na witrynie

Status: open
Priority: P2

**Dlaczego:** od 1.2.0 `update.py` u gospodarzy czyta `latest.json` z GitHub Releases. Jedno źródło to jeden
punkt awarii (limity API, zablokowany GitHub w sieci firmowej), a człowiek bez gita nie ma gdzie kliknąć „pobierz".
Rzemiosło Web i tak konsumuje `craft.json` przy buildzie — może też wystawić wydanie.

Done when: Web przy buildzie kopiuje `latest.json` i oba zipy bieżącego wydania pod
`https://thecraft.jakub.solutions/latest.json` (z `url` względnymi albo wskazującymi na lustro, sha256 bez zmian);
strona pobierania pokazuje wersję, datę, notatki i oba warianty; `python docs/rules/update.py check --source
https://thecraft.jakub.solutions/latest.json` zwraca ten sam wynik co źródło domyślne.
