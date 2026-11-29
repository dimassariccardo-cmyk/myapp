"""Legge le offerte della settimana di Coop Firenze ed Esselunga per i negozi scelti
e le salva in offerte.json, che l'app Menù di Casa usa per proporre menù e spesa.

Gira da solo su GitHub (vedi .github/workflows/offerte.yml) una volta al giorno.
Per cambiare negozio modifica le due righe qui sotto.

Coop: codice del punto vendita, si legge nell'indirizzo della pagina del negozio
      su coopfirenze.it (es. .../firenze-novoli?id=001035 -> "001035").
Esselunga: sigla del negozio, le ultime lettere prima di .html nella pagina
      "Volantini" del negozio su esselunga.it (es. ...via-di-novoli-firenze.oli.html -> "OLI").
"""
import io, json, re, sys, time, datetime, urllib.request

COOP_NEGOZIO = "001035"      # Coop.fi Firenze Novoli
ESSELUNGA_NEGOZIO = "OLI"    # Esselunga di via Di Novoli, Firenze

UA = "Mozilla/5.0 (compatible; menu-di-casa/1.0; uso personale)"


def get(url, binary=False, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "it-IT,it"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return data if binary else data.decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def euro(s):
    try:
        return round(float(str(s).replace(",", ".")), 2)
    except ValueError:
        return None


# ---------------- Coop Firenze: PDF del volantino del negozio ----------------
NOISE = re.compile(r"OFFERT|VALID|REPARTO|ESCLUSIVA|SOCI\b|PUNTI|VOLANTIN|PAGINA|PAG\.|RICETTA|SCONTO|BUONO|"
                   r"PREZZO|ALCUNI ESEMPI|UN ESEMPIO|FINO A|MAX \d|CARTA|IVA|COOP\.FI$|^DAL |^AL |NOVEMBRE|DICEMBRE|"
                   r"GENNAIO|FEBBRAIO|MARZO|APRILE|MAGGIO|GIUGNO|LUGLIO|AGOSTO|SETTEMBRE|OTTOBRE")
SIZE = re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:g|kg|ml|cl|l|lt|pz|pezzi|conf\.?|x\s?\d+)\b", re.I)
PRICE = re.compile(r"€\s?(\d{1,3},\d{2})|(\d{1,3},\d{2})\s?€")
PCT = re.compile(r"-\s?(\d{2})\s?%")


def is_caps(line):
    letters = [c for c in line if c.isalpha()]
    if len(letters) < 4:
        return False
    up = sum(1 for c in letters if c.isupper())
    return up / len(letters) > 0.85


