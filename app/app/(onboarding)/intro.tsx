import { router } from "expo-router";
import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { BrandHeader, ButtonGhost, ButtonPrimary, Card, Container, Screen, Sub, Title } from "../../src/components/ui";
import { setString, StorageKeys } from "../../src/lib/storage";

const SLIDES = [
  {
    eyebrow: "Welcome",
    title: "See what actually happens.",
    body: "Turn your cameras into real-time insight—so you don’t have to watch footage.",
  },
  {
    eyebrow: "From camera to insight",
    title: "Connect in minutes.",
    body: "Add your CCTV/IP camera. We detect people, movement, and activity in real time.",
  },
  {
    eyebrow: "Clarity",
    title: "Get answers, not video.",
    body: "Instant summaries, foot traffic, dwell time, and occupancy — designed for mobile.",
  },
] as const;

export default function IntroScreen() {
  const [index, setIndex] = React.useState(0);
  const slide = SLIDES[index];

  const finish = async () => {
    await setString(StorageKeys.seenIntro, "1");
    router.replace("/(auth)/login");
  };

  const next = async () => {
    if (index >= SLIDES.length - 1) return finish();
    setIndex((i) => Math.min(i + 1, SLIDES.length - 1));
  };

  return (
    <Screen>
      <Container>
        <BrandHeader eyebrow="Onboarding" />

        <View style={styles.slide}>
          <Title>{slide.title}</Title>
          <Sub>{slide.body}</Sub>
          <View style={{ height: 8 }} />
          <Card>
            <Text style={styles.eyebrowAlt}>{slide.eyebrow}</Text>
            <View style={styles.bar} />
            <View style={styles.bar2} />
          </Card>
        </View>

        <View style={styles.dots}>
          {SLIDES.map((_, i) => (
            <View key={i} style={[styles.dot, i === index ? styles.dotOn : styles.dotOff]} />
          ))}
        </View>

        <View style={{ gap: 10 }}>
          <ButtonPrimary label={index === SLIDES.length - 1 ? "Get started" : "Next"} onPress={next} />
          <ButtonGhost label="Skip" onPress={finish} />
        </View>
      </Container>
    </Screen>
  );
}

const styles = StyleSheet.create({
  slide: { width: "100%", paddingRight: 18, gap: 10 },
  dots: { flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", marginTop: 6, marginBottom: 8 },
  dot: { width: 8, height: 8, borderRadius: 999 },
  dotOn: { backgroundColor: "#fff" },
  dotOff: { backgroundColor: "rgba(255,255,255,0.22)" },
  eyebrowAlt: { color: "rgba(255,255,255,0.62)", fontSize: 12, letterSpacing: 1.4, textTransform: "uppercase", fontWeight: "800" },
  bar: { height: 10, borderRadius: 6, backgroundColor: "rgba(255,255,255,0.10)" },
  bar2: { height: 10, borderRadius: 6, backgroundColor: "rgba(255,255,255,0.07)", width: "72%" },
});

