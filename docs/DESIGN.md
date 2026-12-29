# Design principles: Perch

## Character

Calm, small and a little warm. The bird gives it personality, so the rest of the interface can stay plain.

## Mac app

1. **Use AppKit controls, system fonts and system colors.** They bring light and dark mode and accessibility with them. Add a custom color only for the brand mark.
2. **The bird stays out of the way:** 88 × 88 points, bottom-right corner, no text at rest.
3. **Motion is small.** Idle movement is a slight bob. Nothing flashes, bounces for attention or crosses the screen. With macOS Reduce Motion on, the bird holds still.
4. **The reminder card has one job.** Task title, what to do with it, and a count of what is waiting. 14pt corners on popover material.
5. **Confirm deletion** and say it cannot be undone. Do not confirm anything reversible.
6. **Errors appear next to the action,** in plain words.
7. **Everything should work from the keyboard,** and icon-only buttons have accessibility labels.

## Web workspace

Tokens live in `web/src/app/globals.css`.

| Token | Value | Use |
|---|---|---|
| `--background` / `--card` | `#fbfaf7` / `#fffefa` | Warm paper |
| `--primary` / `--foreground` | `#164536` / `#173b2f` | Forest green: actions, text |
| `--muted-foreground` | `#68766c` | Secondary text |
| `--chart-3` | `#d9862a` | Small orange accent only |
| `--destructive` | `#b95740` | Delete and errors |

- Georgia / Songti for display headings only; the system sans for everything else.
- Base radius is `0.8rem`. Focus is a 3px green outline.
- New controls are at least 44px high, and layouts work at 320px wide.
- Use the existing shadcn/ui `base-nova` components first. Light theme only.
- `prefers-reduced-motion` turns animation off.

## Avoid

Gradients, glass effects on the web, emoji as icons, confetti, and a desktop bird that talks. Its messages stay in the quiet line inside the workspace.

## Before shipping

Check English and Chinese, a very long title, an empty list and several due tasks at once. On Mac, also check light and dark mode, a second display and a full-screen app.

## Where the UI falls short today

- Web workspace controls are 22–32px high and use a paler focus ring.
- The Mac reminder card has no keyboard shortcuts.
- Web task actions report errors in a toast, not next to the action.
- The web delete dialog does not say that deletion cannot be undone.
- Web dialog and sheet overlays blur the page behind them.
