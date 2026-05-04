import { StatusBar } from "expo-status-bar";
import React from "react";
import {
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";

export default function App() {
  const [route, setRoute] = React.useState<"welcome" | "connect" | "insights">("welcome");
  const [rtspUrl, setRtspUrl] = React.useState("");
  const [storeName, setStoreName] = React.useState("My shop");
  const [connected, setConnected] = React.useState(false);

  const goInsights = () => {
    setConnected(true);
    setRoute("insights");
  };

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="light" />
      <View style={styles.header}>
        <View style={styles.brandDot} />
        <View style={{ flex: 1 }}>
          <Text style={styles.brand}>Lupp Vision AI</Text>
          <Text style={styles.brandSub}>Turn cameras into real-time insight</Text>
        </View>
      </View>

      {route === "welcome" && (
        <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
          <Text style={styles.h1}>See what actually happens in your shop.</Text>
          <Text style={styles.p}>
            Connect your existing CCTV/IP camera, and get structured insight—without watching hours of footage.
          </Text>

          <View style={styles.card}>
            <Text style={styles.cardEyebrow}>Quick start</Text>
            <View style={styles.row}>
              <View style={styles.badge}>
                <Text style={styles.badgeText}>1</Text>
              </View>
              <View style={{ flex: 1 }}>
                <Text style={styles.cardTitle}>Name your space</Text>
                <Text style={styles.cardBody}>This label appears on your dashboard and alerts.</Text>
              </View>
            </View>

            <TextInput
              value={storeName}
              onChangeText={setStoreName}
              placeholder="e.g. Lupp Downtown"
              placeholderTextColor="rgba(255,255,255,0.35)"
              style={styles.input}
              autoCapitalize="words"
            />
            <View style={{ height: 10 }} />
            <PrimaryButton label="Connect camera" onPress={() => setRoute("connect")} />
          </View>

          <View style={styles.grid}>
            <MiniCard title="People detection" body="Know when people arrive, move, and leave." />
            <MiniCard title="Foot traffic" body="Track how busy your space really is." />
            <MiniCard title="Dwell time" body="See how long people stay and where." />
            <MiniCard title="Real-time activity" body="Understand what’s happening as it happens." />
          </View>

          <View style={{ height: 22 }} />
          <GhostButton label="Skip for now (demo insights)" onPress={() => setRoute("insights")} />
        </ScrollView>
      )}

      {route === "connect" && (
        <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
          <Text style={styles.h1}>Connect your camera</Text>
          <Text style={styles.p}>Add an RTSP / IP camera. We’ll analyze the feed in real time.</Text>

          <View style={styles.card}>
            <Text style={styles.cardEyebrow}>RTSP URL</Text>
            <TextInput
              value={rtspUrl}
              onChangeText={setRtspUrl}
              placeholder="rtsp://user:pass@192.168.1.10:554/stream"
              placeholderTextColor="rgba(255,255,255,0.35)"
              style={styles.input}
              autoCapitalize="none"
              autoCorrect={false}
            />
            <Text style={styles.fine}>
              Tip: if your camera doesn’t expose RTSP, you can still use NVR/IP streams.
            </Text>
            <View style={{ height: 12 }} />
            <PrimaryButton label="Connect" onPress={goInsights} />
            <View style={{ height: 10 }} />
            <GhostButton label="Back" onPress={() => setRoute("welcome")} />
          </View>
        </ScrollView>
      )}

      {route === "insights" && (
        <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
          <View style={styles.kickerRow}>
            <Text style={styles.kicker}>Dashboard</Text>
            <View style={styles.pill}>
              <View style={[styles.pillDot, { backgroundColor: connected ? "#22c55e" : "#fbbf24" }]} />
              <Text style={styles.pillText}>{connected ? "Connected" : "Demo mode"}</Text>
            </View>
          </View>
          <Text style={styles.h1}>{storeName}</Text>
          <Text style={styles.p}>Today’s summary (sample data). Replace with live ingestion/API next.</Text>

          <View style={styles.statsGrid}>
            <StatCard k="Visitors" v="124" s="↑ 9% vs yesterday" />
            <StatCard k="Occupancy" v="18" s="live estimate" />
            <StatCard k="Peak hour" v="16:00" s="highest foot traffic" />
            <StatCard k="Dwell" v="4m 12s" s="avg time in view" />
          </View>

          <View style={styles.card}>
            <Text style={styles.cardEyebrow}>Latest events</Text>
            <EventRow title="Entrance" body="Person entered · confidence 0.92" t="14:06" />
            <EventRow title="Aisle 3" body="Dwell > 2m · confidence 0.88" t="14:02" />
            <EventRow title="Checkout" body="Queue forming · occupancy ↑" t="13:58" />
          </View>

          <PrimaryButton label="Connect another camera" onPress={() => setRoute("connect")} />
          <View style={{ height: 10 }} />
          <GhostButton label="Back to start" onPress={() => setRoute("welcome")} />
        </ScrollView>
      )}
    </SafeAreaView>
  );
}

function PrimaryButton({ label, onPress }: { label: string; onPress: () => void }) {
  return (
    <TouchableOpacity onPress={onPress} activeOpacity={0.85} style={styles.btnPrimary}>
      <Text style={styles.btnPrimaryText}>{label}</Text>
    </TouchableOpacity>
  );
}

function GhostButton({ label, onPress }: { label: string; onPress: () => void }) {
  return (
    <TouchableOpacity onPress={onPress} activeOpacity={0.85} style={styles.btnGhost}>
      <Text style={styles.btnGhostText}>{label}</Text>
    </TouchableOpacity>
  );
}

