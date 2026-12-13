#!/usr/bin/env python3
"""Shopify -> factures micro-entreprise (franchise en base de TVA).

Lit l'export CSV des commandes Shopify (Admin > Commandes > Exporter) et
produit des factures PDF numerotees F-AAAA-NNN sans trou ni doublon,
des avoirs AV-AAAA-NNN pour les remboursements, un journal des ventes
et un recapitulatif des ventes par jour.

Regles appliquees :
- le numero de commande Shopify n'est JAMAIS le numero de facture ;
- seule une commande payee recoit une facture ; une commande annulee
  avant paiement ne consomme aucun numero ;
- les factures sont emises dans l'ordre chronologique des paiements ;
- un registre (registre.json) garde le compteur d'une execution a
  l'autre : relancer le script ne refacture jamais une commande ;
- une facture n'est jamais supprimee : un remboursement donne un avoir.

Usage :
    python shopify_factures.py commandes.csv --config vendeur.json --sortie factures/
    python shopify_factures.py commandes.csv --config vendeur.json --sortie factures/ --simulation

Ce script produit des factures PDF classiques. Ce n'est PAS une facture
electronique au sens de la reforme 2027 (Factur-X/UBL/CII transmis par une
plateforme agreee).
"""
import argparse
import csv
import json
import sys
from collections import OrderedDict, defaultdict
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from xml.sax.saxutils import escape

PAID_STATUSES = {"paid", "partially_refunded", "refunded"}
CENT = Decimal("0.01")
ZERO = Decimal("0")


# ---------- lecture ----------

def money(value):
    value = (value or "").strip().replace(" ", "").replace(" ", "").replace(",", ".")
    if not value:
        return ZERO
    try:
        return Decimal(value).quantize(CENT, ROUND_HALF_UP)
    except Exception:
        return ZERO


def parse_dt(value):
    value = (value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S %z", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def read_orders(csv_path):
    """Regroupe les lignes de l'export (une ligne par article) par commande."""
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        sample = f.read(4096)
        f.seek(0)
        delimiter = ";" if sample.count(";") > sample.count(",") else ","
        reader = csv.DictReader(f, delimiter=delimiter)
        missing = {"Name", "Financial Status", "Lineitem name"} - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"Colonnes absentes du CSV : {', '.join(sorted(missing))}. "
                     "Utilisez l'export Shopify 'Commandes' (pas 'Commandes en cours').")
        orders = OrderedDict()
        for row in reader:
            name = (row.get("Name") or "").strip()
            if not name:
                continue
            if name not in orders:
                orders[name] = {"head": row, "lines": []}
            orders[name]["lines"].append({
                "name": (row.get("Lineitem name") or "").strip(),
                "sku": (row.get("Lineitem sku") or "").strip(),
                "qty": int(money(row.get("Lineitem quantity")) or 0),
                "price": money(row.get("Lineitem price")),
            })
    return orders


def client_of(head):
    def g(k):
        return (head.get(k) or "").strip()
    pfx = "Billing" if g("Billing Name") or g("Billing Address1") else "Shipping"
    addr = [g(f"{pfx} Address1"), g(f"{pfx} Address2"),
            " ".join(x for x in (g(f"{pfx} Zip"), g(f"{pfx} City")) if x), g(f"{pfx} Country")]
    ship_addr = [g("Shipping Address1"), " ".join(x for x in (g("Shipping Zip"), g("Shipping City")) if x)]
    company = g("Billing Company") or g("Shipping Company")
    return {
        "nom": g(f"{pfx} Name") or g("Email") or "Client",
        "societe": company,
        "adresse": [a for a in addr if a],
        "adresse_livraison": [a for a in ship_addr if a] if pfx == "Billing" and ship_addr[0] and ship_addr[0] != addr[0] else [],
        "pro": bool(company),
    }


# ---------- registre ----------

def load_registry(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"compteurs": {}, "commandes": {}, "documents": [], "derniere_date": None}


def next_number(reg, prefix, year):
    key = f"{prefix}-{year}"
    reg["compteurs"][key] = reg["compteurs"].get(key, 0) + 1
    return f"{key}-{reg['compteurs'][key]:03d}"


