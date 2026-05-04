import { router } from "expo-router";
import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { BrandHeader, ButtonPrimary, Card, Container, Screen, Sub, Title } from "../../src/components/ui";
import { setString, SetupType, StorageKeys } from "../../src/lib/storage";

const TYPES: { id: SetupType; title: string; body: string }[] = [
  {
    id: "business",
    title: "Business",
    body: "Understand traffic, peak hours, and how your space performs.",
  },
  {
    id: "home",
    title: "Home",
    body: "See who’s around, when they arrive, and what’s happening outside.",
  },
  {
    id: "salon",
    title: "Salon",
    body: "Track busy times, wait flow, and daily activity at a glance.",
  },
  {
    id: "car_wash",
    title: "Car wash",
    body: "Monitor queues, bay usage, and peak operating hours.",
  },
  {
    id: "spaza",
    title: "Spaza",
    body: "Know your busiest times, customer flow, and daily activity.",
  },
];

export default function SetupTypeScreen() {
  const [selected, setSelected] = React.useState<SetupType>("business");

  const continueNext = async () => {
    await setString(StorageKeys.setupType, selected);
    router.push("/(setup)/camera");
  };

  return (
    <Screen>
      <Container>
        <BrandHeader eyebrow="Options" />
        <Title>Choose your space</Title>
        <Sub>We’ll tailor your insights to how your business runs.</Sub>

        <View style={{ gap: 10, marginTop: 6 }}>
          {TYPES.map((t) => (
            <Pressable key={t.id} onPress={() => setSelected(t.id)} style={({ pressed }) => [pressed ? { opacity: 0.9 } : null]}>
              <Card style={[styles.typeCard, selected === t.id ? styles.typeOn : styles.typeOff]}>
                {selected === t.id && (
                  <LinearGradient
                    colors={["rgba(13,223,128,0.16)", "rgba(0,0,0,0.0)"]}
                    start={{ x: 0, y: 0 }}
                    end={{ x: 1, y: 0 }}
                    style={StyleSheet.absoluteFill}
                  />
                )}
                <View style={styles.typeRow}>
                  <View style={[styles.typeDot, selected === t.id ? styles.typeDotOn : styles.typeDotOff]} />
                  <View style={{ flex: 1, gap: 4 }}>
                    <Text style={styles.typeTitle}>{t.title}</Text>
                    <Text style={styles.typeBody}>{t.body}</Text>
                  </View>
                </View>
              </Card>
            </Pressable>
          ))}
        </View>

        <View style={{ height: 8 }} />
        <ButtonPrimary label="Continue" onPress={continueNext} />
      </Container>
    </Screen>
  );
}

const styles = StyleSheet.create({
  typeCard: { gap: 6, overflow: "hidden" },
  typeOn: { borderColor: "rgba(13,223,128,0.34)" },
  typeOff: { borderColor: "rgba(255,255,255,0.10)" },
  typeRow: { flexDirection: "row", alignItems: "center", gap: 12 },
  typeDot: { width: 10, height: 10, borderRadius: 999, borderWidth: 1.5 },
  typeDotOn: { backgroundColor: "rgba(13,223,128,0.95)", borderColor: "rgba(13,223,128,0.65)" },
  typeDotOff: { backgroundColor: "rgba(255,255,255,0.06)", borderColor: "rgba(255,255,255,0.18)" },
  typeTitle: { color: "#fff", fontSize: 16, fontWeight: "900" },
  typeBody: { color: "rgba(255,255,255,0.62)", fontSize: 13, lineHeight: 18 },
});

