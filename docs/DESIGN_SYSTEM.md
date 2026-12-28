# Design system — Surxon vohasi 2.0 (Phase 4)

Tokens live in `assets/style.css` `:root`; components use the variables, not raw hex.

| Token | Value | Use |
|---|---|---|
| `--color-bg` | `#F8F5EF` | ivory page background |
| `--color-ink` | `#202522` | body text |
| `--color-emerald` | `#164E43` | primary / links / donation band |
| `--color-emerald-2` | `#287664` | secondary fills, bars |
| `--color-terracotta` | `#B65C38` | sparing accent |
| `--color-bronze` | `#B99757` | focus ring, rules, highlights |
| `--color-surface` | `#FFFFFF` | cards, header, menus |
| `--color-muted` | `#5F6660` | secondary text |
| `--color-rule` | `#DCDDD8` | borders |

Legacy aliases (`--bg`, `--ink`, `--accent`, `--accent2`, `--rule`, `--card`, `--muted`) map to the tokens so older rules keep working.

Type: `--font-head` Noto Serif → Georgia fallback (headings, wordmark); `--font-body` Source Sans 3 → system sans; `--font-nav` Inter → system sans. No webfont is loaded yet, so fallbacks render today; adding the fonts must check Uzbek Latin (Ö Ğ Ş Ç), Cyrillic and Russian glyph coverage first. Arabic names keep system Naskh fallback until a verified subset is added.

Rules: centred headings, no duplicated headings, single-row nav/tiles (scale font, don't wrap), colour photos, visible `:focus-visible` bronze outline, `prefers-reduced-motion` disables transitions, touch targets ≥44px where controls exist, no dashboard boxes or heavy shadows (dropdown shadow only). Contrast: ink on ivory and emerald on white pass WCAG AA for normal text; bronze is decorative/focus only, never body text.
