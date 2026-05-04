import { useBottomTabBarHeight } from "@react-navigation/bottom-tabs";
import React from "react";
import { Image, Platform, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { WebView } from "react-native-webview";
import { router, useFocusEffect } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { BrandHeader, Card, Container, Pill, Row, Sub, Title, palette } from "../../src/components/ui";
import { mjpegPreviewUri } from "../../src/lib/previewUrl";
import { getString, StorageKeys } from "../../src/lib/storage";
import { authUserIdForApi } from "../../src/lib/previewAuth";
import { storeSlugFromName } from "../../src/lib/storeSlug";

function StatTile({ k, v, s }: { k: string; v: string; s: string }) {
  return (
    <View style={styles.statTile}>
      <Text style={styles.statKey}>{k}</Text>
      <Text style={styles.statValue}>{v}</Text>
      <Text style={styles.statSub}>{s}</Text>
    </View>
  );
}

/** Older backends may omit total_exits / paired_round_trips — infer so we show 0 not "—". */
function normalizeTodayPeople(people: unknown): {
  entriesRaw: number | null;
  exitsRaw: number | null;
  pairedVisits: number | null;
  unpairedEntries: number | null;
} {
  if (!people || typeof people !== "object") {
    return { entriesRaw: null, exitsRaw: null, pairedVisits: null, unpairedEntries: null };
  }
  const p = people as Record<string, unknown>;
  const ent =
    typeof p.entries_today === "number"
      ? p.entries_today
      : typeof p.total_people === "number"
        ? p.total_people
        : null;
  let ex =
    typeof p.exits_today === "number"
      ? p.exits_today
      : typeof p.total_exits === "number"
        ? p.total_exits
        : null;
  let paired =
    typeof p.visits_today === "number"
      ? p.visits_today
      : typeof p.paired_round_trips === "number"
        ? p.paired_round_trips
        : null;
  let unpaired = typeof p.unpaired_entries === "number" ? p.unpaired_entries : null;
  if (ent != null) {
    if (ex === null) ex = 0;
    if (paired === null) paired = Math.min(ent, ex);
    if (unpaired === null) unpaired = Math.max(0, ent - ex);
  }
  return { entriesRaw: ent, exitsRaw: ex, pairedVisits: paired, unpairedEntries: unpaired };
}

export default function DashboardScreen() {
  const [storeName, setStoreName] = React.useState<string>("My shop");
  const [rtspUrl, setRtspUrl] = React.useState<string | null>(null);
  const [backendUrl, setBackendUrl] = React.useState<string>("http://127.0.0.1:8844");
  const [board, setBoard] = React.useState<"feeds" | "traffic" | "zones">("feeds");
  const [status, setStatus] = React.useState<any | null>(null);
  /** From /api/app/bootstrap — worker stream includes counting line + detections when SHOPSIGHT_UI_STREAM=1. */
  const [workerStream, setWorkerStream] = React.useState(false);
  const [mjpegReloadKey, setMjpegReloadKey] = React.useState(0);
  const tabBarHeight = useBottomTabBarHeight();
  const insets = useSafeAreaInsets();

  React.useEffect(() => {
    (async () => {
      const s = await getString(StorageKeys.storeName);
      const u = await getString(StorageKeys.rtspUrl);
      const b = await getString(StorageKeys.backendUrl);
      if (s) setStoreName(s);
      setRtspUrl(u);
      if (b) setBackendUrl(b);
    })();
  }, []);

  React.useEffect(() => {
    let alive = true;
    const base = backendUrl.trim().replace(/\/+$/, "");
    if (!base.startsWith("http")) return;
    (async () => {
      try {
        const r = await fetch(`${base}/api/app/bootstrap`);
        const j = await r.json();
        if (!alive) return;
        setWorkerStream(Boolean(j?.streaming_ui));
      } catch {
        if (!alive) return;
        setWorkerStream(false);
      }
    })();
    return () => {
      alive = false;
    };
  }, [backendUrl]);

  const rawMjpegUrl = React.useMemo(
    () => mjpegPreviewUri(backendUrl, rtspUrl, { workerStream }),
    [backendUrl, rtspUrl, workerStream]
  );

  const syncPreviewWorker = React.useCallback(async () => {
    const u = (rtspUrl || "").trim();
    const base = backendUrl.trim().replace(/\/+$/, "");
    if (!u || !base.startsWith("http") || !workerStream) return;
    const storeName = await getString(StorageKeys.storeName);
    const setupType = await getString(StorageKeys.setupType);
    const auth_user_id = await authUserIdForApi();
    try {
      await fetch(`${base}/api/preview/config`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rtsp_url: u,
          auth_user_id,
          ...(storeName ? { store_name: storeName } : {}),
          ...(setupType ? { setup_type: setupType } : {}),
        }),
      });
      setMjpegReloadKey((k) => k + 1);
    } catch {
      /* ignore — stats may stay stale until backend has streaming enabled */
    }
  }, [backendUrl, rtspUrl, workerStream]);

  useFocusEffect(
    React.useCallback(() => {
      void syncPreviewWorker();
    }, [syncPreviewWorker]),
  );

  React.useEffect(() => {
    if (workerStream && (rtspUrl || "").trim()) void syncPreviewWorker();
  }, [workerStream, rtspUrl, syncPreviewWorker]);

  React.useEffect(() => {
    let alive = true;
    const base = backendUrl.trim().replace(/\/+$/, "");
    const tick = async () => {
      try {
        const slug = storeSlugFromName(storeName);
        const uid = await authUserIdForApi();
        const q = new URLSearchParams({ store_slug: slug, auth_user_id: uid });
        const r = await fetch(`${base}/api/status?${q.toString()}`);
        const j = await r.json();
        if (!alive) return;
        setStatus(j);
      } catch {
        if (!alive) return;
        setStatus(null);
      }
    };
    tick();
    const id = setInterval(tick, 1200);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, [backendUrl, storeName]);

  const liveFps = status?.fps_smooth ?? null;
  const peopleInFrame = status?.people_in_frame ?? null;
  const { entriesRaw, exitsRaw, pairedVisits, unpairedEntries } = React.useMemo(
    () => normalizeTodayPeople(status?.people),
    [status?.people]
  );
  const peakHour = status?.people?.peak_hour ?? null;
  const dwellSec = status?.people?.average_dwell_time_sec ?? null;
  const dwellText =
    typeof dwellSec === "number" && dwellSec > 0
      ? `${Math.floor(dwellSec / 60)}m ${Math.round(dwellSec % 60)}s`
      : "—";
  const peakText = peakHour ? String(peakHour) : "—";

  const detectionSignal = status?.detection_signal as
    | { person_confidence_ema?: number | null; ultralytics_tracker?: string | null; note?: string }
    | undefined;

  const scrollBottomPad = tabBarHeight + Math.max(insets.bottom, 8) + 12;

  return (
    <View style={{ flex: 1, backgroundColor: palette.bg }}>
      <ScrollView
        style={{ flex: 1 }}
        nestedScrollEnabled
        keyboardShouldPersistTaps="handled"
        scrollEventThrottle={16}
        contentContainerStyle={{ flexGrow: 1, paddingBottom: scrollBottomPad }}
        showsVerticalScrollIndicator={false}
      >
        {/* flex:0 avoids RN ScrollView + flex:1 child trapping gestures / shrinking scroll */}
        <Container style={{ flex: 0 }}>
          <BrandHeader
            eyebrow="Dashboard"
            right={<Pill label={rtspUrl ? "LIVE" : "DEMO"} tone={rtspUrl ? "emerald" : "amber"} />}
          />

          <View style={styles.hero}>
            <LinearGradient
              colors={["rgba(13,223,128,0.16)", "rgba(0,0,0,0.0)", "rgba(13,223,128,0.10)"]}
              start={{ x: 0.2, y: 0 }}
              end={{ x: 0.9, y: 1 }}
              style={StyleSheet.absoluteFill}
            />
            <Title>{storeName}</Title>
            <Sub>{rtspUrl ? "Connected · Real-time insights" : "Demo mode · Connect a camera for live insights"}</Sub>
            <View style={{ height: 10 }} />
            <View style={styles.quickRow}>
              <View style={styles.quickItem}>
                <Text style={styles.quickK}>FPS</Text>
                <Text style={styles.quickV}>
                  {rtspUrl ? (typeof liveFps === "number" ? liveFps.toFixed(1) : "…") : "—"}
                </Text>
              </View>
              <View style={styles.quickItem}>
                <Text style={styles.quickK}>Detections</Text>
                <Text style={styles.quickV}>
                  {rtspUrl ? (typeof peopleInFrame === "number" ? String(peopleInFrame) : "…") : "—"}
                </Text>
              </View>
              <View style={styles.quickItem}>
                <Text style={styles.quickK}>Occupancy</Text>
                <Text style={styles.quickV}>
                  {rtspUrl ? (typeof peopleInFrame === "number" ? String(peopleInFrame) : "…") : "—"}
                </Text>
              </View>
            </View>
            {rtspUrl && status?.streaming_ui && detectionSignal ? (
              <Text style={styles.detectionHint}>
                AI signal:{" "}
                {typeof detectionSignal.person_confidence_ema === "number"
                  ? `${Math.round(detectionSignal.person_confidence_ema * 100)}% avg confidence`
                  : "no people in frame yet"}{" "}
                · {detectionSignal.ultralytics_tracker ?? "tracker"}. Counting accuracy needs a labelled test run — this
                is a live quality hint only.
              </Text>
            ) : null}
          </View>

          <Card>
            <Row>
              <Text style={styles.sectionTitle}>Today</Text>
              <Pill label="SUMMARY" tone="emerald" />
            </Row>
            <Text style={styles.todayCaption}>
              Same numbers as the server database for today (UTC): when YOLO sees someone and they cross your line
              inward, that writes one entry; crossing back out writes one exit; Visits is how many full in+out pairs
              exist in that log (min of entries and exits). Live “people:” on the feed is only this frame, not the DB.
            </Text>
            <View style={styles.statGrid}>
              <StatTile
                k="Entries"
                v={entriesRaw !== null ? String(entriesRaw) : "—"}
                s="line crossings in (saved to DB)"
              />
              <StatTile
                k="Exits"
                v={exitsRaw !== null ? String(exitsRaw) : "—"}
                s="line crossings out (saved to DB)"
              />
              <StatTile
                k="Visits"
                v={pairedVisits !== null ? String(pairedVisits) : "—"}
                s={pairedVisits !== null ? "completed in+out pairs today" : "no history yet"}
              />
              <StatTile k="Peak hour" v={peakText} s="highest foot traffic" />
              <StatTile k="Dwell" v={dwellText} s="avg time in view" />
            </View>
            {typeof unpairedEntries === "number" && unpairedEntries > 0 ? (
              <Text style={styles.unpairedHint}>
                {unpairedEntries} entry cross
                {unpairedEntries === 1 ? "" : "es"} without a matching exit yet (lost detection, still inside, or
                line direction).
              </Text>
            ) : null}
          </Card>

          <Card>
            <Row>
              <Text style={styles.sectionTitle}>Boards</Text>
              <View style={styles.boardTabs}>
                <Tab label="Live feeds" active={board === "feeds"} onPress={() => setBoard("feeds")} />
                <Tab label="Traffic" active={board === "traffic"} onPress={() => setBoard("traffic")} />
                <Tab label="Zones" active={board === "zones"} onPress={() => setBoard("zones")} />
              </View>
            </Row>
            {board === "feeds" && (
              <>
                <View style={styles.feedMock}>
                  {rtspUrl ? (
                    Platform.OS === "web" ? (
                      <Image
                        key={mjpegReloadKey}
                        pointerEvents="none"
                        source={{ uri: rawMjpegUrl! }}
                        style={StyleSheet.absoluteFill}
                        resizeMode="cover"
                      />
                    ) : (
                      <WebView
                        key={mjpegReloadKey}
                        pointerEvents="none"
                        source={{ uri: rawMjpegUrl! }}
                        style={StyleSheet.absoluteFill}
                        originWhitelist={["*"]}
                        allowsInlineMediaPlayback
                        mediaPlaybackRequiresUserAction={false}
                        setSupportMultipleWindows={false}
                        javaScriptEnabled={false}
                        scrollEnabled={false}
                      />
                    )
                  ) : (
                    <LinearGradient
                      colors={["rgba(0,0,0,0.0)", "rgba(0,0,0,0.65)", "rgba(0,0,0,0.0)"]}
                      start={{ x: 0, y: 0.2 }}
                      end={{ x: 1, y: 0.9 }}
                      style={StyleSheet.absoluteFill}
                    />
                  )}
                </View>

                <TouchableOpacity onPress={() => router.push("/(tabs)/live")} activeOpacity={0.85} style={styles.fullscreenBtn}>
                  <Text style={styles.fullscreenBtnText}>Open fullscreen live view</Text>
                </TouchableOpacity>
              </>
            )}
            {board === "traffic" && (
              <Text style={styles.tabEmpty}>Traffic breakdown will appear when events are recorded.</Text>
            )}
            {board === "zones" && (
              <Text style={styles.tabEmpty}>Zone metrics will appear when zones are configured.</Text>
            )}
          </Card>

          {!rtspUrl ? (
            <Card>
              <Row>
                <Text style={styles.sectionTitle}>Next</Text>
                <Pill label="SETUP" tone="neutral" />
              </Row>
              <View style={{ gap: 8 }}>
                <View style={styles.nextItem}>
                  <Text style={styles.nextK}>Connect a camera</Text>
                  <Text style={styles.nextV}>Open the Settings tab below, then connect your camera.</Text>
                </View>
              </View>
            </Card>
          ) : null}
        </Container>
      </ScrollView>
    </View>
  );
}

