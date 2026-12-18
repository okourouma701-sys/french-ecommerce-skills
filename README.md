# French E-commerce & Freelance Skills

Agent skills (open `SKILL.md` standard) for selling and freelancing in France. They work with any compatible AI agent: Claude Code, Codex CLI, Cursor, Gemini CLI…

Each skill follows French rules and never invents legal facts: missing information becomes a visible `[À COMPLÉTER]`.

| Skill | What it does |
|---|---|
| [`fiche-produit-fr`](fiche-produit-fr/) | French product listings for Shopify & TikTok Shop: title, HTML description, SEO, social captions |
| [`devis-factures-fr`](devis-factures-fr/) | Compliant French quotes and invoices for micro-entrepreneurs and artisans + a script that turns a Shopify orders export into continuously numbered PDF invoices and credit notes |
| [`legendes-tiktok-fr`](legendes-tiktok-fr/) | French TikTok hooks, 15–25 s scripts, captions and hashtags, with ad-law checks |
| [`conformite-boutique-fr`](conformite-boutique-fr/) | Legal audit of a French online shop + ready-to-paste CGV, mentions légales, withdrawal |
| [`sav-ecommerce-fr`](sav-ecommerce-fr/) | French customer-service replies: late or lost parcels, returns, defects, refunds, reviews — consumer law applied |

## Install

Copy a skill folder into your agent's skills directory, for example:

```bash
git clone https://github.com/okourouma701-sys/french-ecommerce-skills.git
cp -r french-ecommerce-skills/devis-factures-fr ~/.claude/skills/
```

Each folder contains a `SKILL.md` and an `example.md` showing a real input and output.

## Also on Agensi

Install them in one click from the Agensi marketplace:

- [French Product Listing Writer for Shopify & TikTok](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-product-listing-writer-for-shopify-tiktok&utm_source=github)
- [French Quote & Invoice Writer (Micro-Entreprise)](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-quote-invoice-writer-micro-entreprise&utm_source=github)
- [French TikTok Hooks, Captions & Scripts That Sell](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-tiktok-hooks-captions-scripts-that-sell&utm_source=github)
- [French Online Shop Legal Audit (CGV, Withdrawal)](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-online-shop-legal-audit-cgv-withdrawal&utm_source=github)
- [French Customer Service Replies for E-commerce (SAV)](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-customer-service-replies-for-e-commerce-sav&utm_source=github)

## Premium skills (on Agensi)

These ones include tested Python scripts and example files. They are sold on Agensi, so their code is not in this repo.

| | Skill | What it does |
|---|---|---|
| <img src="screenshots/unpaid-invoice-reminders.png" width="260"> | [Unpaid Invoice Reminders (EN/FR)](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/unpaid-invoice-reminders-en-fr&utm_source=github) | Reads your invoice spreadsheet, finds overdue invoices and prepares polite reminder emails in 3 steps |
| <img src="screenshots/invoice-checker-2027.png" width="260"> | [French Invoice Checker 2027](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-invoice-checker-2027-factures-conformes&utm_source=github) | Checks French invoices for mandatory mentions and the new 2027 e-invoicing mentions, with a clear report |
| <img src="screenshots/painting-quote.png" width="260"> | [Painting Quote from Measurements](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-painting-quote-measurement-devis-peinture-pdf&utm_source=github) | Turns room measurements into a French painting quote (devis peinture) in PDF |
| <img src="screenshots/bulk-shopify-import.png" width="260"> | [Bulk Product Listings to Shopify CSV](https://www.agensi.io/r/OUSMANEKOUROUMA?to=/skills/french-bulk-product-listings-to-shopify-csv&utm_source=github) | Turns a supplier file into French product listings ready to import into Shopify |

## Disclaimer

The legal skills produce standard templates, not legal advice. Check the official pages (entreprendre.service-public.gouv.fr, economie.gouv.fr) for your situation.

## Author

Ousmane Kourouma — Python automation & e-commerce, France. [Malt profile](https://www.malt.fr/profile/ousmanekourouma)
