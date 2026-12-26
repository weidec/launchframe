# LaunchFrame

**Your app works. LaunchFrame makes it look — and act — ready to ship.**

LaunchFrame is a portable **Agent Skill** for coding agents. It turns a working project, a screenshot, or a rough page into a launch-ready website with clear positioning, an original visual direction, honest copy, social cards, and verified calls to action.

It is a folder of instructions plus a small, dependency-free audit tool — not another website builder and not another launcher.

![LaunchFrame cover](assets/cover.png)

## Why LaunchFrame

Coding agents can build an app in an afternoon. The last mile is still messy:

- the hero describes the technology instead of the outcome;
- a download button points nowhere;
- placeholder text survives into production;
- the page looks fine at 1440 px and breaks at 390 px;
- “tested”, “notarized”, or user numbers appear without evidence;
- the metadata, favicon, and social image are missing.

LaunchFrame gives the agent a repeatable way to finish: **brief → build → verify → publish → hand off**, with explicit rules against inventing claims.

## Install

LaunchFrame is a standard Agent Skills folder: a `SKILL.md` with optional scripts and references.

```bash
git clone https://github.com/weidec/launchframe.git
```

Place the folder where your agent looks for skills:

```bash
# Claude Code (personal)
mkdir -p ~/.claude/skills
cp -R launchframe ~/.claude/skills/launchframe

# Project-local convention used by several agents
mkdir -p .agents/skills
cp -R launchframe .agents/skills/launchframe
```

Use whatever skills directory your client supports. For example, Claude Code reads `~/.claude/skills/<name>/SKILL.md` and `.claude/skills/<name>/SKILL.md`; Codex and other Agent Skills clients use their own documented location. Keep the folder name `launchframe`.

No account, API key, package install, or build step is required to load the skill or run the audit.

## Use it

Ask your agent something like:

> **Use the launchframe skill. Turn `./my-app` into a launch-ready website. The primary CTA is “Join the waitlist”. Use only claims and assets from this repo; flag anything you cannot verify.**

The agent should then:

1. read the project and gather real facts and assets;
2. write a short message brief (audience, promise, proof, CTA, objection, unknowns);
3. choose a visual direction that fits the product;
4. build the page and social card;
5. run the audit below and exercise the page in a browser;
6. publish only to a destination the user authorizes, then verify the public URL and hand off a receipt.

The full operating instructions are in [`SKILL.md`](SKILL.md).

## The included audit

`scripts/launch_audit.py` is an offline, Python-standard-library-only preflight. It catches the unglamorous failures that are easy to miss under time pressure.

```bash
python scripts/launch_audit.py path/to/site

# JSON for a report or CI
python scripts/launch_audit.py path/to/site --json

# Save a Markdown receipt
python scripts/launch_audit.py path/to/site --out launch-audit.md

# Treat warnings as failures
python scripts/launch_audit.py path/to/site --strict
```

It checks, among other things:

- title, meta description, language, responsive viewport, single H1;
- Open Graph/Twitter basics and a local `og:image` size sanity check;
- image alt text and missing local images/styles/scripts;
- broken local links and in-page anchor targets;
- placeholder copy such as “Lorem ipsum”, “TODO”, “insert … here”;
- a recognizable action link and whether links are just `href="#"`.

Example output from a real launch page built with this workflow: [`examples/tideora-audit.md`](examples/tideora-audit.md).

The audit intentionally cannot tell you whether the copy is persuasive, whether a remote link works, or whether the product is worth buying. Those stay with the agent and a real browser. The full gate is in [`references/publishing-checklist.md`](references/publishing-checklist.md).

## What is in this repo

```text
launchframe/
  SKILL.md                         Main Agent Skill instructions
  references/
    message-map.md                 Copy patterns and claim rules
    visual-direction.md           Visual, responsive & accessibility rules
    publishing-checklist.md       Browser/CTA/deploy verification gate
  scripts/launch_audit.py          Offline static preflight
  tests/test_launch_audit.py      7 unit tests
  examples/tideora-audit.md        Real output on a launch page
  assets/cover.png                 Social/repo cover
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Design principles

- **Evidence over adjectives.** Real screenshots, real links, real version numbers, real limits. No invented social proof.
- **One page, one primary action.** Every button should do what its label says.
- **Show the product.** The strongest visual is usually the thing people are buying.
- **Design for 390 px too.** A page is not ready because it looks good on a 27-inch display.
- **No publish without verification.** “Done” means a receipt, not a feeling.

## Status

**v0.1.0** — initial release, 2026-12-26. Written in English for the global Agent Skills ecosystem; the included audit works on pages in any language.

License: [MIT](LICENSE). Contributions, counterexamples, and real-world audit runs are welcome.

