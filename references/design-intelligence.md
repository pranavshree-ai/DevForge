# Design Intelligence (UI/UX Pro Max + Anthropic Frontend Design)

Distilled principles from **UI/UX Pro Max** (MIT) and **Anthropic Frontend Design** (Apache-2.0) unified with **Figma MCP**, **shadcn MCP**, and optional **21st.dev Magic MCP**. Do not install conflicting duplicate design skills on top of DevForge.

## 1. Existing Design System First

Before inventing styles, check for existing tokens: `globals.css`, CSS variables, `tailwind.config.*`, `components.json`, Storybook, theme files, or a linked **Figma** design frame. **Never replace an existing design system without explicit user authorization.**

## 2. Deliberate Aesthetic Direction

Match the design system to the product audience and domain:

- **Enterprise SaaS**: Crisp surfaces, calm neutral slate/zinc base, single restrained accent, tight tabular hierarchy, clear density controls.
- **Editorial**: Strong serif/display pairing, generous reading measure (60–75ch), hairline rules, restrained palette.
- **Minimalist**: High whitespace, monochrome foundation, purposeful single highlight, crisp micro-spacing.
- **Fintech**: High-contrast numerals (`font-variant-numeric: tabular-nums`), trustworthy cool neutrals, semantic gain/loss colors with non-color cues.
- **Healthcare**: Calm high-legibility palette, generous tap targets (≥44px), WCAG AAA-friendly contrast, zero visual clutter.
- **Education**: Friendly clear hierarchy, strong progress affordances, accessible typography.
- **E-commerce**: Product-first photography framing, unobtrusive chrome, crisp pricing/CTA hierarchy.
- **Developer Tools**: Monospace accents, compact structured tables, keyboard-first navigation, crisp dark/light parity.
- **Creative Portfolio / Immersive**: Deliberate art direction, asymmetric composition, purposeful motion respecting `prefers-reduced-motion`.
- **Data-Heavy Dashboards**: Scannable grid, aligned KPIs, clear chart legends, filter/sort clarity, empty/loading skeletons.

## 3. Anti-Slop Checklist (Anthropic Frontend Design)

Avoid generic AI-generated patterns:
- No default purple/blue neon gradients everywhere
- No excessive glassmorphism or blur over dense text
- No wrapping every single line in a rounded card with heavy shadow
- No repetitive identical 3-column bento grids regardless of content
- No oversized hero headings pushing real content off-screen
- No decorative animations that delay interaction or distract from data
- No mixing unrelated component styles (e.g., randomly pasting 21st.dev snippets into a strict shadcn design system)

## 4. Token & Scale Discipline

Maintain consistent tokens for:
- Color roles (`background`, `surface`, `foreground`, `muted`, `border`, `primary`, `destructive`, `success`, `warning`)
- Typography hierarchy (display, heading, body, caption, mono) + line-height & letter-spacing
- Spacing scale (4px/8px rhythm), grid columns, container widths
- Border radius scale (consistent across inputs, buttons, cards, dialogs)
- Elevation (subtle border vs shadow — pick one dominant language)
- Iconography (single consistent icon family, aligned stroke width)
- Interaction states (default, hover, focus-visible, active, disabled, loading)
- Motion timing (150–250ms ease-out for UI transitions; honor `prefers-reduced-motion`)
- Responsive breakpoints (`390px`, `768px`, `1024px`, `1440px`, `1920px`)

## 5. Required UI States

Every interactive view/component should handle:
- Loading (skeleton/spinner without layout shift)
- Empty (clear message + primary next action)
- Error (human-readable reason + retry path)
- Success (subtle non-blocking confirmation)
- Disabled (clear visual & `disabled`/`aria-disabled` state)
- Keyboard navigation (Tab, Enter/Space, Escape, arrow keys in menus/dialogs)
- Accessible forms (`<label>`, `aria-invalid`, `aria-describedby`, inline validation)
- Contrast (≥4.5:1 normal text, ≥3:1 large text/UI controls)
