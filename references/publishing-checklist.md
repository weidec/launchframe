# LaunchFrame publishing gate

Use this before and after putting a page on a public URL. Passing this checklist is evidence; it is not a substitute for judgment.

## Content truth

- [ ] Product name, one-line description, H1, and metadata tell one consistent story.
- [ ] Every feature is implemented or explicitly labelled planned.
- [ ] Every number, quote, logo, badge, and rating is real, verifiable, and permitted.
- [ ] No placeholder copy (`Lorem ipsum`, “your product”, “TODO”, fake links).
- [ ] Pricing, trial, requirements, and regional limits are accurate.
- [ ] The primary CTA works in a real browser. It does what its label says.
- [ ] Claims about privacy, telemetry, signatures, notarization, or security match the actual artifact.

## Technical preflight

- [ ] `python scripts/launch_audit.py <site>` reports no failures. Review every warning.
- [ ] Open the real page at 1440 px and 390 px; check at least one intermediate width.
- [ ] No horizontal overflow, clipped text, overlapping elements, or unusable navigation.
- [ ] All images load; hero has dimensions/aspect-ratio; below-fold images lazy-load.
- [ ] Keyboard-only navigation reaches every control with visible focus.
- [ ] `prefers-reduced-motion` disables nonessential motion.
- [ ] The page does not depend on fonts, analytics, or third-party scripts that may block or leak data.
- [ ] Check `title`, meta description, `og:title`, `og:description`, `og:image`, favicon, language, viewport.

## Before public launch

- [ ] Hosting account belongs to the user and they authorized publishing.
- [ ] The page is reachable from a fresh browser context; not just `localhost`.
- [ ] HTTPS works. Custom domain is connected (if promised).
- [ ] `robots.txt` and `meta robots` match the desired indexing state. Do not remove `noindex` until launch is intended.
- [ ] `og:image` is an absolute URL on the final domain and returns HTTP 200 image/png.
- [ ] Download links return the intended artifact; record size and SHA-256 for binary files.
- [ ] Redirects lead to the advertised destination.
- [ ] Privacy/terms/contact are present or there is a truthful reason they are not needed yet.
- [ ] No secrets appear in source, HTML, JS, sourcemaps, images metadata, or the repo.
- [ ] The page still reads correctly with JavaScript disabled for essential content.

## After deployment

1. Open the public URL in a fresh private window with a cache-busting query if needed.
2. Re-run the page checks against the public URL, not only local files.
3. Click each CTA. For downloads, fetch the file and compare its length and hash to the release artifact.
4. Recheck the share card metadata; if possible, preview the URL in the place it will be shared.
5. Write a short receipt: what was verified, how, what remains unverified, and anything not yet signed/notarized or available.
6. If the page is still a staging preview, keep that explicit in the handoff even if the public page itself is a polished launch.

## Stop conditions

Do not call the page launched if:

- the only check was reading the HTML;
- the CTA is enabled but has no real destination;
- you are relying on a screenshot that shows features the product does not have;
- the hosting account is not the user's or you cannot verify the public URL;
- a macOS app is claimed to be signed or notarized without verifying it on macOS;
- you included private data or credentials in the repo or page.

Report those as open items instead of hiding them.

