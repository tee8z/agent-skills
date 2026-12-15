# Upstream

This skill is vendored from Cloudflare. `LICENSE` is the upstream repository's license. The other files are copies of the upstream skill, except for the local changes listed at the end of this file.

| Field | Value |
| --- | --- |
| Repository | <https://github.com/cloudflare/security-audit-skill> |
| Path | `skills/security-audit/` |
| Commit | `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` (2026-09-14) |
| License | MIT, Copyright (c) 2025-2026 Cloudflare, Inc. |

## Check the copy

```sh
git clone https://github.com/cloudflare/security-audit-skill /tmp/security-audit-skill
git -C /tmp/security-audit-skill checkout c1c8a8c1471069fb0e188eeaff69b8e8db6564a8
diff -r -x UPSTREAM.md -x LICENSE -x MODEL-REFUSALS.md /tmp/security-audit-skill/skills/security-audit skills/security-audit
diff /tmp/security-audit-skill/LICENSE skills/security-audit/LICENSE
```

The first command prints only the `## Local additions` section of `SKILL.md`. The second command prints nothing.

## Update to a newer upstream commit

1. Read the upstream diff between the recorded commit and the new one before you copy anything. The skill directs agents and its validators execute, so review it like code.
2. Copy the new upstream files over this directory in their own commit, with no local changes in it.
3. Reapply each local change listed below in a separate commit, and resolve any conflict there.
4. Update the commit in the table above.

## Local changes

Record each local change here with the file it touches and the reason for it.

| File | Change | Reason |
| --- | --- | --- |
| `MODEL-REFUSALS.md` | New file | Models sometimes refuse authorized security tasks. A refusal must stay visible as a coverage gap, with one retry on a fallback model. |
| `SKILL.md` | `## Local additions` section at the end | Links the new file. It is a separate section, so upstream updates do not conflict with it. |
