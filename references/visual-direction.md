# Visual direction that feels made for the product

This is a compact checklist, not a single house style. The page should look like it was designed for this specific product.

## Direction

1. Write 3–5 adjectives from the product's actual world. Choose one dominant atmosphere and one accent.
2. Pick a typographic system you can explain: display + body + optional mono for technical labels. Use system fonts or self-hosted fonts with clear licenses.
3. Choose one distinctive visual device. Examples: glass panels, editorial rules, playful geometric shapes, a product screenshot treated like an exhibit, a single accent illustration. One strong device beats ten weak effects.
4. Deliberately leave space. Do not fill every fold with cards.
5. Design the primary button first; it should be the most obvious next step at both 390 px and 1440 px.

Avoid generic patterns unless they serve the content: purple gradient, floating glassmorphism blobs, three feature cards with generic line icons, “trusted by” logo cloud, and an emoji hero. These are not forbidden; unexplained defaults are the problem.

## Layout and responsiveness

- Contain the main content around 1100–1200 px on desktop; use 16–24 px side padding on mobile.
- Use `clamp()` for type and section spacing. Keep body text at a comfortable measure (approximately 45–75 Latin characters or 28–40 CJK characters per line).
- Do not hide important copy on mobile. If a section is too wide, change its layout rather than hiding it.
- Headlines can be large, but test for awkward single-character last lines in CJK.
- Sticky headers must not obscure anchor targets; set `scroll-margin-top` or `scroll-padding-top`.
- Test horizontal overflow at 320 px, 390 px, 820 px, 1024 px, and 1440 px. Long words, decorative absolute elements, shadows, and transforms are common causes.
- Use semantic landmarks (`header`, `nav`, `main`, `footer`), one `h1`, ordered heading levels, and a skip link when navigation is long.
- Never remove outlines without a visible replacement. Respect `prefers-reduced-motion: reduce`.
- Use lazy loading for below-fold images but not the hero. Set width/height or aspect-ratio to prevent layout shift.
- Use descriptive alt text for meaningful images and empty alt for pure decoration. Avoid text baked into images as the only source of important information.

## Hero visual

- Prefer a real screenshot or recording. Frame it: border, radius, shadow, caption. Keep it legible at mobile sizes.
- Do not cover important UI with decorative pills. If labels overlap the screenshot, test the result with the real image at both widths.
- For privacy or third-party brands, make sure the screenshot has permission to be used or use fictional sample data.
- Compress large images. Create an `og-cover.png` at 1200×630 with real visual plus short text, not a full-page screenshot shrunk down.

## Motion

- Motion must explain state or hierarchy. A slow hero glow or a subtle reveal can be enough.
- Use `transform`/`opacity`; respect `prefers-reduced-motion`; never block reading or the CTA.
- No autoplay sound, fake counters, carousel that hides the primary message, or scroll-jacking.

## Finish pass

Look at the page squint-level (thumbnail) and at 200% zoom:

- Is the primary message obvious in the first two seconds?
- Is the CTA easy to spot without hunting?
- Do any elements overlap or clip at desktop, tablet, or mobile?
- Is every claim and number defensible?
- Does the footer identify who is responsible, a contact route, and necessary legal notes?

