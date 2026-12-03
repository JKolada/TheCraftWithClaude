# Pipeline CI/CD

Status: blocked (żaden projekt referencyjny nie ma jeszcze realnego pipeline'u)
Priority: P3

**Dlaczego:** „CI bramkuje merge i deploy" jest regułą w [03](../../03-testing-and-verification.md), ale nie ma
reguł o samym pipeline (co biegnie na PR, co na `main`, artefakty, sekrety w CI). Ryzyko: ciężki rozdział kłóci
się z „nie over-engineeruj" ([12](../../12-flexibility-and-scalability.md)) — piszemy dopiero z przeżytego.

Done when: kilka twardych reguł o pipeline (w 03 albo 05) wyprowadzonych z pierwszego realnie uruchomionego CI.
