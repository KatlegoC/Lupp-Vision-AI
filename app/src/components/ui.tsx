import React from "react";
import {
  Image,
  StyleSheet,
  Text,
  TextInput,
  TextInputProps,
  TouchableOpacity,
  View,
  StyleProp,
  ViewStyle,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

export const palette = {
  bg: "#000000",
  emerald: "#34d399",
  emeraldMuted: "#a7f3d0",
  ink: "#ffffff",
};

export function Screen({ children }: { children: React.ReactNode }) {
  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: palette.bg }} edges={["top", "left", "right"]}>
      {children}
    </SafeAreaView>
  );
}

export function Container({ children, style }: { children: React.ReactNode; style?: StyleProp<ViewStyle> }) {
  return <View style={[styles.container, style]}>{children}</View>;
}

export function BrandHeader({ eyebrow }: { eyebrow: string }) {
  return (
    <View style={styles.brandRow}>
      <Image
        source={require("../assets/green-logo.png")}
        style={styles.brandMark}
        resizeMode="contain"
        accessibilityLabel="Lupp Vision AI"
      />
      <View style={{ flex: 1 }}>
        <Text style={styles.brandTitle}>Lupp Vision AI</Text>
        <Text style={styles.brandEyebrow}>{eyebrow.trim().toUpperCase()}</Text>
      </View>
    </View>
  );
}

export function Title({ children }: { children: React.ReactNode }) {
  return <Text style={styles.title}>{children}</Text>;
}

export function Sub({ children }: { children: React.ReactNode }) {
  return <Text style={styles.p}>{children}</Text>;
}

export function Card({ children, style }: { children: React.ReactNode; style?: StyleProp<ViewStyle> }) {
  return <View style={[styles.card, style]}>{children}</View>;
}

export function Row({ children }: { children: React.ReactNode }) {
  return <View style={styles.row}>{children}</View>;
}

export function Pill({ label, tone }: { label: string; tone: "emerald" | "amber" | "neutral" }) {
  const bg =
    tone === "emerald"
      ? "rgba(52,211,153,0.16)"
      : tone === "amber"
        ? "rgba(251,191,36,0.18)"
        : "rgba(255,255,255,0.08)";
  const fg =
    tone === "emerald" ? palette.emeraldMuted : tone === "amber" ? "#fcd34d" : "rgba(255,255,255,0.72)";
  return (
    <View style={[styles.pill, { backgroundColor: bg }]}>
      <Text style={[styles.pillText, { color: fg }]}>{label}</Text>
    </View>
  );
}

export function ButtonPrimary({
  label,
  onPress,
  disabled,
}: {
  label: string;
  onPress: () => void;
  disabled?: boolean;
}) {
  return (
    <TouchableOpacity
      onPress={onPress}
      disabled={disabled}
      activeOpacity={0.88}
      style={[styles.btnPrimary, disabled ? { opacity: 0.45 } : null]}
    >
      <Text style={styles.btnPrimaryText}>{label}</Text>
    </TouchableOpacity>
  );
}

export function ButtonGhost({
  label,
  onPress,
  disabled,
}: {
  label: string;
  onPress: () => void;
  disabled?: boolean;
}) {
  return (
    <TouchableOpacity
      onPress={onPress}
      disabled={disabled}
      activeOpacity={0.88}
      style={[styles.btnGhost, disabled ? { opacity: 0.45 } : null]}
    >
      <Text style={styles.btnGhostText}>{label}</Text>
    </TouchableOpacity>
  );
}

export function FocusableInput(props: TextInputProps) {
  return (
    <TextInput
      {...props}
      placeholderTextColor={props.placeholderTextColor ?? "rgba(255,255,255,0.35)"}
      style={[styles.input, props.style]}
    />
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    paddingHorizontal: 18,
    paddingTop: 8,
    paddingBottom: 16,
  },
  brandRow: { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: 14 },
  brandMark: {
    width: 46,
    height: 46,
    borderRadius: 23,
  },
  brandTitle: { color: "#fff", fontSize: 18, fontWeight: "900", letterSpacing: -0.3 },
  brandEyebrow: { color: "rgba(255,255,255,0.55)", fontSize: 11, fontWeight: "900", marginTop: 4, letterSpacing: 2 },
  title: {
    color: "#fff",
    fontSize: 28,
    fontWeight: "900",
    letterSpacing: -0.6,
    lineHeight: 32,
    marginTop: 6,
  },
  p: { color: "rgba(255,255,255,0.62)", fontSize: 14, lineHeight: 21, marginTop: 10 },
  card: {
    marginTop: 14,
    padding: 14,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.10)",
    backgroundColor: "rgba(255,255,255,0.04)",
    gap: 10,
  },
  row: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 10,
  },
  pill: {
    alignSelf: "flex-start",
    paddingHorizontal: 12,
    paddingVertical: 7,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.08)",
  },
  pillText: { fontSize: 11, fontWeight: "900", letterSpacing: 1.2 },
  btnPrimary: {
    marginTop: 6,
    backgroundColor: palette.emerald,
    paddingVertical: 14,
    borderRadius: 14,
    alignItems: "center",
  },
  btnPrimaryText: { color: "#042f2e", fontSize: 15, fontWeight: "900" },
  btnGhost: {
    marginTop: 6,
    paddingVertical: 13,
    borderRadius: 14,
    alignItems: "center",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.18)",
    backgroundColor: "transparent",
  },
  btnGhostText: { color: "rgba(255,255,255,0.92)", fontSize: 14, fontWeight: "800" },
  input: {
    marginTop: 8,
    paddingHorizontal: 14,
    paddingVertical: 12,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.14)",
    backgroundColor: "rgba(0,0,0,0.35)",
    color: "#fff",
    fontSize: 15,
    fontWeight: "600",
  },
});
