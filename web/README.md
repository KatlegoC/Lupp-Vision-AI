# ShopSight Web (React)

Vite + React + TypeScript + Tailwind CSS, aligned with **shadcn/ui** conventions.

## Default paths

| Purpose | Path |
|--------|------|
| UI primitives / templates | `src/components/ui/` |
| App shell | `src/App.tsx`, `src/main.tsx` |
| Global styles + Tailwind layers | `src/index.css` |
| Path alias `@/*` | → `src/*` (see `vite.config.ts`, `tsconfig.json`) |

### Why `components/ui` matters

shadcn installs reusable, composable primitives under **`components/ui`** (buttons, dialogs, cards). Keeping custom templates like `saa-s-template.tsx` in the same folder matches community docs, CLI output, and imports such as `@/components/ui/button`. Mixed locations make upgrades and copy‑paste from shadcn docs harder.

## Commands

```bash
cd web
npm install
npm run dev      # http://localhost:5173
npm run build
```

## Full shadcn CLI (optional)

If you want generated primitives (`button`, `card`, …):

```bash
cd web
npx shadcn@latest init
```

Answer prompts so **`components.json`** matches this repo (already present). Then:

```bash
npx shadcn@latest add button
```

Requires Node 18+.

## Integrated files

- `src/components/ui/saa-s-template.tsx` — landing template (inline `Button`; icons from **lucide-react**).
- `src/demo.tsx` — imports the template via `@/components/ui/saa-s-template`.
- Images use **Unsplash** URLs (see constants at top of template).

The Python ShopSight server in the repo root is unchanged; this frontend is a separate app under `web/`.