def issue_date(reg):
    """Date d'emission = jour ou la piece est creee (jamais antidatee).

    Si l'horloge recule (registre deja date plus tard), on garde la derniere
    date pour que l'ordre chronologique des numeros reste vrai.
    """
    today = date.today()
    last = date.fromisoformat(reg["derniere_date"]) if reg["derniere_date"] else None
    d = max(today, last) if last else today
    reg["derniere_date"] = d.isoformat()
    return d


# ---------- PDF ----------

def fmt_eur(x):
    s = f"{x:,.2f}".replace(",", " ").replace(".", ",")
    return f"{s} €"


def fmt_d(d):
    return d.strftime("%d/%m/%Y")


def build_pdf(path, cfg, doc):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    ss = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=ss["Normal"], fontSize=9.5, leading=12.5)
    small = ParagraphStyle("s", parent=body, fontSize=8, leading=10.5, textColor=colors.HexColor("#444444"))
    title = ParagraphStyle("t", parent=ss["Title"], fontSize=18, alignment=0, spaceAfter=2)
    v = cfg["vendeur"]
    c = doc["client"]

    seller = [f"<b>{escape(v['nom'])} EI</b>" + (f" — {escape(v['nom_commercial'])}" if v.get("nom_commercial") else "")]
    seller += [escape(a) for a in v["adresse"]] + [f"SIREN {escape(v['siren'])}"]
    if v.get("immatriculation"):
        seller.append(escape(v["immatriculation"]))
    seller += [escape(x) for x in (v.get("email"), v.get("telephone")) if x]

    c = {k: (escape(x) if isinstance(x, str) else [escape(i) for i in x] if isinstance(x, list) else x)
         for k, x in c.items()}
    buyer = ["<b>Facturé à</b>"]
    if c["societe"]:
        buyer += [f"<b>{c['societe']}</b>", c["nom"]]
    else:
        buyer.append(f"<b>{c['nom']}</b>")
    buyer += c["adresse"]
    if c["pro"]:
        buyer.append("SIREN client : [À COMPLÉTER]")
    if c["adresse_livraison"]:
        buyer += ["<i>Livré à :</i>"] + c["adresse_livraison"]

    is_credit = doc["type"] == "avoir"
    story = [
        Table([[Paragraph("<br/>".join(seller), body), Paragraph("<br/>".join(buyer), body)]],
              colWidths=[95 * mm, 80 * mm],
              style=[("VALIGN", (0, 0), (-1, -1), "TOP")]),
        Spacer(1, 10 * mm),
        Paragraph(("AVOIR" if is_credit else "FACTURE") + f" n° {doc['numero']}", title),
    ]
    meta = [f"Date d'émission : {fmt_d(doc['date'])}"]
    if is_credit:
        meta.append(f"Annule partiellement ou totalement la facture n° {doc['facture_origine']} "
                    f"du {fmt_d(doc['date_facture_origine'])}")
    else:
        meta.append(f"Date de la vente : {fmt_d(doc['date_vente'])}")
    meta += [f"Référence commande : {doc['commande']}", "Nature de l'opération : Livraison de biens"]
    story += [Paragraph("<br/>".join(meta), body), Spacer(1, 6 * mm)]

    rows = [["Désignation", "Qté", "PU HT", "Total HT"]]
    for ln in doc["lignes"]:
        rows.append([Paragraph(ln["designation"], body), str(ln["qte"]), fmt_eur(ln["pu"]), fmt_eur(ln["total"])])
    rows.append(["", "", "Total HT", fmt_eur(doc["total"])])
    rows.append(["", "", "À déduire" if is_credit else "Net à payer", fmt_eur(doc["total"])])
    n = len(rows)
    t = Table(rows, colWidths=[100 * mm, 15 * mm, 30 * mm, 30 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2a44")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, n - 3), 0.4, colors.HexColor("#cccccc")),
        ("FONTNAME", (2, n - 1), (-1, n - 1), "Helvetica-Bold"),
        ("LINEABOVE", (2, n - 1), (-1, n - 1), 0.8, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story += [t, Spacer(1, 5 * mm), Paragraph("<b>TVA non applicable, art. 293 B du CGI</b>", body)]

    if not is_credit:
        pay = f"Facture acquittée le {fmt_d(doc['date_paiement'])}"
        if doc.get("moyen_paiement"):
            pay += f" — {doc['moyen_paiement']}"
        story.append(Paragraph(pay, body))
    mentions = []
    if c["pro"]:
        mentions += [
            "Pénalités de retard : 3 fois le taux d'intérêt légal.",
            "Indemnité forfaitaire pour frais de recouvrement : 40 €.",
            "Pas d'escompte pour paiement anticipé.",
        ]
    if cfg.get("mentions_supplementaires"):
        mentions += [escape(m) for m in cfg["mentions_supplementaires"]]
    if mentions:
        story += [Spacer(1, 4 * mm), Paragraph("<br/>".join(mentions), small)]

    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=16 * mm, bottomMargin=16 * mm,
                      title=f"{doc['numero']}", author=f"{v['nom']} EI").build(story)


# ---------- traitement ----------

def order_lines(entry, head, warnings, name):
    lines = []
    for li in entry["lines"]:
        if li["qty"] <= 0:
            continue
        label = escape(li["name"] + (f" (réf. {li['sku']})" if li["sku"] else ""))
        lines.append({"designation": label, "qte": li["qty"], "pu": li["price"], "total": li["price"] * li["qty"]})
    shipping = money(head.get("Shipping"))
    if shipping:
        method = (head.get("Shipping Method") or "").strip()
        lines.append({"designation": escape("Frais de livraison" + (f" — {method}" if method else "")),
                      "qte": 1, "pu": shipping, "total": shipping})
    discount = money(head.get("Discount Amount"))
    if discount:
        code = (head.get("Discount Code") or "").strip()
        lines.append({"designation": escape("Remise" + (f" ({code})" if code else "")),
                      "qte": 1, "pu": -discount, "total": -discount})
    total = money(head.get("Total"))
    computed = sum((l["total"] for l in lines), ZERO)
    if total and abs(computed - total) > CENT:
        warnings.append(f"{name} : lignes ({computed}) ≠ total Shopify ({total}). "
                        "Total Shopify retenu : vérifiez la facture.")
        lines.append({"designation": "Ajustement (écart avec le total Shopify)", "qte": 1,
                      "pu": total - computed, "total": total - computed})
    return lines, (total or computed)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path, help="export CSV des commandes Shopify")
    ap.add_argument("--config", type=Path, required=True, help="fichier vendeur.json")
    ap.add_argument("--sortie", type=Path, default=Path("factures"), help="dossier de sortie")
    ap.add_argument("--declencheur", choices=["paiement", "expedition"], default="paiement",
                    help="facturer au paiement (défaut) ou à l'expédition")
    ap.add_argument("--simulation", action="store_true", help="n'écrit rien, affiche ce qui serait fait")
    args = ap.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    v = cfg.get("vendeur", {})
    for k in ("nom", "adresse", "siren"):
        if not v.get(k) or "À COMPLÉTER" in str(v.get(k)):
            sys.exit(f"vendeur.json : le champ '{k}' est à compléter.")
    if not cfg.get("franchise_tva", True):
        sys.exit("Ce script ne gère que la franchise en base de TVA (art. 293 B). "
                 "Pour une boutique assujettie à la TVA, utilisez un logiciel de facturation.")

    out = args.sortie
    reg_path = out / "registre.json"
    reg = load_registry(reg_path)
    orders = read_orders(args.csv)
    warnings, created = [], []

    # 1) factures, dans l'ordre chronologique des paiements
    pending = []
    for name, entry in orders.items():
        head = entry["head"]
        if name in reg["commandes"]:
            continue
        status = (head.get("Financial Status") or "").strip().lower()
        paid_at = parse_dt(head.get("Paid at"))
        if status not in PAID_STATUSES or not paid_at:
            continue
        if (head.get("Cancelled at") or "").strip() and status == "refunded":
            continue  # annulée et remboursée avant facturation : aucun numéro consommé
        event = paid_at
        if args.declencheur == "expedition":
            event = parse_dt(head.get("Fulfilled at"))
            if not event:
                continue
        if money(head.get("Taxes")):
            warnings.append(f"{name} : Shopify a calculé de la TVA alors que vous êtes en franchise. "
                            "Désactivez les taxes dans Shopify (Paramètres > Taxes et droits).")
        pending.append((event, name, entry, paid_at))
    pending.sort(key=lambda x: (x[0].replace(tzinfo=None), x[1]))

    for event, name, entry, paid_at in pending:
        head = entry["head"]
        lines, total = order_lines(entry, head, warnings, name)
        d = issue_date(reg)
        num = next_number(reg, "F", d.year)
        client = client_of(head)
        if client["pro"]:
            warnings.append(f"{num} ({name}) : client professionnel — ajoutez son SIREN sur la facture.")
        doc = {"type": "facture", "numero": num, "date": d, "date_vente": event.date(),
               "date_paiement": paid_at.date(), "commande": name, "client": client,
               "lignes": lines, "total": total,
               "moyen_paiement": (head.get("Payment Method") or "").strip()}
        reg["commandes"][name] = {"facture": num, "date": d.isoformat(), "total": str(total),
                                  "rembourse_avoir": "0.00", "client": client}
        created.append(doc)

    # 2) avoirs pour les remboursements (après les factures, pour garder l'ordre des dates)
    for name, entry in orders.items():
        info = reg["commandes"].get(name)
        if not info:
            continue
        refunded = money(entry["head"].get("Refunded Amount"))
        already = Decimal(info["rembourse_avoir"])
        delta = (refunded - already).quantize(CENT)
        if delta <= 0:
            continue
        d = issue_date(reg)
        num = next_number(reg, "AV", d.year)
        doc = {"type": "avoir", "numero": num, "date": d, "commande": name,
               "client": info["client"], "facture_origine": info["facture"],
               "date_facture_origine": date.fromisoformat(info["date"]),
               "lignes": [{"designation": f"Remboursement sur la facture {info['facture']}",
                           "qte": 1, "pu": -delta, "total": -delta}],
               "total": -delta}
        info["rembourse_avoir"] = str(already + delta)
        created.append(doc)

    if not created:
        print("Rien de nouveau à facturer.")
        for w in warnings:
            print("⚠️ ", w)
        return
    for doc in created:
        print(f"{doc['numero']}  {fmt_d(doc['date'])}  {doc['commande']:<8} {fmt_eur(doc['total']):>12}  {doc['client']['nom']}")
    for w in warnings:
        print("⚠️ ", w)

    if args.simulation:
        print("\nSimulation : aucun fichier écrit, registre inchangé.")
        return

    (out / "pdf").mkdir(parents=True, exist_ok=True)
    for doc in created:
        build_pdf(out / "pdf" / f"{doc['numero']}.pdf", cfg, doc)
        reg["documents"].append({"numero": doc["numero"], "type": doc["type"], "date": doc["date"].isoformat(),
                                 "date_encaissement": (doc.get("date_paiement") or doc["date"]).isoformat(),
                                 "commande": doc["commande"], "client": doc["client"]["nom"],
                                 "montant": str(doc["total"])})

    reg_tmp = reg_path.with_suffix(".tmp")
    reg_tmp.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    reg_tmp.replace(reg_path)

    # journal des ventes + ventes par jour (utile pour la déclaration URSSAF)
    with open(out / "journal_ventes.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Numéro", "Type", "Date d'émission", "Date d'encaissement", "Commande Shopify", "Client", "Montant (€)"])
        for d in reg["documents"]:
            w.writerow([d["numero"], d["type"], d["date"], d.get("date_encaissement", d["date"]), d["commande"],
                        d["client"], d["montant"].replace(".", ",")])
    per_day = defaultdict(lambda: [ZERO, 0])
    for d in reg["documents"]:
        day = d.get("date_encaissement", d["date"])
        per_day[day][0] += Decimal(d["montant"])
        per_day[day][1] += 1
    with open(out / "ventes_par_jour.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Date d'encaissement", "Nombre de pièces", "Total encaissé net (€)"])
        for day in sorted(per_day):
            w.writerow([day, per_day[day][1], str(per_day[day][0]).replace(".", ",")])

    print(f"\n{len(created)} pièce(s) créée(s) dans {out / 'pdf'}. Registre : {reg_path}")
    print("Gardez registre.json : c'est lui qui garantit la numérotation continue.")


if __name__ == "__main__":
    main()
