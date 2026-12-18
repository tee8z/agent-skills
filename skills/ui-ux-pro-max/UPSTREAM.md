# Upstream

This skill is vendored from Next Level Builder (`nextlevelbuilder/ui-ux-pro-max-skill`). `LICENSE` is the upstream repository's license. The other files are copies of the upstream skill, except for the local changes listed at the end of this file.

| Field | Value |
| --- | --- |
| Repository | <https://github.com/nextlevelbuilder/ui-ux-pro-max-skill> |
| Path | `.claude/skills/ui-ux-pro-max/` |
| Commit | `babcba7506f82f64221d38b2899698dcd046bced` (2026-12-18) |
| License | MIT, Copyright (c) 2024 Next Level Builder |

## Check the copy

```sh
git clone https://github.com/nextlevelbuilder/ui-ux-pro-max-skill /tmp/ui-ux-pro-max-skill
git -C /tmp/ui-ux-pro-max-skill checkout babcba7506f82f64221d38b2899698dcd046bced
diff -r -x UPSTREAM.md -x LICENSE -x LOCAL-GUIDANCE.md -x __pycache__ /tmp/ui-ux-pro-max-skill/.claude/skills/ui-ux-pro-max skills/ui-ux-pro-max
diff /tmp/ui-ux-pro-max-skill/LICENSE skills/ui-ux-pro-max/LICENSE
```

The first command prints only the `## Local additions` section of `SKILL.md`. The second command prints nothing.

## Verify the search engine

```sh
python3 skills/ui-ux-pro-max/scripts/validate_data.py
python3 -m unittest discover -s skills/ui-ux-pro-max/scripts/tests -p 'test_core.py'
```

To run the full upstream test suite (including monorepo-layout checks), run `python3 -m unittest discover -s /tmp/ui-ux-pro-max-skill/.claude/skills/ui-ux-pro-max/scripts/tests` in the cloned upstream checkout.

## Update to a newer upstream commit

1. Read the upstream diff between the recorded commit and the new one before you copy anything. The skill directs agents and its Python scripts execute locally, so review both code and data diffs like code.
2. Verify that `scripts/` stays Python 3 standard library only with no network calls or shell execution outside tests, and run the `unittest` suite.
3. Copy the new upstream files over this directory in their own commit, with no local changes in it.
4. Reapply each local change listed below in a separate commit, and resolve any conflict there.
5. Update the commit in the table above.

## Local changes

Record each local change here with the file it touches and the reason for it.

| File | Change | Reason |
| --- | --- | --- |
| `LOCAL-GUIDANCE.md` | New file | Directs agents to translate design and asset guidance into the project's custom CSS design system without pulling in external UI libraries, pair with the `lukew` MCP server when connected, and invoke `scripts/search.py` with `python3`. |
| `SKILL.md` | `## Local additions` section at the end | Links the new file and `UPSTREAM.md`. It is a separate section, so upstream updates do not conflict with it. |
