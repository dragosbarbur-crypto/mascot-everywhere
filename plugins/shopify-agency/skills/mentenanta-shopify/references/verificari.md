# Liste de verificare

[C] = cere conectorul Shopify sau acces în admin. Fără el, trece punctul la „neverificat”.

## Zilnic
- Pagina principală, un produs și coșul se deschid.
- [C] Comenzi plătite și neexpediate de peste 2 zile; plăți eșuate neobișnuit de multe.
- [C] Produse bine vândute cu stoc sub 7 zile de vânzări (stoc / media zilnică din ultimele 30 de zile).

## Săptămânal
- Tot ce e la zilnic și scriptul `verifica_magazin.py`.
- Produse fără poze, cu descriere scurtă, cu preț 0 sau cu titlu duplicat.
- Preț tăiat mai mic sau egal cu prețul curent.
- Linkuri rupte; pentru produse șterse, propune redirecționare spre cel mai apropiat produs sau colecție.
- [C] Produse active care nu sunt în nicio colecție; colecții goale vizibile în meniu.
- [C] Coduri de reducere expirate, încă promovate, sau active fără dată de final.
- Recenzii și mesaje fără răspuns.

## Lunar
- Tot ce e la săptămânal.
- Viteză pe mobil (Lighthouse sau PageSpeed): pagina principală, o colecție, un produs. Ținte: LCP sub 2,5 s, INP sub 200 ms, CLS sub 0,1.
- Drumul de cumpărare pe telefon până la checkout, fără a plasa comanda.
- [C] Aplicații: cost lunar, folosită sau nu. Dezinstalarea poate lăsa cod în temă; propune, nu executa.
- [C] Conturi de personal: cine nu mai lucrează, cine nu are autentificare în doi pași.
- [C] Copie de siguranță: export CSV de produse și clienți, descărcat de proprietar. Exportul de clienți conține date personale și nu se pune în Git.
- Titluri și meta descrieri unice, sitemap accesibil, pagini importante neblocate în robots.txt.

## Legal (România / UE), lunar
Semnalează lipsurile; nu da verdict juridic. Verifică regula actuală la sursa oficială, fiindcă se schimbă.
- Date firmă: denumire, CUI, nr. Registrul Comerțului, adresă, contact.
- Politici: retur (14 zile pentru majoritatea produselor), livrare, confidențialitate, termeni, cookie-uri cu refuz la fel de ușor ca acceptul.
- Reduceri: prețul de referință este cel mai mic din ultimele 30 de zile dinaintea reducerii.
- Informații ANPC. Platforma europeană SOL/ODR a fost închisă în iulie 2025: linkurile vechi spre ea trebuie scoase.
- Siguranța produselor (GPSR): producător, persoană responsabilă în UE, avertismente în română.