function MiniCard({ title, body }: { title: string; body: string }) {
  return (
    <View style={styles.miniCard}>
      <Text style={styles.miniTitle}>{title}</Text>
      <Text style={styles.miniBody}>{body}</Text>
    </View>
  );
}

function StatCard({ k, v, s }: { k: string; v: string; s: string }) {
  return (
    <View style={styles.statCard}>
      <Text style={styles.statKey}>{k}</Text>
      <Text style={styles.statValue}>{v}</Text>
      <Text style={styles.statSub}>{s}</Text>
    </View>
  );
}

function EventRow({ title, body, t }: { title: string; body: string; t: string }) {
  return (
    <View style={styles.eventRow}>
      <View style={{ flex: 1 }}>
        <Text style={styles.eventTitle}>{title}</Text>
        <Text style={styles.eventBody}>{body}</Text>
      </View>
      <Text style={styles.eventTime}>{t}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: "#000" },
  header: {
    paddingHorizontal: 18,
    paddingTop: 14,
    paddingBottom: 10,
    borderBottomWidth: StyleSheet.hairlineWidth,
    borderBottomColor: "rgba(255,255,255,0.10)",
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },
  brandDot: {
    width: 16,
    height: 16,
    borderRadius: 4,
    backgroundColor: "#fff",
    opacity: 0.95,
  },
  brand: { color: "#fff", fontSize: 16, fontWeight: "700", letterSpacing: -0.2 },
  brandSub: { color: "rgba(255,255,255,0.58)", fontSize: 12, marginTop: 2 },
  content: { paddingHorizontal: 18, paddingVertical: 18, gap: 12 },
  h1: { color: "#fff", fontSize: 34, fontWeight: "700", letterSpacing: -0.6, lineHeight: 38 },
  p: { color: "rgba(255,255,255,0.65)", fontSize: 15, lineHeight: 22 },

  card: {
    marginTop: 8,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.10)",
    backgroundColor: "rgba(255,255,255,0.03)",
    borderRadius: 16,
    padding: 16,
    gap: 10,
  },
  cardEyebrow: {
    color: "rgba(255,255,255,0.65)",
    fontSize: 11,
    letterSpacing: 1.6,
    textTransform: "uppercase",
    fontWeight: "700",
  },
  row: { flexDirection: "row", alignItems: "flex-start", gap: 12, marginTop: 2 },
  badge: {
    width: 26,
    height: 26,
    borderRadius: 8,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.12)",
    backgroundColor: "rgba(255,255,255,0.04)",
  },
  badgeText: { color: "#fff", fontSize: 12, fontWeight: "700" },
  cardTitle: { color: "#fff", fontSize: 16, fontWeight: "700" },
  cardBody: { color: "rgba(255,255,255,0.62)", fontSize: 13, lineHeight: 19, marginTop: 2 },
  input: {
    marginTop: 4,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.12)",
    backgroundColor: "rgba(0,0,0,0.35)",
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 12,
    color: "#fff",
    fontSize: 14,
  },
  fine: { color: "rgba(255,255,255,0.55)", fontSize: 12, lineHeight: 18 },

  btnPrimary: {
    height: 46,
    borderRadius: 12,
    backgroundColor: "#fff",
    alignItems: "center",
    justifyContent: "center",
  },
  btnPrimaryText: { color: "#0b0b0b", fontSize: 14, fontWeight: "800" },
  btnGhost: {
    height: 46,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.16)",
    alignItems: "center",
    justifyContent: "center",
  },
  btnGhostText: { color: "#fff", fontSize: 14, fontWeight: "700" },

  grid: { marginTop: 8, flexDirection: "row", flexWrap: "wrap", gap: 10 },
  miniCard: {
    width: "48%",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.10)",
    backgroundColor: "rgba(255,255,255,0.03)",
    borderRadius: 16,
    padding: 12,
    gap: 6,
  },
  miniTitle: { color: "#fff", fontSize: 13, fontWeight: "800" },
  miniBody: { color: "rgba(255,255,255,0.62)", fontSize: 12, lineHeight: 17 },

  kickerRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  kicker: { color: "rgba(255,255,255,0.6)", fontSize: 12, letterSpacing: 1.6, textTransform: "uppercase", fontWeight: "800" },
  pill: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    paddingHorizontal: 10,
    height: 30,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.12)",
    backgroundColor: "rgba(255,255,255,0.03)",
  },
  pillDot: { width: 8, height: 8, borderRadius: 999 },
  pillText: { color: "rgba(255,255,255,0.82)", fontSize: 12, fontWeight: "700" },

  statsGrid: { marginTop: 6, flexDirection: "row", flexWrap: "wrap", gap: 10 },
  statCard: {
    width: "48%",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.10)",
    backgroundColor: "rgba(255,255,255,0.03)",
    borderRadius: 16,
    padding: 12,
    gap: 5,
  },
  statKey: { color: "rgba(255,255,255,0.62)", fontSize: 11, letterSpacing: 1.2, textTransform: "uppercase", fontWeight: "800" },
  statValue: { color: "#fff", fontSize: 24, fontWeight: "800", letterSpacing: -0.3 },
  statSub: { color: "rgba(255,255,255,0.55)", fontSize: 12 },

  eventRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
    paddingVertical: 12,
    borderTopWidth: StyleSheet.hairlineWidth,
    borderTopColor: "rgba(255,255,255,0.08)",
  },
  eventTitle: { color: "#fff", fontSize: 13, fontWeight: "800" },
  eventBody: { color: "rgba(255,255,255,0.60)", fontSize: 12, marginTop: 2 },
  eventTime: { color: "rgba(255,255,255,0.55)", fontSize: 12, fontWeight: "700" },
});