def parse_coop_pdf(pdf_bytes):
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(pdf_bytes))
    items, seen = [], set()
    for pno, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception:  # noqa: BLE001
            continue
        lines = [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
        lines = [l for l in lines if l]
        i = 0
        while i < len(lines):
            l = lines[i]
            if is_caps(l) and not NOISE.search(l.upper()) and not PRICE.search(l):
                block = [l]
                j = i + 1
                while j < len(lines) and len(block) < 3 and is_caps(lines[j]) and not NOISE.search(lines[j].upper()) \
                        and not PRICE.search(lines[j]) and not SIZE.search(block[-1]):
                    block.append(lines[j]); j += 1
                name = " ".join(block)
                if j < len(lines) and not SIZE.search(name) and SIZE.search(lines[j]) and len(lines[j]) < 60:
                    name += " " + lines[j]; j += 1
                name = re.sub(r"\s+", " ", name).strip(" -–")
                name = re.sub(r"(?<=\d) (?=\d)", "", name)                 # "2 5 0 G" -> "250 G"
                name = re.sub(r"^(?:S?CONTO S?\s*\d+\s?%\s*)", "", name)   # resti di "SCONTO 30%"
                name = re.sub(r"\s*MAX \d+ PEZZI.*$", "", name, flags=re.I)
                if 6 <= len(name) <= 140 and SIZE.search(name):
                    # Nel PDF i prezzi finiscono spesso accanto al prodotto sbagliato (impaginazione a colonne):
                    # teniamo solo lo sconto in percentuale scritto subito sotto il nome, che è affidabile.
                    disc = None
                    k = j
                    tail = []
                    while k < len(lines) and k < j + 6 and not (is_caps(lines[k]) and SIZE.search(" ".join(lines[k:k + 2])) and not lines[k].upper().startswith("SCONTO")):
                        tail.append(lines[k]); k += 1
                    m = re.search(r"SCONTO\s*(\d{2})\s?%|-\s?(\d{2})\s?%", " ".join(tail))
                    if m:
                        disc = int(m.group(1) or m.group(2))
                    key = name.lower()
                    if key not in seen:
                        seen.add(key)
                        items.append({"name": name.title(), "price": None, "disc": disc, "page": pno})
                i = j
            else:
                i += 1
    return items


def coop():
    info = json.loads(get(f"https://www.coopfirenze.it/.puntovendita.store.json?code={COOP_NEGOZIO}"))
    today = datetime.datetime.now(datetime.timezone.utc).isoformat()
    flyers = [f for f in info.get("flyers", []) if f.get("uri", "").endswith(".pdf") and f.get("showFlyer", True)]
    # volantini validi oggi (o il più recente)
    flyers.sort(key=lambda f: f.get("flyerValidityStart", ""), reverse=True)
    live = [f for f in flyers if f.get("flyerValidityStart", "") <= today <= f.get("flyerValidityEnd", "9999")] or flyers[:1]
    out = []
    for f in live:
        url = "https://www.coopfirenze.it" + f["uri"]
        items = parse_coop_pdf(get(url, binary=True))
        out.append({"title": f.get("title", "Volantino"), "from": f.get("flyerValidityStart", "")[:10],
                    "to": f.get("flyerValidityEnd", "")[:10], "url": url, "items": items})
    name = info.get("descrizione") or "Coop Firenze"
    return {"store": name.title(), "code": COOP_NEGOZIO, "flyers": out}


# ---------------- Esselunga: offerte online del negozio ----------------
ESS = "https://www.esselunga.it"


def ess_item(it):
    p = lambda k: (it.get(k) or [None])[0] if isinstance(it.get(k), list) else it.get(k)
    mech = p("promozioni_desMeccanica") or ""
    if "SENZA OFFERTA" in mech.upper():
        return None
    price = p("promozioni_prezzoPromo") or it.get("prezzo")
    pct = p("promozioni_scontoPercentuale")
    try:
        pct = int(float(pct)) if pct not in (None, "") else None
    except ValueError:
        pct = None
    return {"name": it.get("title", "").strip(), "price": round(float(price), 2) if price else None,
            "disc": pct, "deal": mech.title() if mech else None,
            "to": (p("promozioni_dataFinePromoArticolo") or "")[:10]}


def esselunga():
    store_url = f"{ESS}/it-it/promozioni/volantini.{ESSELUNGA_NEGOZIO.lower()}.html"
    html = get(store_url)
    promos = sorted(set(re.findall(r"volantino-digitale\.([a-z0-9-]+)\.%s\.(\d+)\.html" % ESSELUNGA_NEGOZIO.lower(), html)))
    m = re.search(r"Esselunga di [^<\"|]{3,60}", html)
    out = []
    for slug, cod in promos:
        if "giocattol" in slug:
            continue
        items, page = [], 0
        while page < 30:
            url = (f"{ESS}/services/istituzionale35/digital-grid.condition:nav_menu.abbrev:{ESSELUNGA_NEGOZIO}"
                   f".page:{page}.rows:100.codPromo:{cod}.json")
            data = json.loads(get(url))
            batch = data.get("items") or []
            for it in batch:
                for x in (it.get("related_items") or [it]):
                    e = ess_item(x)
                    if e and e["name"]:
                        items.append(e)
            page += 1
            if len(batch) < 100:
                break
            time.sleep(1)
        out.append({"title": slug.replace("-", " ").title(), "code": cod,
                    "url": f"{ESS}/it-it/promozioni/volantini/volantino-digitale.{slug}.{ESSELUNGA_NEGOZIO.lower()}.{cod}.html",
                    "items": items})
        time.sleep(1)
    return {"store": m.group(0).strip() if m else "Esselunga", "code": ESSELUNGA_NEGOZIO, "flyers": out}


def main(path="offerte.json"):
    result = {"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"), "shops": {}}
    for key, fn in (("coop", coop), ("esselunga", esselunga)):
        try:
            result["shops"][key] = fn()
            n = sum(len(f["items"]) for f in result["shops"][key]["flyers"])
            print(f"{key}: {n} prodotti")
        except Exception as e:  # noqa: BLE001
            print(f"{key}: ERRORE {e}", file=sys.stderr)
            result["shops"][key] = {"error": str(e)[:200], "flyers": []}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(*(sys.argv[1:2]))
