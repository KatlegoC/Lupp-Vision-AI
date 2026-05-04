/**
 * Same rules as shopsight/web/server.py `_slug_label` so mobile counts match SQLite `store_slug`.
 */
export function storeSlugFromName(name: string): string {
  const raw = name
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 48);
  return raw || "default";
}
