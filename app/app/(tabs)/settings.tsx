import { useBottomTabBarHeight } from "@react-navigation/bottom-tabs";
import { router } from "expo-router";
import React from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { BrandHeader, ButtonGhost, ButtonPrimary, Card, Container, Sub, Title, palette } from "../../src/components/ui";
import { clearAllAppState, getString, StorageKeys } from "../../src/lib/storage";
import { supabase } from "../../src/lib/supabase";

export default function SettingsScreen() {
  const [emailLabel, setEmailLabel] = React.useState<string>("—");
  const [setupType, setSetupType] = React.useState<string | null>(null);
  const tabBarHeight = useBottomTabBarHeight();
  const insets = useSafeAreaInsets();
  const scrollBottomPad = tabBarHeight + Math.max(insets.bottom, 8) + 12;

  React.useEffect(() => {
    (async () => {
      setSetupType(await getString(StorageKeys.setupType));
      const {
        data: { user },
      } = await supabase.auth.getUser();
      setEmailLabel(user?.email ?? "—");
    })();
  }, []);

  const signOut = async () => {
    await supabase.auth.signOut();
    router.replace("/(auth)/login");
  };

  const resetAll = async () => {
    await clearAllAppState();
    router.replace("/(onboarding)/intro");
  };

  return (
    <View style={{ flex: 1, backgroundColor: palette.bg }}>
      <ScrollView
        style={{ flex: 1 }}
        keyboardShouldPersistTaps="handled"
        contentContainerStyle={{ flexGrow: 1, paddingBottom: scrollBottomPad }}
        showsVerticalScrollIndicator={false}
      >
        <Container style={{ flex: 0 }}>
          <BrandHeader eyebrow="Settings" />
          <Title>Account</Title>
          <Sub>Manage your access and setup preferences.</Sub>

          <Card>
            <Text style={styles.k}>Signed in as</Text>
            <Text style={styles.v}>{emailLabel}</Text>
            <View style={{ height: 8 }} />
            <Text style={styles.k}>Setup type</Text>
            <Text style={styles.v}>{setupType ?? "—"}</Text>
            <View style={{ height: 12 }} />
            <ButtonPrimary label="Change setup type" onPress={() => router.push("/(setup)/type")} />
            <ButtonGhost label="Connect / change camera" onPress={() => router.push("/(setup)/camera")} />
          </Card>

          <Card>
            <Text style={styles.k}>Session</Text>
            <Text style={styles.fine}>Signed in with Supabase Auth.</Text>
            <View style={{ height: 10 }} />
            <ButtonGhost label="Sign out" onPress={signOut} />
            <ButtonGhost label="Reset onboarding + setup" onPress={resetAll} />
          </Card>
        </Container>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  k: { color: "rgba(255,255,255,0.62)", fontSize: 12, fontWeight: "900", letterSpacing: 1.1, textTransform: "uppercase" },
  v: { color: "#fff", fontSize: 15, fontWeight: "800", marginTop: 4 },
  fine: { color: "rgba(255,255,255,0.55)", fontSize: 12, lineHeight: 18, marginTop: 6 },
});

