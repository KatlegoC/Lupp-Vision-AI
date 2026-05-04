import { supabase } from "./supabase";

/** Supabase `auth.users.id` for ShopSight SQLite tenant scoping; empty when signed out / demo. */
export async function authUserIdForApi(): Promise<string> {
  const { data } = await supabase.auth.getSession();
  return data.session?.user?.id ?? "";
}
