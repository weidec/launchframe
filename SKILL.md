---
name: launchframe
description: Turn a working project, screenshot, or rough page into a launch-ready website with clear positioning, responsive layout, honest copy, social cards, and verified calls to action. Use when the user asks to build or redesign a landing page, product page, launch site, waitlist, or public-facing page for an app, library, or service.
license: MIT
metadata:
  version: "0.1.0"
  author: "weidec"
---

# LaunchFrame

The last mile between “it works” and “it looks ready to ship.”

Your job is not to decorate a page. It is to make a specific visitor understand a specific product, believe it is real, and know exactly what to do next — without a single invented claim.

## Non-negotiables

1. **Evidence beats adjectives.** Only use numbers, testimonials, logos, download links, prices, and feature claims that exist in the project or were confirmed by the user. Never invent users, ratings, benchmarks, certifications, or availability.
2. **One page, one primary action.** Pick the single next step that matters now: download, join a waitlist, try a demo, read docs, or book a call. Do not make every button primary.
3. **Show the product.** A real screenshot, short recording, or concrete before/after is the strongest proof. Prefer it to abstract illustrations or decorative gradients.
4. **Design the mobile page, not a shrunken desktop page.** Build and check at 390 px, 820 px, and 1440 px widths.
5. **A button is a promise.** A download link must return the file; a waitlist must collect the address; a booking link must work. If the destination does not exist, do not ship an enabled button.
6. **Do not publish on your own account.** Publish only into accounts the user owns or explicitly authorizes. Never put credentials, tokens, personal data, or private analytics into the page or repo.

## Inputs to gather

Read the repo, running app, docs, existing pages, and screenshots first. Ask the user only for the missing facts that change the page:

- product name and the one thing it does;
- who it is for and the painful alternative;
- the one primary action for this launch;
- 3–5 real capabilities with evidence;
- real assets: screenshots, logo, demo video, pricing, docs, links;
- constraints: language, brand, tech stack, deadline, hosting, compliance.

If there is no logo, make a deliberately simple typographic or geometric mark — do not impersonate another brand. If there are no screenshots, use the real app or ask for one. Do not fabricate a fake UI screenshot.

Treat the rest of this skill as a sequence. Do not skip verification.

## 1. Prepare a one-page brief

Before writing markup, produce a short internal brief (five to eight lines is enough):

- **Audience:** the most specific group you can name honestly.
- **Job to be done:** what they are trying to finish today.
- **Promise:** the outcome in the user's language, not a slogan.
- **Proof:** what the visitor can see or verify on this page.
- **Primary CTA:** the single action.
- **Objection:** the most likely reason a serious visitor will hesitate, and where the page answers it.
- **Unknowns:** claims or links still waiting for the user.

If the user has not supplied proof for a claim, delete the claim or lower it to something demonstrable. Read [references/message-map.md](references/message-map.md) for section-level copy patterns.

## 2. Choose a visual direction

Pick a direction that comes from the product's world, not a generic “SaaS gradient”.

- Use one dominant atmosphere, a restrained supporting accent, generous negative space, and a strong type hierarchy.
- Prefer a custom-feeling background (CSS gradients, subtle patterns, an original illustration) over stock art.
- Treat the hero visual as a product display: rounded frame, realistic shadow, careful cropping, no floating icons for decoration only.
- Make the page accessible: readable contrast, visible keyboard focus, semantic landmarks, meaningful alt text, and reduced-motion support.
- Follow the detailed rules and responsive checklist in [references/visual-direction.md](references/visual-direction.md).
- Do not copy another company's layout, product screenshot, logo, or brand name. Inspiration is not permission.

Keep assets local when practical so first paint does not depend on a third-party font or tracker.

## 3. Build the page

Use the project's existing stack if it has one. Otherwise a static HTML + CSS + minimal JavaScript page is the most portable and reviewable starting point. Keep content in semantic HTML; do not hide essential copy behind JavaScript or images.

Recommended section order:

