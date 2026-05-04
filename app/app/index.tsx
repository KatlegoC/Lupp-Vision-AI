import { Redirect } from "expo-router";
import * as SplashScreen from "expo-splash-screen";
import React from "react";
import { ActivityIndicator, View } from "react-native";
import { palette } from "../src/components/ui";
import { getString, StorageKeys } from "../src/lib/storage";
import { supabase } from "../src/lib/supabase";

SplashScreen.preventAutoHideAsync().catch(() => {});

export default function Index() {
  const [href, setHref] = React.useState<string | null>(null);

  React.useEffect(() => {
    let mounted = true;
    (async () => {
      const seenIntro = await getString(StorageKeys.seenIntro);
      const setupType = await getString(StorageKeys.setupType);
      const {
        data: { session },
      } = await supabase.auth.getSession();

      if (!mounted) return;

      if (!seenIntro) setHref("/(onboarding)/intro");
      else if (!session) setHref("/(auth)/login");
      else if (!setupType) setHref("/(setup)/type");
      else setHref("/(tabs)/dashboard");

      SplashScreen.hideAsync().catch(() => {});
    })();
    return () => {
      mounted = false;
    };
  }, []);

  if (!href) {
    return (
      <View style={{ flex: 1, backgroundColor: palette.bg, alignItems: "center", justifyContent: "center" }}>
        <ActivityIndicator color="#fff" />
      </View>
    );
  }

  return <Redirect href={href} />;
}

