#!/usr/bin/env python3
"""Verifică partea publică a unui magazin Shopify. Doar citește; fără dependențe."""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from html import unescape
from html.parser import HTMLParser
from urllib.parse import quote, urldefrag, urljoin, urlsplit

NIVELURI = ("critic", "important", "de_imbunatatit")
TITLURI = ("Critic", "Important", "De îmbunătățit")
# Linkuri care schimbă coșul/sesiunea sau cer autentificare: nu se urmăresc.
SARITE = re.compile(r"/(cart|checkouts?|account|customer_authentication|cdn|localization)(/|$)")


def descarca(url, pauza=0.3):
    """Întoarce (status, url_final, text, secunde). Status 0 = eroare de rețea."""
    for incercare in range(3):
        time.sleep(pauza)
        start = time.monotonic()
        try:
            adresa = quote(url, safe="%/:=&?~#+!$,;'@()*[]")
            cerere = urllib.request.Request(adresa, headers={"User-Agent": "Mozilla/5.0 (store-check)"})
            with urllib.request.urlopen(cerere, timeout=20) as r:
                corp = r.read(8_000_000).decode("utf-8", "replace")
                return r.status, r.geturl(), corp, time.monotonic() - start
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and incercare < 2:
                time.sleep(2 * (incercare + 1))
                continue
            return e.code, url, "", time.monotonic() - start
        except (OSError, ValueError) as e:
            eroare = str(e)
    return 0, url, eroare, 0.0


