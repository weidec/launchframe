#!/usr/bin/env python3
"""LaunchFrame static launch-page audit.

A conservative, offline preflight for static launch pages. It is intentionally
not a lighthouse replacement: it checks the things an AI coding agent most often
forgets before saying "the page is ready".
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

VERSION = "0.1.0"
SKIP_TEXT_TAGS = {"script", "style", "template", "noscript"}
PLACEHOLDER_TITLE = re.compile(
    r"^(untitled|my site|my website|my app|app|home|homepage|document|react app|vite app|next app|index)$",
    re.IGNORECASE,
)
PLACEHOLDER_TEXT = [
    (re.compile(r"lorem ipsum", re.IGNORECASE), "Lorem ipsum"),
    (re.compile(r"\bTODO\b|\bTBD\b"), "TODO/TBD"),
    (re.compile(r"insert\s+.+?\s+here", re.IGNORECASE), "insert … here"),
    (re.compile(r"your\s+(?:company|product|brand|site)(?:\s+name)?\s+here", re.IGNORECASE), "your company/product here"),
    (re.compile(r"click\s+here\s+to\s+edit", re.IGNORECASE), "click here to edit"),
]
CTA_WORDS = re.compile(
    r"(download|install|get started|start free|try|buy|pre-?order|join|waitlist|book|shop|contact|github|read|watch|learn more|subscribe|sign up|reserve|notify|下载|安装|开始|立即|免费|购买|预约|加入|注册|了解|查看|试用|体验)",
    re.IGNORECASE,
)


@dataclass
class Finding:
    rule: str
    level: str  # pass | warn | fail
    message: str
    detail: str = ""


class AuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang: str | None = None
        self.metas: dict[str, str] = {}
        self.ids: set[str] = set()
        self.images: list[dict[str, str | None]] = []
        self.links: list[dict[str, str]] = []
        self.assets: list[dict[str, str]] = []
        self.h1s: list[str] = []
        self._title_parts: list[str] = []
        self._h1_parts: list[str] | None = None
        self._link: dict[str, str] | None = None
        self._skip_depth = 0
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        values = {key.lower(): (value or "") for key, value in attrs}
        if "id" in values:
            self.ids.add(values["id"])
        if tag == "html" and values.get("lang"):
            self.lang = values["lang"]
        elif tag == "meta":
            key = (values.get("name") or values.get("property") or "").lower()
            if key:
                self.metas[key] = values.get("content", "")
        elif tag == "title":
            self._skip_depth += 1  # capture title separately; keep it out of body copy
        elif tag == "h1" and not self._skip_depth:
            self._h1_parts = []
        elif tag == "a" and not self._skip_depth:
            self._link = {"href": values.get("href", "").strip(), "text": "", "aria": values.get("aria-label", "").strip()}
            self.links.append(self._link)
        elif tag == "img":
            self.images.append({"src": values.get("src", "").strip(), "alt": values.get("alt"), "aria": values.get("aria-label", "").strip()})
        elif tag == "link" and "stylesheet" in values.get("rel", "").lower().split() and values.get("href"):
            self.assets.append({"kind": "stylesheet", "ref": values["href"].strip()})
        elif tag == "script" and values.get("src"):
            self.assets.append({"kind": "script", "ref": values["src"].strip()})
        if tag in SKIP_TEXT_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._skip_depth = max(0, self._skip_depth - 1)
        elif tag in SKIP_TEXT_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
        if tag == "h1" and self._h1_parts is not None:
            self.h1s.append(normalize_space("".join(self._h1_parts)))
            self._h1_parts = None
        elif tag == "a" and self._link is not None:
            self._link["text"] = normalize_space(self._link["text"])
            self._link = None

    def handle_data(self, data: str) -> None:
        if self._skip_depth and not self._title_parts and not self._h1_parts:
            # `<title>` is the only skipped element we still need text from.
            pass
        if self._title_parts or getattr(self, "_in_title_seen", False):
            pass
        if self._h1_parts is not None:
            self._h1_parts.append(data)
        if self._link is not None:
            self._link["text"] += data
        if not self._skip_depth:
            self.text_parts.append(data)

    @property
    def title(self) -> str:
        return normalize_space("".join(self._title_parts))


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


class TextPreservingParser(AuditParser):
    """The stdlib parser needs explicit handling for title text (skipped in body)."""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        was_title = getattr(self, "_in_title", False)
        super().handle_starttag(tag, attrs)
        if tag == "title":
            self._in_title = True
            self._skip_depth = max(0, self._skip_depth - 1)  # title text is wanted; don't skip it
        elif was_title and tag != "title":
            self._in_title = False

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False
            return
        super().handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if getattr(self, "_in_title", False):
            self._title_parts.append(data)
            return
        super().handle_data(data)


class LaunchAuditor:
    def __init__(self, target: Path) -> None:
        self.target = target
        self.site_root = target.parent if target.is_file() else target
        self.base_dir = self.site_root
        self.findings: list[Finding] = []
        self.parser: AuditParser | None = None

    def add(self, rule: str, level: str, message: str, detail: str = "") -> None:
        self.findings.append(Finding(rule, level, message, detail))

    def ok(self, rule: str, message: str, detail: str = "") -> None:
        self.add(rule, "pass", message, detail)

    def local_path(self, ref: str) -> tuple[Path | None, str]:
        """Return a local file path for a reference; ('', reason) for remote/non-file references."""
        parsed = urlsplit(ref)
        if parsed.scheme in {"http", "https", "data", "mailto", "tel", "javascript", "blob"} or parsed.netloc:
            return None, "remote"
        raw_path = unquote(parsed.path)
        if not raw_path:
            return None, "empty"
        candidate = (self.site_root / raw_path.lstrip("/\\")).resolve() if raw_path.startswith(("/", "\\")) else (self.base_dir / raw_path).resolve()
        try:
            candidate.relative_to(self.site_root.resolve())
        except ValueError:
            return candidate, "outside"
        return candidate, "local"

    def check_ref(self, rule: str, ref: str, what: str) -> None:
        if not ref:
            self.add(rule, "fail", f"{what} has no path", ref)
            return
        path, kind = self.local_path(ref)
        if kind == "remote":
            return
        if kind == "empty":
            self.add(rule, "fail", f"{what} has an empty path")
            return
        if kind == "outside":
            self.add(rule, "fail", f"{what} points outside the site root: {ref}", ref)
            return
        if not path or not path.exists():
            self.add(rule, "fail", f"{what} is missing: {ref}", ref)

    def run(self) -> list[Finding]:
        self.findings = []
        if not self.target.exists():
            self.add("target", "fail", f"site not found: {self.target}")
            return self.findings
        html_file = self.target / "index.html" if self.target.is_dir() else self.target
        if not html_file.exists():
            self.add("entry", "fail", f"no index.html at {self.target}")
            return self.findings
        raw = html_file.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            self.add("encoding", "fail", "index.html is not valid UTF-8")
            text = raw.decode("utf-8", errors="replace")
        if len(raw) > 1_000_000:
            self.add("html-size", "warn", "HTML is larger than 1 MB; move inline CSS/JS/images to files", f"{len(raw)} bytes")
        parser = TextPreservingParser()
        try:
            parser.feed(text)
            parser.close()
        except Exception as exc:  # malformed HTML can throw from the stdlib parser
            self.add("parse", "fail", f"could not parse HTML: {exc}")
            return self.findings
        self.parser = parser
        self._check_document(parser, raw, html_file)
        self._check_media_and_assets(parser)
        self._check_links(parser)
        return self.findings

    def _check_document(self, parser: AuditParser, raw: bytes, html_file: Path) -> None:
        title = parser.title.strip()
        if not title:
            self.add("title", "fail", "missing <title>")
        elif PLACEHOLDER_TITLE.match(title):
            self.add("title", "fail", "title is still a placeholder", title)
        else:
            self.ok("title", "document title is set", title)
            if len(title) > 75:
                self.add("title-length", "warn", "title is longer than 75 characters and may be truncated in search results", f"{len(title)} chars")
            elif len(title) < 15:
                self.add("title-length", "warn", "title is very short; consider including the product category", f"{len(title)} chars")

        desc = parser.metas.get("description", "").strip()
        if not desc:
            self.add("description", "fail", "missing <meta name=description>")
        else:
            self.ok("description", "meta description is set")
            if len(desc) < 50 or len(desc) > 170:
                self.add("description-length", "warn", "meta description is outside the usual 50–170 character range", f"{len(desc)} chars")

        if not parser.lang:
            self.add("lang", "warn", "html element has no lang attribute")
        else:
            self.ok("lang", "document language is declared", parser.lang)

        viewport = parser.metas.get("viewport", "")
        if not viewport:
            self.add("viewport", "fail", "missing viewport meta")
        elif "width=device-width" not in viewport.replace(" ", ""):
            self.add("viewport", "fail", "viewport should include width=device-width", viewport)
        else:
            self.ok("viewport", "viewport is responsive", viewport)

        if len(parser.h1s) == 0:
            self.add("h1", "fail", "no <h1> found")
        elif len(parser.h1s) > 1:
            self.add("h1", "fail", "more than one <h1> found", f"{len(parser.h1s)} headings")
        elif not parser.h1s[0]:
            self.add("h1", "fail", "the <h1> is empty")
        else:
            self.ok("h1", "one clear H1 is present", parser.h1s[0])
            if PLACEHOLDER_TITLE.match(parser.h1s[0]):
                self.add("h1-placeholder", "fail", "H1 looks like placeholder copy", parser.h1s[0])

        og_missing = [key for key in ("og:title", "og:description", "og:image") if not parser.metas.get(key, "").strip()]
        if og_missing:
            self.add("open-graph", "warn", "Open Graph metadata is incomplete: " + ", ".join(og_missing))
        else:
            self.ok("open-graph", "Open Graph title, description and image are present")
            og_image = parser.metas.get("og:image", "").strip()
            path, kind = self.local_path(og_image)
            if kind in {"local", "outside"}:
                if path and path.exists():
                    if path.suffix.lower() == ".png":
                        dims = png_size(path)
                        if dims and dims != (1200, 630):
                            self.add("og-image-size", "warn", "og:image PNG is not 1200×630", f"{dims[0]}×{dims[1]}")
                else:
                    self.add("og-image", "fail", "og:image points to a missing local file", og_image)
        if not parser.metas.get("twitter:card"):
            self.add("twitter-card", "warn", "twitter:card is missing; social previews may be inconsistent")

        visible = normalize_space(" ".join(parser.text_parts))
        for pattern, label in PLACEHOLDER_TEXT:
            match = pattern.search(visible)
            if match:
                self.add("placeholder-copy", "fail", f"placeholder copy found in visible text: {label}", visible[max(0, match.start() - 32):match.end() + 48])

        # A useful CTA is an anchor with a real non-hash destination and a verb-like label.
        candidates = [link for link in parser.links if link["href"] and link["href"] != "#" and link["href"].strip().lower() not in {"javascript:void(0)", "javascript:;"}]
        cta = [link for link in candidates if CTA_WORDS.search(link["text"] + " " + link["aria"])]
        if cta:
            self.ok("primary-action", "a recognizable action link is present", f"{len(cta)} candidate(s)")
        elif candidates:
            self.add("primary-action", "warn", "links exist, but none read like a clear action; review the primary CTA")
        else:
            self.add("primary-action", "fail", "no working action link is present")
        if any(link["href"].strip() == "#" for link in parser.links):
            self.add("empty-anchor", "warn", "one or more links use href='#'; links must lead somewhere")
        if not re.search(rb"<link[^>]+rel=[\"']?icon", raw, flags=re.IGNORECASE):
            self.add("favicon", "warn", "no favicon link found")

    def _check_media_and_assets(self, parser: AuditParser) -> None:
        missing_alt = [img.get("src") or "(inline image)" for img in parser.images if img.get("alt") is None and not img.get("aria")]
        if not parser.images:
            self.add("images", "warn", "no images found; a strong product visual is usually the best proof")
        elif missing_alt:
            self.add("img-alt", "fail", "images are missing alt text: " + ", ".join(missing_alt[:6]))
        else:
            self.ok("img-alt", "every image has an alt attribute or aria-label", f"{len(parser.images)} image(s)")
        for img in parser.images:
            src = img.get("src") or ""
            if src.startswith("data:"):
                continue
            self.check_ref("img", src, "image")
        for asset in parser.assets:
            self.check_ref("asset", asset["ref"], f"{asset['kind']} asset")

    def _check_links(self, parser: AuditParser) -> None:
        for link in parser.links:
            href = link["href"].strip()
            if not href or href == "#":
                continue
            if href.startswith("#"):
                if href[1:] and href[1:] not in parser.ids:
                    self.add("anchor-target", "fail", f"in-page link has no matching id: {href}")
                continue
            self.check_ref("link", href, "link")


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        data = path.read_bytes()[:24]
        if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    except OSError:
        pass
    return None


def counts(findings: list[Finding]) -> dict[str, int]:
    return {level: sum(1 for f in findings if f.level == level) for level in ("pass", "warn", "fail")}


def to_markdown(target: Path, findings: list[Finding]) -> str:
    c = counts(findings)
    icon = {"pass": "PASS", "warn": "WARN", "fail": "FAIL"}
    lines = [f"# LaunchFrame audit — {target.name or target}", "", f"**{c['pass']} passed · {c['warn']} warnings · {c['fail']} failures**", ""]
    for level in ("fail", "warn", "pass"):
        rows = [f for f in findings if f.level == level]
        if not rows:
            continue
        lines += [f"## {level.upper()} ({len(rows)})", ""]
        for f in rows:
            line = f"- **{icon[f.level]} `{f.rule}`** — {f.message}"
            if f.detail:
                line += f" — `{f.detail}`"
            lines.append(line)
        lines.append("")
    lines += ["---", "Offline static checks only. Complete the browser/mobile/CTA/claims gate in `references/publishing-checklist.md` before calling the page ready."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="LaunchFrame offline launch-page audit")
    ap.add_argument("site", nargs="?", default="site", help="directory containing index.html, or an HTML file")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of Markdown")
    ap.add_argument("--out", metavar="FILE", help="also write the report (JSON if --json, otherwise Markdown)")
    ap.add_argument("--strict", action="store_true", help="exit non-zero on warnings as well as failures")
    ap.add_argument("--version", action="version", version=f"launchframe {VERSION}")
    args = ap.parse_args(argv)
    target = Path(args.site)
    findings = LaunchAuditor(target).run()
    c = counts(findings)
    payload = {"version": VERSION, "target": str(target), "summary": c, "ok": c["fail"] == 0 and (not args.strict or c["warn"] == 0), "findings": [asdict(f) for f in findings]}
    report = json.dumps(payload, ensure_ascii=False, indent=2) if args.json else to_markdown(target, findings)
    print(report, end="") if not args.out else None
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report, encoding="utf-8")
        print(f"Wrote {out} — {c['pass']} passed, {c['warn']} warnings, {c['fail']} failures")
    bad = c["fail"] > 0 or (args.strict and c["warn"] > 0)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
