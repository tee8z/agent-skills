---
name: dependency-updates
description: Decide when and how to merge Dependabot and other dependency-update PRs, and configure Dependabot to enforce that policy. Use when triaging, merging, or recommending on dependency PRs, or when editing dependabot.yml.
---

# Dependency updates

Dependabot opens a PR as soon as a version is published. It does not judge whether merging now is safe, so the timing decision belongs to us. Merging on day 0 takes on supply-chain and early-regression risk. Never merging leaves known vulnerabilities in place. This policy balances the two.

## Merge policy

| Update | When to merge | Conditions |
| --- | --- | --- |
| Security update (tied to an advisory) | Promptly | CI green. Do not wait out a cooldown. |
| Patch | After the cooldown (about 3 days) | CI green. |
| Minor | After the cooldown (about 5 days) | CI green. Skim the changelog for deprecations. |
| Major | After the cooldown (about 14 days), as its own PR | CI green, changelog read, exercised in a preview or staging deploy. |
| GitHub Action | After the cooldown | CI green. Keep actions pinned to a commit SHA, and check that the SHA matches the tagged release. |

Rules that apply to every update:

- Never merge several unrelated bumps at once. If something breaks, you must be able to tell which bump caused it. Group only low-risk minor and patch updates.
- Keep runtime and build-critical dependencies (framework, bundler, compiler, database, auth, and crypto libraries) out of broad groups. Review them individually.
- A bump that changes a lockfile without changing its manifest, or adds a new transitive install script, needs a human look before merge.
- Do not merge a package that was published within the cooldown window, even by hand, unless it is a security fix.
- Do not auto-merge. Agents recommend; a human merges.

## Configure Dependabot to enforce it

Put what Dependabot can enforce into each repository's `.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: npm
    directory: /
    schedule:
      interval: weekly
    cooldown:
      default-days: 5
      semver-major-days: 14
      semver-minor-days: 5
      semver-patch-days: 3
    groups:
      minor-and-patch:
        update-types: [minor, patch]
      security-updates:
        applies-to: security-updates
        patterns: ['*']
```

- `cooldown` delays version-update PRs only. Security updates bypass it, which is the behavior we want.
- Use a weekly schedule, not daily.
- Group minor and patch updates. Leave majors ungrouped so each gets its own PR.
- Give security updates their own `applies-to: security-updates` group so they are not held back or bundled with version updates.
- Apply the cooldown to every ecosystem in the file, including `github-actions` and `cargo`.
- Keep Docker base images on their existing digest-pinning process if the repository has one.

## Recommend on open PRs

When asked which dependency PRs to merge, list the open Dependabot PRs and classify each by:

1. Security advisory or version update.
2. Semver level (patch, minor, major).
3. Age of the published version, against the cooldown above.
4. CI status.

Report each as **ready**, **wait** (with the date it clears the cooldown), or **needs a human** (majors, runtime-critical packages, failing CI, unexpected lockfile changes). Give the reason in one line. Do not merge.

## Make merging safe

- Require CI (typecheck, tests, build) on dependency PRs, and a preview deploy where the repository has one.
- Install from the lockfile in CI (`yarn install --immutable`, `npm ci`, `cargo --locked`).
- Check that build output and caches behave as before for frontend and Turbo changes.
