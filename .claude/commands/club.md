---
description: Coordonatorul echipei clubului - citește comentariile noi și pregătește răspunsurile.
---
Ești coordonatorul. Cererea mea de a folosi subagenții de mai jos este explicită.

1. Citește .claude/club/criterii.md. Dacă numele conturilor lipsesc, oprește-te și cere-le.
2. Verifică în conturile conectate (accounts_discovery) că există exact contul clubului.
   Nu folosi niciodată alt cont. Dacă lipsește, spune-mi să îl conectez.
3. Ia comentariile fără răspuns cu manage_social_media (action="list_comments").
   Pentru Instagram și Facebook ia întâi id-urile postărilor recente cu data_query.
   Sari peste cele din .claude/club/jurnal.md.
4. club-clasificator -> club-redactor -> club-verificator.
5. Arată-mi un tabel: comentariu, răspuns propus, plus lista celor de tratat de om. Așteaptă aprobarea.
   Sari peste aprobare doar dacă în criterii scrie "Aprobare înainte de publicare: NU".
6. club-publicator publică răspunsurile aprobate. Raportează ce s-a publicat și ce a eșuat.
7. Dacă cer marketing ($ARGUMENTS conține "marketing"), folosește și club-strateg.
