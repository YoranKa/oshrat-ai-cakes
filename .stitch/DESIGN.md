# Oshrat Patisserie — Design System

> Source of truth for the Oshrat AI Cake Designer UI.
> Stitch project `9755005598469200674` · design system asset `assets/8287628642173557339`.
> Implemented in `frontend/css/main.css`, `designer.css`, `admin.css`.

## Language & Direction
- All copy is Hebrew. Documents are `lang="he" dir="rtl"`.
- Text aligns right; icons and chevrons mirror. Numerals, prices (₪) and dates stay LTR-embedded.
- Use logical CSS properties only: `margin-inline-start`, `padding-inline-end`, `inset-inline-start`.

## Brand Personality
Warm artisanal patisserie meets calm AI tooling. Soft, edible, tactile — never clinical, never neon.
Think a pastry atelier notebook: cream paper, rose icing, gold leaf accents.

## Color Tokens
| Role | Hex | CSS var |
|---|---|---|
| Primary action (rose) | #e91e63 | `--pink` |
| Primary pressed | #c2185b | `--pink-dark` |
| Primary tint / chat bubble | #fce4ec | `--pink-light` |
| Surface base (cream) | #fff8f0 | `--cream` |
| Surface raised (card) | #ffffff | `--white` |
| Accent (gold leaf) | #c9a227 | `--gold` |
| Text primary | #3a2e39 | `--text` |
| Text muted | #7a6b78 | `--text-light` |
| Hairline border | #e3d5df | `--hairline` |
| Success (approved) | #2e7d5b | `--success` |
| Warning (pending) | #b8860b | `--warning` |
| Danger (rejected) | #c0392b | `--danger` |

Gold is an accent only — hairlines, badges, dividers. Never a large fill, never a gradient button.

## Typography
- Headline: **Rubik** 600/700, tracking -0.01em.
- Body: **Noto Sans Hebrew** 400, line-height 1.6 (Hebrew needs generous leading).
- Scale: display 40px · h1 32px · h2 24px · h3 19px · body 16px · caption 13.5px.
- Never set Hebrew body below 14px.

## Shape & Elevation
- Cards & inputs: 14px radius. Buttons, chips and badges: fully rounded (999px).
- Single soft shadow `0 4px 18px rgba(58,46,57,0.10)`; hover lifts 2px to `0 6px 24px rgba(58,46,57,0.15)`.
- Borders are 1.5px hairlines in `#e3d5df`, not gray.

## Spacing
8px base grid: 8 / 12 / 16 / 24 / 32 / 48 / 64. Page container max-width 1100px, 20px gutters.

## Component Rules
- **Buttons** — pill. Primary = solid rose / white text. Secondary = white fill, rose text, 2px rose border. Ghost = transparent, muted text. Disabled = 50% opacity, not gray.
- **Chat bubbles** — assistant: white card, 1.5px hairline, rose 🎂 avatar disc on the right (`align-self: flex-start` in RTL), squared start-end corner. User: `#fce4ec` fill on the left. New messages fade+rise 8px.
- **Typing state** — rose pill with three pulsing dots, never a bare spinner.
- **Cake cards** — square 1:1 image `object-fit: cover`; body below with title, one-line description, action. Hover lifts the card and scales the photo 1.03 inside its mask.
- **Spec panel** — definition list, muted right label / dark bold value, dashed `#f0dcea` row separators, `—` placeholder in `--text-faint` for unset fields.
- **Status badges** — pill, background tinted to ~12% of the status color, solid text. Always paired with a Hebrew word.
- **Stepper** — circular bullets on a dashed gold connector, running right-to-left.
- **Empty states** — centered pastry emoji + one muted sentence + one primary CTA.

## Motion
150ms ease-out on hover/focus. Generated images use a skeleton shimmer (`.skeleton`), never a spinner alone.
All motion is disabled under `prefers-reduced-motion: reduce`.

## Accessibility
- Focus ring: rose border plus a 3px `#fce4ec` halo. Outlines are never removed.
- Body text contrast ≥ 4.5:1 (`#3a2e39` on `#fff8f0` passes). Never white text on gold.
- Every image carries Hebrew alt text. Status is never conveyed by color alone.
- Invalid fields are flagged with `:user-invalid` only — after the visitor has interacted.

## Anti-patterns
No purple/blue "AI" gradients. No glassmorphism. No dark mode. No stock-photo hero.
No more than one accent color per screen.
