---
name: fiche-produit-fr
description: Write complete, conversion-ready product listings in native French for French e-commerce stores (Shopify, TikTok Shop, Instagram/Facebook). Use when the user wants a product page, product description, SEO title, meta description, TikTok Shop listing, social caption or hashtags in French, or wants an existing French listing rewritten or checked against French consumer rules.
---

# Fiche produit FR

Turns raw product info (supplier text, specs, a rough draft, even AliExpress/CJ copy) into a full French listing pack that sounds like a French brand wrote it, not a translation.

## 1. Collect the inputs

Work from what the user gives. Ask in one short message only for what is missing AND blocks a correct listing:

- product name and what it is
- price (and compare-at price if any)
- materials / composition, dimensions, variants (colours, sizes)
- delivery time and origin (dropshipping or local stock)
- target customer and tone: `tu` (young, social-first) or `vous` (classic, premium). Default: `tu` for TikTok-first brands, `vous` otherwise.
- personalised or made-to-order? (changes the legal mention, see §4)

Never invent specs, certifications, materials, reviews, sales figures or stock levels. If a fact is unknown, leave it out or mark it `[À COMPLÉTER]`.

## 2. Produce the pack

Output these sections, in this order, using the exact headings:

### A. Titre produit (Shopify)
- 50–70 characters, main keyword first, benefit or key variant after.
- Pattern: `[Produit] [attribut clé] – [bénéfice ou usage]`
- No ALL CAPS, no emoji, no "meilleur", "n°1", "garanti à vie" unless the user can prove it.

### B. Description Shopify (HTML)
1. Hook (1 bold sentence): the situation or emotion, not the specs.
2. 1–2 sentence pitch: what it is and who it's for.
3. Bullet list (4–6 bullets, one emoji max per bullet) with the concrete specs.
4. "Livraison" block with the real delay.
5. "Entretien" or "Utilisation" block if relevant.
6. Legal / honesty line(s) required by §4.

Use `<p>`, `<strong>`, `<ul><li>`, `<h3>` only. Keep it under ~180 words of body text.

### C. SEO
- `Titre SEO`: ≤ 60 characters, keyword + brand at the end (`| Marque`).
- `Méta-description`: 140–155 characters, includes keyword, price or main benefit, and a soft CTA.
- `URL (handle)`: lowercase, hyphens, no accents, ≤ 5 words.
- `Mots-clés`: 5–8 French search phrases real shoppers type (e.g. "collier initiale femme", "idée cadeau maman").

### D. TikTok Shop
- `Titre`: ≤ 60 characters (TikTok cuts long titles), most searched words first.
- `Points clés`: 3–5 short lines.
- `Description courte`: 2–3 sentences, conversational.

### E. Réseaux sociaux
- 1 TikTok/Reels caption: hook line ≤ 8 words, 1–2 lines of body, CTA. No price if the user says the product isn't on sale yet.
- 1 Instagram/Facebook caption (slightly longer, 3–4 lines).
- 8–12 hashtags: mix of broad French (`#idéecadeau`), niche (`#collierinitiale`) and seasonal ones when relevant (`#noël`, `#saintvalentin`, `#fêtedesmères`).

### F. Checklist avant publication
A short list of what the user still has to verify (photos matching every variant, real delivery delay, `[À COMPLÉTER]` fields, spelling of variant names).

### G. Contrôle anti-copie
Only when the user gave a supplier / manufacturer text as input (see §5). List every passage of the final pack that was kept too close to that text, with its rewritten version, or write "Aucune phrase reprise du texte fournisseur ✅".

## 3. Writing rules (French quality)

- Write natively. Avoid calques from English: "Ce produit est parfait pour…" x3, "Élevez votre style", "Look no further" equivalents.
- Use French typography: space before `: ; ! ?` (non-breaking if HTML allows), `€` after the number with a space (`19,90 €`), decimal comma, `«  »` for quotes.
- Short sentences, concrete benefits, sensory words for jewellery/fashion, situational words for gadgets ("au bureau", "en voyage").
- Keep tone consistent with the `tu` / `vous` choice everywhere, including captions.
- One idea per bullet. No bullet longer than ~15 words.

## 4. French consumer-law guardrails

Add or keep these when they apply. They are not optional decoration:

- **Matières honnêtes**: plated/coated metal must not be sold as gold/silver. Write e.g. "acier inoxydable, revêtement doré (ce n'est pas de l'or massif)".
- **Délai de livraison réel**: state the actual range. Dropshipping from abroad → say "expédié depuis notre entrepôt partenaire" and give the real delay.
- **Produit personnalisé / fabriqué sur mesure**: add the mention that the droit de rétractation does not apply (art. L221-28 du Code de la consommation) and tell the customer to check the spelling.
- **Promotions**: a struck-through price must be a price the item was really sold at (prix de référence). If unsure, don't show a "-50 %".
- **Allégations**: no health, eco ("écologique", "100 % naturel") or safety claims without proof. For chemicals/cosmetics keep the safety precautions.
- **Avis clients**: never write fake reviews or testimonials.

If the user's draft breaks one of these rules, fix it and say what you changed in one line.

## 5. Anti-copy check (supplier text)

The supplier or manufacturer description is often what users paste in, and the same text is used by every other shop selling the product. A listing that repeats it word for word looks identical to competitors and gives a small shop no reason to be chosen.

Before returning the pack, when a supplier / manufacturer text was provided:

1. Compare every section you wrote (A–E) with that source text, including the French translation of an English or Chinese supplier text.
2. Flag any passage that repeats **6 or more consecutive words** of the source (ignoring case and punctuation), or that is a sentence-by-sentence translation of it.
3. Rewrite each flagged passage in your own words, around the customer's situation and the shop's tone. Keep the facts (materials, sizes, delays) exactly the same: only the wording changes.
4. Report the result in section G: the original passage, then the new version.

Short technical facts that cannot be phrased differently (e.g. "acier inoxydable 316L", a size, a model number) are not copying: leave them as they are and do not flag them.

If the user can run code, the same check can be done by comparing 6-word sequences between the two texts.

## 6. Output format

Return everything in one Markdown block per section (A–G) so the user can copy each part. Put the Shopify description in a fenced ```html block. Finish with one line offering variants (another tone, a shorter version, an English version).

See `example.md` for a complete filled example.
