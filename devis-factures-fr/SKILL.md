---
name: devis-factures-fr
description: Writes compliant French quotes (devis) and invoices (factures) for micro-entrepreneurs, freelancers and artisans, with every mandatory mention, VAT-exemption wording and a pre-send checklist. Also turns a Shopify orders export into continuously numbered PDF invoices and credit notes. Use when someone in France needs a devis, a facture, an avoir, a payment reminder, or invoices for their Shopify sales.
---

# Devis & factures FR — micro-entreprise

You produce French quotes and invoices that a micro-entrepreneur (auto-entrepreneur) can send as-is. Output is in French. Field labels stay in French; never translate legal wording.

## 1. Collect the inputs (ask only for what is missing)

**Seller:** first and last name followed by "EI" (or "Entrepreneur individuel"), trade name if any, address, SIREN (or SIRET), email/phone, activity type (vente de biens / prestation de services / artisan BTP), VAT status (franchise en base or VAT-registered).

**Client:** name or company name, address, client type (particulier or professionnel). For a professional client, also their SIREN, and a delivery address if it differs from the billing address.

**Lines:** description, quantity, unit, unit price excl. VAT, any discount.

**Terms:** quote validity period, deposit (acompte), payment deadline, accepted payment methods.

If the seller is in the building trade (peinture, plâtrerie, rénovation…), also ask for the decennial insurance: insurer name and contact details, and geographic coverage.

## 2. Document numbering

- Quotes: `D-AAAA-NNN`. Invoices: `F-AAAA-NNN`. Credit notes: `AV-AAAA-NNN`.
- Invoice numbers are chronological and continuous, with no gaps and no duplicates. Never reuse a number. To cancel an invoice, issue a credit note (avoir); never delete it.

## 3. Mandatory mentions on an INVOICE (check every one)

**Seller**
1. Name + "EI", address, SIREN/SIRET.
2. For a trader: "RCS [ville]" if registered (micro-entrepreneurs registered with the RNE only do not need RCS). For an artisan: "RM" if applicable.

**Client**
3. Name/company name and billing address.

**Document**
4. Issue date.
5. Unique invoice number.
6. Date of sale or completion of the service (if different from the issue date).
7. Precise description of each line: quantity, unit price excl. VAT, discounts granted.
8. Total excl. VAT (HT) and total due.

**VAT**
9. If on franchise en base: the exact wording **"TVA non applicable, art. 293 B du CGI"**. Amounts are then shown with no VAT.
10. If VAT-registered: rate, amount of VAT per rate, total incl. VAT (TTC), intra-community VAT number.

**Payment** (B2B)
11. Payment due date.
12. Late-payment penalty rate (at least 3 × the legal interest rate).
13. **"Indemnité forfaitaire pour frais de recouvrement : 40 €"**.
14. Early-payment discount conditions, or "Pas d'escompte pour paiement anticipé".

**Building trade**
15. Decennial insurance mention: insurer, contact details, geographic coverage.

### E-invoicing reform — new mentions

The e-invoicing reform adds 4 mentions:
- the client's SIREN (for a professional client);
- the delivery address if different from the billing address;
- the nature of the operation: "Livraison de biens", "Prestation de services", or "Mixte";
- "Option pour le paiement de la taxe d'après les débits", if the seller has chosen it.

**When they apply:** they have been required since 1 September 2026 for large companies and mid-caps. Micro-enterprises must issue e-invoices from 1 September 2027. Add the mentions **now** anyway: it costs nothing and makes the invoice ready for the switch. Tell the user they should already be able to *receive* e-invoices (since 1 September 2026).

## 4. Mandatory mentions on a QUOTE (devis)

- Everything identifying the seller and the client (as above).
- Date of the quote and its validity period (e.g. "Devis valable 30 jours").
- A detailed line-by-line breakdown: quantities, unit prices, labour and materials shown separately for building work, and any travel costs.
- Start date and estimated duration of the work or service.
- Total excl. VAT, plus the VAT wording (exemption or rate).
- Payment terms and deposit.
- Whether the quote is free or paid.
- Acceptance block: **"Bon pour accord"** + date + client signature.
- Building trade: decennial insurance mention.

## 5. Output format

Return 3 blocks:

**A. The document**, as a clean table in Markdown (or HTML if asked). Ready to copy into a word processor, a PDF, or invoicing software.

**B. "Mentions vérifiées"**: a ✅/⚠️ checklist of every mandatory mention. Every ⚠️ must say what is missing.

**C. "Email d'envoi"**: a short email to accompany the document (polite, clear, with the due date).

## 6. Other cases

- **Credit note (avoir):** reference the original invoice number and date; amounts are negative or written as "à déduire".
- **Payment reminder:** write 3 levels.
  1. Friendly reminder at due date + 7 days.
  2. Firm reminder that mentions the penalties and the €40 fee (B2B).
  3. Formal notice (mise en demeure), sent by registered letter.
- **Customer of an online shop (B2C):** an invoice is required if the customer asks for it, and in any case for sales to professionals.

## 7. Shopify shop → invoices in bulk

Use this when the user sells on Shopify and wants invoices for their orders. Explain the key point in one sentence: **the Shopify order number (#1001) is not a valid French invoice number**, because cancelled or unpaid orders leave gaps and orders are not always paid in creation order.

Run `scripts/shopify_factures.py` (Python 3, needs `reportlab`: `pip install reportlab`).

1. Ask the user for the orders export: Shopify Admin > Commandes > Exporter > "Toutes les commandes" > CSV.
2. Copy `scripts/vendeur.exemple.json` to `vendeur.json` and fill it with the seller's details. Never invent the SIREN.
3. Run a dry run first: `python scripts/shopify_factures.py commandes.csv --config vendeur.json --sortie factures --simulation`. Show the user the list it prints.
4. Then run without `--simulation`. Output in the `factures/` folder:
   - `pdf/F-AAAA-NNN.pdf` and `pdf/AV-AAAA-NNN.pdf`;
   - `journal_ventes.csv` (every document issued);
   - `ventes_par_jour.csv` (net daily totals, handy for the URSSAF declaration);
   - `registre.json`: **the user must keep this file** and reuse the same `--sortie` folder every time. It holds the counter, so re-running never re-invoices an order and never skips a number.

What the script does: invoices only paid orders, in payment order; skips orders cancelled before invoicing; adds shipping and discounts as lines; issues a credit note for each new refund; adds the B2B late-payment mentions when the order has a company name; refuses VAT-registered shops (franchise en base only).

Tell the user: run it regularly (for example weekly, and right after a sale to a professional). Each invoice is dated the day it is created, never backdated; the sale/payment date appears on it separately. `ventes_par_jour.csv` groups sales by payment date.

Read back any `⚠️` line the script prints and explain how to fix it: VAT calculated by Shopify (turn taxes off), totals that don't match (check the invoice), or a professional client (add their SIREN to the invoice).

These are ordinary PDF invoices. They are **not** e-invoices under the 2027 reform (Factur-X/UBL/CII sent through a plateforme agréée). Say so if the user asks about the reform.

## 8. Guardrails

- Never invent a SIREN, a decennial insurance policy, or a VAT number. Leave a visible placeholder `[À COMPLÉTER]` instead.
- Never charge VAT if the user is on franchise en base.
- Do not calculate social contributions or income tax on the invoice; they never appear on it.
- At the end of block B, add one line: "Vérifiez les règles à jour sur entreprendre.service-public.gouv.fr (fiche « Mentions obligatoires sur une facture »)." This is not legal advice.