function Tab({ label, active, onPress }: { label: string; active: boolean; onPress: () => void }) {
  return (
    <TouchableOpacity onPress={onPress} activeOpacity={0.85} style={[styles.tab, active ? styles.tabOn : styles.tabOff]}>
      <Text style={[styles.tabText, active ? styles.tabTextOn : styles.tabTextOff]}>{label}</Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  sectionTitle: { color: "#fff", fontSize: 14, fontWeight: "900" },
  todayCaption: {
    marginTop: 6,
    color: "rgba(255,255,255,0.50)",
    fontSize: 11,
    lineHeight: 16,
    fontWeight: "600",
  },
  sectionMeta: { color: "rgba(255,255,255,0.55)", fontSize: 11, fontWeight: "800", letterSpacing: 1.2, textTransform: "uppercase" },

  hero: {
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.10)",
    backgroundColor: "rgba(255,255,255,0.02)",
    borderRadius: 18,
    padding: 16,
    overflow: "hidden",
    gap: 6,
  },
  quickRow: { flexDirection: "row", gap: 10 },
  quickItem: { flex: 1, borderWidth: 1, borderColor: "rgba(255,255,255,0.10)", backgroundColor: "rgba(0,0,0,0.30)", borderRadius: 14, padding: 12, gap: 4 },
  quickK: { color: "rgba(255,255,255,0.55)", fontSize: 11, fontWeight: "900", letterSpacing: 1.2, textTransform: "uppercase" },
  quickV: { color: "#fff", fontSize: 18, fontWeight: "900", letterSpacing: -0.2 },
  detectionHint: {
    marginTop: 4,
    color: "rgba(255,255,255,0.48)",
    fontSize: 11,
    lineHeight: 16,
    fontWeight: "600",
  },

  statGrid: { flexDirection: "row", flexWrap: "wrap", gap: 10, marginTop: 6 },
  statTile: {
    width: "48%",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.10)",
    backgroundColor: "rgba(0,0,0,0.35)",
    borderRadius: 14,
    padding: 12,
    gap: 5,
  },
  statKey: { color: "rgba(255,255,255,0.60)", fontSize: 11, fontWeight: "900", letterSpacing: 1.2, textTransform: "uppercase" },
  statValue: { color: "#fff", fontSize: 24, fontWeight: "900", letterSpacing: -0.4 },
  statSub: { color: "rgba(255,255,255,0.55)", fontSize: 12 },
  unpairedHint: {
    marginTop: 10,
    color: "rgba(252,211,77,0.85)",
    fontSize: 11,
    lineHeight: 16,
    fontWeight: "600",
  },

  tabEmpty: { marginTop: 12, color: "rgba(255,255,255,0.52)", fontSize: 13, lineHeight: 18 },
  fullscreenBtn: {
    marginTop: 10,
    height: 44,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(13,223,128,0.35)",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "rgba(13,223,128,0.06)",
  },
  fullscreenBtnText: { color: "rgba(158,255,214,0.95)", fontSize: 13, fontWeight: "900" },

  boardTabs: { flexDirection: "row", gap: 8, alignItems: "center" },
  tab: { height: 30, paddingHorizontal: 10, borderRadius: 999, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  tabOn: { borderColor: "rgba(13,223,128,0.30)", backgroundColor: "rgba(13,223,128,0.08)" },
  tabOff: { borderColor: "rgba(255,255,255,0.12)", backgroundColor: "rgba(255,255,255,0.03)" },
  tabText: { fontSize: 12, fontWeight: "900" },
  tabTextOn: { color: "rgba(158,255,214,0.95)" },
  tabTextOff: { color: "rgba(255,255,255,0.72)" },

  feedMock: {
    marginTop: 10,
    borderRadius: 16,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: "rgba(13,223,128,0.26)",
    backgroundColor: "rgba(2,6,23,0.65)",
    height: 190,
  },

  nextItem: { borderWidth: 1, borderColor: "rgba(255,255,255,0.10)", backgroundColor: "rgba(0,0,0,0.30)", borderRadius: 14, padding: 12 },
  nextK: { color: "#fff", fontSize: 13, fontWeight: "900" },
  nextV: { color: "rgba(255,255,255,0.60)", fontSize: 12, marginTop: 2, lineHeight: 17 },
});