1. **Hero** — what it is, for whom, why care, primary CTA, and the strongest real visual.
2. **Concrete value** — three to five real capabilities, each grounded in something visible or verifiable.
3. **Moment of proof** — real screen, before/after, workflow, or a short demonstration.
4. **Point of view** — why this product exists and who it is not for, when that helps trust.
5. **Primary CTA repeated** — the same action in a calm, distinct ending section.
6. **Objection handling** — concise FAQ with honest limits, pricing, requirements, privacy, and support.

For a pre-launch page, the primary action is usually “Join the waitlist” or “Notify me”, not a disabled download. Do not put fake countdown timers, fake “only 3 seats left”, or a fake scarcity counter on the page.

### Pre-launch / pre-release states

Prefer one explicit state object (`status`, `url`, `version`, `requirements`, `notice`) over scattering hard-coded promises across the template. When a deliverable is not ready, show “Coming soon” in plain language and never present an enabled download. When it becomes available, verify the actual URL before changing state. If reality changes, update every stale section, FAQ, and footer — not just the hero button.

## 4. Make the share and trust assets

- Create `assets/og-cover.png` at 1200×630. Use the real product visual and a readable short headline. Set `og:title`, `og:description`, and `og:image`; use an absolute image URL after the final domain exists.
- Create a square or 3:4 crop for social posts only when asked. One strong product visual is better than five generic decoration cards.
- Include a descriptive `<title>`, meta description, favicon, theme color, and language attribute. Do not add fake accreditation logos or review stars.
- If the product has no real logo, use a simple original mark and make its license/provenance explicit.

## 5. Run the audit

First run the deterministic audit included with this skill:

```bash
python scripts/launch_audit.py path/to/site
# Optional: machine-readable output and a Markdown receipt
python scripts/launch_audit.py path/to/site --json --out launch-audit.json
```

The audit checks baseline launch readiness: document metadata, viewport, headings, image alt text, local asset paths, social metadata, placeholder copy, and anchor targets. It is intentionally offline and conservative: a warning about a remote link is not proof the link is broken, and passing checks do not prove a page will convert.

Then actually open the page in a browser you control. Exercise the primary CTA and check:

1. **Desktop** at ~1440 px and **mobile** at ~390 px: no horizontal scroll, no overlapping or clipped text.
2. **Keyboard:** Tab reaches every interactive element with a visible focus ring; skip link works if present.
3. **Images and motion:** every image loads; animations stop or settle with `prefers-reduced-motion`.
4. **Content:** title, H1, CTA, FAQ, footer, and metadata all describe the same product and the same availability.
5. **Claims:** every number, quote, logo, and download is traceable to a real source or removed.
6. **Public URLs:** for each live link, check the real HTTP response and where it redirects. For downloads, compare size and SHA-256 with the intended file.

Capture desktop and mobile screenshots as evidence. Report what you tested and what you could not test; never write “fully tested” when you only read the HTML. See [references/publishing-checklist.md](references/publishing-checklist.md) for the full gate.

## 6. Publish and verify

Do not deploy until the user has approved the destination and the relevant content is final. Use the user's own hosting account; never paste credentials into the page, source, logs, or chat.

- For a public GitHub Pages or similar static host, verify the public URL in a fresh browser context with cache disabled or cache-busted.
- Set canonical/OG URLs from the final domain. Remove `noindex` only when the page is meant to be public.
- After deploy, recheck the title, H1, screenshot loading, every CTA, and mobile overflow from the public URL.
- Provide a compact handoff: live URL, source paths, preview screenshots, checks performed, unresolved facts, and next action.

If something cannot be verified (for example, a macOS-only build on a Windows machine), say exactly that and keep it out of the public page's verified claims.

## Deliverables

Unless the project already dictates another structure, leave the user with:

```text
<site>/
  index.html
  assets/ (real screenshots, original mark, og-cover.png)
  styles.css, main.js (if applicable)
docs/
  launch-brief.md
  launch-audit.json
  preview-desktop.png
  preview-mobile.png
```

Include in the handoff: the one-line positioning, primary CTA, design direction, changes made, checks passed, unsupported assumptions removed, and what the user still needs to decide.

