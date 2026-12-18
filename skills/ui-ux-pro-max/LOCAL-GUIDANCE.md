# Custom CSS adaptation and Ask LukeW pairing

Local addition. It is not part of the upstream skill.

## Adapt guidance into custom CSS — do not pull in external libraries

When a repository uses its own custom CSS design system (or server-rendered HTML with custom stylesheets):

1. **Inspect the existing design system first.** Read the project's token file, cascade layers (`@layer`), `light-dark()` or theme color pairs, typography/spacing scales, layout primitives, and any CSS linters or browser checks before proposing changes.
2. **Treat upstream recommendations as visual and UX intent, not dependencies to install.** Study the recommended style, palette contrast, typographic hierarchy, spacing rhythm, surface elevation, interaction states, icon discipline, and motion timing, then evolve the project's own custom CSS tokens and component rules to achieve a comparable result.
3. **Do not add external UI or styling libraries unless explicitly requested.** Do not introduce Tailwind CSS, shadcn/ui, Radix, GSAP, third-party icon packs, or external font/CSS CDNs into a custom-CSS codebase. Reproduce motion with native CSS transitions/animations (honoring `prefers-reduced-motion`), icons with inline or local SVGs, and typography with the project's existing or self-hosted font stack.
4. **Extend semantic tokens cleanly.** Map changes onto existing primitive and semantic CSS custom properties (background/canvas, surface, text, muted, primary, border, focus ring, status pairs, spacing, radii) instead of creating a parallel theme system or scattering hard-coded colors and sizes.
5. **Verify against the project's own checks.** Confirm light and dark contrast (4.5:1 text, 3:1 controls/focus), keyboard focus visibility, narrow/desktop viewports, 200% zoom, and the repository's CSS and browser tests.

## Pair with the `lukew` MCP server (`Ask LukeW`) when available

When the `lukew` MCP server (`https://www.lukew.com/mcp`) is connected:

- Use `search_content_by_similarity` for product/UX problems (forms, mobile-first layout, onboarding, navigation, hierarchy, interactive flows) and `search_content_by_keyword` to confirm exact pattern names or terms.
- Use the `critique_interface` or `design_advice` prompts when running a structured UI review.
- Ground design recommendations in returned passages and cite each source's `directUrl`.
- **Keep public queries sanitized:** `www.lukew.com/mcp` is a public third-party endpoint. Describe screens, flows, and constraints generically—never send private user data, customer records, credentials, secrets, or internal infrastructure details in MCP queries.

## Portable script invocation

Run the bundled search script with `python3` using the absolute path inside this skill directory (for example, `python3 "<skill-dir>/scripts/search.py" ...`), since `python` may not be present on every host. Keep your shell working directory in the target project and pass `--output-dir "<project-root>"` whenever using `--persist` or `--preview`.