class Pagina(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.linkuri, self.meta, self.titlu, self._in_titlu = [], {}, "", False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.linkuri.append(a["href"])
        elif tag == "meta" and a.get("name"):
            self.meta[a["name"].lower()] = a.get("content") or ""
        elif tag == "title" and not self.titlu:
            self._in_titlu = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_titlu = False

    def handle_data(self, data):
        if self._in_titlu:
            self.titlu += data


def numar(valoare):
    try:
        return float(valoare)
    except (TypeError, ValueError):
        return None


def verifica_produse(produse, baza, adauga):
    titluri = defaultdict(list)
    for p in produse:
        link = f"{baza}/products/{p.get('handle', '')}"
        nume = p.get("title") or link
        titluri[nume.strip().lower()].append(link)
        text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", p.get("body_html") or ""))).strip()
        if not p.get("images"):
            adauga("important", "Produs fără poze", nume, link)
        if len(text) < 80:
            adauga("important", "Descriere lipsă sau sub 80 de caractere", nume, link)
        variante = p.get("variants") or []
        preturi = [(numar(v.get("price")), numar(v.get("compare_at_price"))) for v in variante]
        if any(pret is not None and pret <= 0 for pret, _ in preturi):
            adauga("critic", "Preț 0", nume, link)
        if any(vechi and pret is not None and vechi <= pret for pret, vechi in preturi):
            adauga("de_imbunatatit", "Preț tăiat mai mic sau egal cu prețul curent", nume, link)
        if variante and all(v.get("available") is False for v in variante):
            adauga("important", "Stoc epuizat la toate variantele", nume, link)
    for linkuri in titluri.values():
        if len(linkuri) > 1:
            adauga("de_imbunatatit", "Titlu folosit de mai multe produse", f"{len(linkuri)} produse", ", ".join(linkuri))


def verifica(adresa, max_linkuri=60, pauza=0.3):
    """Întoarce raportul; aruncă RuntimeError dacă magazinul nu poate fi verificat."""
    if "://" not in adresa:
        adresa = "https://" + adresa
    status, final, corp, durata = descarca(adresa, pauza)
    if status != 200:
        raise RuntimeError(f"Pagina principală nu s-a deschis (status {status}). {corp}".strip())
    u = urlsplit(final)
    baza = f"{u.scheme}://{u.netloc}"
    probleme, neverificat = [], []

    def adauga(nivel, tip, detaliu, link):
        probleme.append({"nivel": nivel, "tip": tip, "detaliu": detaliu, "link": link})

    if u.path.rstrip("/").endswith("/password"):
        adauga("critic", "Magazinul este închis cu parolă", "Clienții nu pot intra", final)
        neverificat.append("produse și linkuri: magazinul cere parolă")
        return {"magazin": baza, "produse": 0, "linkuri": 0, "probleme": probleme, "neverificat": neverificat}

    if durata > 3:
        adauga("de_imbunatatit", "Pagina principală răspunde lent", f"{durata:.1f} s de aici", final)
    pagina = Pagina(corp)
    if not pagina.titlu.strip():
        adauga("important", "Pagina principală nu are titlu", "", final)
    if not pagina.meta.get("description", "").strip():
        adauga("de_imbunatatit", "Pagina principală nu are meta descriere", "", final)
    if "noindex" in pagina.meta.get("robots", "").lower():
        adauga("critic", "Pagina principală este ascunsă de Google", "meta robots noindex", final)

    status = descarca(baza + "/sitemap.xml", pauza)[0]
    if status in (404, 410):
        adauga("important", "Sitemap lipsă", f"status {status}", baza + "/sitemap.xml")
    elif status != 200:
        neverificat.append(f"sitemap (status {status})")

    produse = []
    for nr in range(1, 101):
        status, _, corp, _ = descarca(f"{baza}/products.json?limit=250&page={nr}", pauza)
        try:
            lot = json.loads(corp)["products"] if status == 200 else None
        except (ValueError, KeyError, TypeError):
            lot = None
        if lot is None:
            neverificat.append(f"catalogul de la pagina {nr} (status {status}, products.json indisponibil)")
            break
        produse += lot
        if len(lot) < 250:
            break
    else:
        neverificat.append("produsele de după primele 25.000")
    verifica_produse(produse, baza, adauga)

    linkuri = []
    for href in pagina.linkuri:
        try:
            link = urldefrag(urljoin(final, href.strip()))[0]
            parti = urlsplit(link)
        except ValueError:
            continue
        if parti.netloc == u.netloc and parti.scheme in ("http", "https") and not SARITE.search(parti.path):
            linkuri.append(link)
    linkuri = list(dict.fromkeys(linkuri))
    if len(linkuri) > max_linkuri:
        neverificat.append(f"{len(linkuri) - max_linkuri} linkuri peste limita de {max_linkuri}")
    for link in linkuri[:max_linkuri]:
        status = descarca(link, pauza)[0]
        if status in (404, 410) or 500 <= status < 600:
            adauga("important", "Link rupt pe pagina principală", f"status {status}", link)
        elif status != 200:
            neverificat.append(f"{link} (status {status})")
    return {"magazin": baza, "produse": len(produse), "linkuri": min(len(linkuri), max_linkuri),
            "probleme": probleme, "neverificat": neverificat}


def ca_text(r):
    linii = [f"# Verificare {r['magazin']}", "",
             f"{r['produse']} produse și {r['linkuri']} linkuri verificate, {len(r['probleme'])} probleme."]
    for nivel, titlu in zip(NIVELURI, TITLURI):
        grupuri = defaultdict(list)
        for p in r["probleme"]:
            if p["nivel"] == nivel:
                grupuri[p["tip"]].append(p)
        if grupuri:
            linii += ["", f"## {titlu}"]
        for tip, lista in grupuri.items():
            linii.append(f"- **{tip}** ({len(lista)})")
            linii += [f"  - {p['detaliu']} {p['link']}".replace("   ", "  ") for p in lista[:10]]
            if len(lista) > 10:
                linii.append(f"  - … încă {len(lista) - 10} (vezi --json)")
    neverificat = r["neverificat"] + ["checkout, comenzi, ciorne, stoc exact, aplicații (cer acces în admin)"]
    return "\n".join(linii + ["", "## Neverificat"] + [f"- {n}" for n in neverificat])


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("adresa")
    a.add_argument("--json", action="store_true")
    a.add_argument("--max-linkuri", type=int, default=60)
    a.add_argument("--pauza", type=float, default=0.3, help="secunde între cereri")
    o = a.parse_args()
    try:
        r = verifica(o.adresa, o.max_linkuri, o.pauza)
    except RuntimeError as e:
        print(f"Verificare imposibilă: {e}", file=sys.stderr)
        return 2
    print(json.dumps(r, ensure_ascii=False, indent=2) if o.json else ca_text(r))
    return int(any(p["nivel"] == "critic" for p in r["probleme"]))


if __name__ == "__main__":
    sys.exit(main())
