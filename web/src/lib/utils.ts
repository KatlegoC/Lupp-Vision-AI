/** Placeholder for shadcn/ui `cn()` — add `clsx` + `tailwind-merge` when you install more UI primitives */
export function cn(...classes: Array<string | undefined | false>) {
  return classes.filter(Boolean).join(" ");
}
