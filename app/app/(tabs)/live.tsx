import React from "react";
import { Image, Platform, Pressable, StyleSheet, Text, View } from "react-native";
import { WebView } from "react-native-webview";
import { router, useFocusEffect } from "expo-router";
import { BrandHeader, Container, Pill, palette } from "../../src/components/ui";
import { mjpegPreviewUri } from "../../src/lib/previewUrl";
import { authUserIdForApi } from "../../src/lib/previewAuth";
import { getString, StorageKeys } from "../../src/lib/storage";

export default function LiveViewScreen() {
  const [rtspUrl, setRtspUrl] = React.useState<string | null>(null);
  const [backendUrl, setBackendUrl] = React.useState<string>("http://127.0.0.1:8844");
  const [workerStream, setWorkerStream] = React.useState(false);
  const [mjpegReloadKey, setMjpegReloadKey] = React.useState(0);

  React.useEffect(() => {
    (async () => {
      const u = await getString(StorageKeys.rtspUrl);
      const b = await getString(StorageKeys.backendUrl);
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

  const syncPreviewWorker = React.useCallback(async () => {
    const u = (rtspUrl || "").trim();
    const base = backendUrl.trim().replace(/\/+$/, "");
    if (!u || !base.startsWith("http") || !workerStream) return;
    try {
      const auth_user_id = await authUserIdForApi();
      await fetch(`${base}/api/preview/config`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rtsp_url: u, auth_user_id }),
      });
      setMjpegReloadKey((k) => k + 1);
    } catch {
      /* ignore */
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

  const src = mjpegPreviewUri(backendUrl, rtspUrl, { workerStream });

  return (
    <View style={{ flex: 1, backgroundColor: palette.bg }}>
      <Container style={{ flex: 0 }}>
        <BrandHeader
          eyebrow="Live"
          right={
            <View style={{ flexDirection: "row", alignItems: "center", gap: 8 }}>
              <Pill label={rtspUrl ? "LIVE" : "DEMO"} tone={rtspUrl ? "emerald" : "amber"} />
              <Pressable onPress={() => router.back()} style={({ pressed }) => [pressed ? { opacity: 0.9 } : null]}>
                <Text style={styles.back}>Close</Text>
              </Pressable>
            </View>
          }
        />

        <View style={styles.stage}>
          {src ? (
            Platform.OS === "web" ? (
              <Image pointerEvents="none" source={{ uri: src }} style={StyleSheet.absoluteFill} resizeMode="cover" />
            ) : (
              <WebView
                key={mjpegReloadKey}
                pointerEvents="none"
                source={{ uri: src }}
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
            <View style={styles.empty}>
              <Text style={styles.emptyTitle}>No camera yet</Text>
              <Text style={styles.emptyBody}>Connect an RTSP stream in setup to see a live feed.</Text>
              <View style={{ height: 10 }} />
              <Pressable
                onPress={() => router.push("/(setup)/camera")}
                style={({ pressed }) => [styles.cta, pressed ? { opacity: 0.9 } : null]}
              >
                <Text style={styles.ctaText}>Connect camera</Text>
              </Pressable>
            </View>
          )}
        </View>
      </Container>
    </View>
  );
}

const styles = StyleSheet.create({
  stage: {
    marginTop: 10,
    height: 520,
    borderRadius: 18,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: "rgba(13,223,128,0.26)",
    backgroundColor: "rgba(2,6,23,0.65)",
  },
  back: { color: "rgba(255,255,255,0.80)", fontWeight: "900", fontSize: 12 },
  empty: { flex: 1, alignItems: "center", justifyContent: "center", padding: 18, gap: 6 },
  emptyTitle: { color: "#fff", fontSize: 18, fontWeight: "900" },
  emptyBody: { color: "rgba(255,255,255,0.62)", fontSize: 13, textAlign: "center", lineHeight: 18 },
  cta: { height: 44, borderRadius: 12, backgroundColor: palette.emerald, alignItems: "center", justifyContent: "center", paddingHorizontal: 14 },
  ctaText: { color: "#04150d", fontSize: 13, fontWeight: "900" },
});

