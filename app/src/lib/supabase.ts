import "react-native-url-polyfill/auto";

import AsyncStorage from "@react-native-async-storage/async-storage";
import { createClient } from "@supabase/supabase-js";

// Lupp Vision AI Supabase project
const SUPABASE_URL = "https://ehoebkngfleeutxrxjdo.supabase.co";
const SUPABASE_ANON_KEY =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImVob2Via25nZmxlZXV0eHJ4amRvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Nzc1NjE1MzcsImV4cCI6MjA5MzEzNzUzN30.Bd5A4HMUJK0EJlnrbz34Z6coN0JBI7A83Ex587u2b_k";

export const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
  auth: {
    storage: AsyncStorage,
    persistSession: true,
    autoRefreshToken: true,
    detectSessionInUrl: true, // required for web OAuth flows
  },
});

