# Polish Notes

## Round 1: User View

Problem found: the first install path could be slow in package-managed Python environments.

Change made: README now leads with direct script execution and keeps editable install as optional, with a local no-index fallback.

## Round 2: Developer View

Problem found: Markdown links inside fenced code blocks could be mistaken for real README links.

Change made: the scanner now masks fenced code before local link checks, and a regression test covers the behavior.

Problem found: finding codes were only discoverable from source.

Change made: added `docs/finding-codes.md` and linked it from README.

## Round 3: Distribution View

Problem found: launch materials were not yet packaged into reusable, rule-compliant copy.

Change made: added `docs/publishing-plan.md` and `docs/promotion-pack.md` with repo metadata, release notes, topics, and platform-specific copy that does not ask for stars or fabricate traction.
