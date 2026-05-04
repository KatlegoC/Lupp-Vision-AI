import { router } from "expo-router";
import React from "react";
import type { GestureResponderEvent } from "react-native";
import {
  ActivityIndicator,
  Image,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import {
  BrandHeader,
  ButtonGhost,
  ButtonPrimary,
  Card,
  Container,
  Pill,
  Screen,
  Sub,
  Title,
} from "../../src/components/ui";
import type { CameraSlot } from "../../src/lib/cameras";
import { loadCameraSlots } from "../../src/lib/cameras";
import { countingLineContextMessage } from "../../src/lib/setupCopy";
import { authUserIdForApi } from "../../src/lib/previewAuth";
import { getString, StorageKeys } from "../../src/lib/storage";

type Pt = { x: number; y: number };

function touchToIntrinsic(
  tx: number,
  ty: number,
  boxW: number,
  boxH: number,
  iw: number,
  ih: number
): Pt | null {
  const lx = Number(tx);
  const ly = Number(ty);
  if (!Number.isFinite(lx) || !Number.isFinite(ly)) return null;
  if (boxW <= 0 || boxH <= 0 || iw <= 0 || ih <= 0) return null;
  const scale = Math.min(boxW / iw, boxH / ih);
  if (!Number.isFinite(scale) || scale <= 0) return null;
  const dw = iw * scale;
  const dh = ih * scale;
  const ox = (boxW - dw) / 2;
  const oy = (boxH - dh) / 2;
  let px = (lx - ox) / scale;
  let py = (ly - oy) / scale;
  px = Math.max(0, Math.min(iw - 1, px));
  py = Math.max(0, Math.min(ih - 1, py));
  if (!Number.isFinite(px) || !Number.isFinite(py)) return null;
  return { x: px, y: py };
}

function fmtApiDetail(detail: unknown): string {
  if (typeof detail === "string") return detail;
  if (!Array.isArray(detail)) return "Request failed";
  const parts = detail.map((item) => {
    if (!item || typeof item !== "object") return null;
    const o = item as Record<string, unknown>;
    const loc = Array.isArray(o.loc) ? o.loc.join(".") : "";
    const msg = typeof o.msg === "string" ? o.msg : "";
    return loc && msg ? `${loc}: ${msg}` : msg || null;
  });
  return parts.filter(Boolean).join("; ") || "Invalid request";
}

function pointsAreValid(pa: Pt | null, pb: Pt | null): boolean {
  if (!pa || !pb) return false;
  return [pa.x, pa.y, pb.x, pb.y].every((v) => typeof v === "number" && Number.isFinite(v));
}

function lineSegmentStyle(p1: Pt, p2: Pt) {
  const dx = p2.x - p1.x;
  const dy = p2.y - p1.y;
  const length = Math.sqrt(dx * dx + dy * dy);
  const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
  return {
    position: "absolute" as const,
    left: (p1.x + p2.x) / 2 - length / 2,
    top: (p1.y + p2.y) / 2 - 2,
    width: length,
    height: 4,
    backgroundColor: "rgba(236,72,153,0.95)",
    transform: [{ rotate: `${angle}deg` }] as const,
  };
}

async function syncPreviewStream(base: string, rtsp: string): Promise<void> {
  const storeName = await getString(StorageKeys.storeName);
  const setupType = await getString(StorageKeys.setupType);
  const auth_user_id = await authUserIdForApi();
  await fetch(`${base}/api/preview/config`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      rtsp_url: rtsp.trim(),
      auth_user_id,
      ...(storeName?.trim() ? { store_name: storeName.trim() } : {}),
      ...(setupType?.trim() ? { setup_type: setupType.trim() } : {}),
    }),
  }).catch(() => {});
}

export default function CountingLineScreen() {
  const [backendUrl, setBackendUrl] = React.useState("");
  const [setupType, setSetupType] = React.useState<string | null>(null);
  const [cameras, setCameras] = React.useState<CameraSlot[]>([]);
  const [activeId, setActiveId] = React.useState<string | null>(null);
  const activeCam = cameras.find((c) => c.id === activeId) ?? null;
  const rtspUrl = (activeCam?.rtspUrl ?? "").trim();

  const [snapUri, setSnapUri] = React.useState<string | null>(null);
  const [refW, setRefW] = React.useState(0);
  const [refH, setRefH] = React.useState(0);
  /** Decoded pixel size from Image onLoad — matches resizeMode="contain" better than stream headers alone. */
  const [imgNatural, setImgNatural] = React.useState({ w: 0, h: 0 });
  /** Width of the preview strip from onLayout (reliable). Inner height is derived — avoids aspectRatio shells reporting h=0. */
  const [previewWrapW, setPreviewWrapW] = React.useState(0);
  const shellRef = React.useRef<View>(null);
  const [step, setStep] = React.useState<0 | 1 | 2>(0);
  const [a, setA] = React.useState<Pt | null>(null);
  const [b, setB] = React.useState<Pt | null>(null);
  /** Finger positions in the preview box (same space as Pressable locationX/Y) — always shown. */
  const [tapA, setTapA] = React.useState<Pt | null>(null);
  const [tapB, setTapB] = React.useState<Pt | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  /** Latest taps — avoids stale reads when saving (JSON drops NaN → backend sees null). */
  const pointsRef = React.useRef<{ a: Pt | null; b: Pt | null }>({ a: null, b: null });
  pointsRef.current = { a, b };

  React.useEffect(() => {
    (async () => {
      const b = (await getString(StorageKeys.backendUrl)) ?? "";
      const st = await getString(StorageKeys.setupType);
      const slots = await loadCameraSlots();
      setBackendUrl(b);
      setSetupType(st);
      setCameras(slots);
      const firstLive = slots.find((s) => s.rtspUrl.trim());
      setActiveId(firstLive?.id ?? slots[0]?.id ?? null);
    })();
  }, []);

  const loadSnapshot = React.useCallback(async () => {
    const base = backendUrl.trim().replace(/\/+$/, "");
    const url = rtspUrl.trim();
    if (!base.startsWith("http") || !url) {
      setError("Missing backend URL or camera stream. Go back and add at least one RTSP URL.");
      setLoading(false);
      setSnapUri(null);
      return;
    }
    setLoading(true);
    setError(null);
    setSnapUri(null);
    setStep(0);
    setA(null);
    setB(null);
    setTapA(null);
    setTapB(null);
    try {
      await syncPreviewStream(base, url);
      const snapPath = `${base}/api/camera/snapshot.jpg?rtsp_url=${encodeURIComponent(url)}`;
      const res = await fetch(snapPath);
      if (!res.ok) {
        const j = await res.json().catch(() => ({}));
        throw new Error(fmtApiDetail(j.detail) || `Snapshot failed (${res.status})`);
      }
      const w = parseInt(res.headers.get("X-Frame-Width") || "0", 10);
      const h = parseInt(res.headers.get("X-Frame-Height") || "0", 10);
      setRefW(w);
      setRefH(h);
      setImgNatural({ w: 0, h: 0 });
      setSnapUri(`${snapPath}&cb=${Date.now()}`);
      setStep(0);
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e);
      setError(msg || "Could not load snapshot.");
    } finally {
      setLoading(false);
    }
  }, [backendUrl, rtspUrl]);

  React.useEffect(() => {
    if (!backendUrl || !activeId || !rtspUrl) return;
    loadSnapshot();
  }, [backendUrl, activeId, rtspUrl, loadSnapshot]);

  const applyTapAt = React.useCallback(
    (lx: number, ly: number, boxW: number, boxH: number, iw: number, ih: number) => {
      if (!snapUri || iw <= 0 || ih <= 0 || boxW <= 0 || boxH <= 0) return;
      const p = touchToIntrinsic(lx, ly, boxW, boxH, iw, ih);
      if (!p) {
        setError("Could not read that tap — try again or reload the snapshot.");
        return;
      }
      setError(null);
      const layoutPt = { x: lx, y: ly };
      if (step === 0) {
        setA(p);
        setTapA(layoutPt);
        setB(null);
        setTapB(null);
        setStep(1);
        return;
      }
      if (step === 1) {
        setB(p);
        setTapB(layoutPt);
        setStep(2);
      }
    },
    [snapUri, step]
  );

  /** onPress often omits locationX/Y on some builds; onPressIn + page fallback fixes “tap on image” misreads. */
  const onPressInCanvas = React.useCallback(
    (ev: GestureResponderEvent) => {
      const iw = imgNatural.w > 0 && imgNatural.h > 0 ? imgNatural.w : refW;
      const ih = imgNatural.w > 0 && imgNatural.h > 0 ? imgNatural.h : refH;
      const boxW = previewWrapW;
      const boxH = boxW > 0 && iw > 0 && ih > 0 ? Math.max(120, Math.round((boxW * ih) / iw)) : 0;
      if (!snapUri || iw <= 0 || ih <= 0 || boxW <= 0 || boxH <= 0) return;

      const ne = ev.nativeEvent;
      const lx0 = ne.locationX;
      const ly0 = ne.locationY;
      if (Number.isFinite(lx0) && Number.isFinite(ly0)) {
        applyTapAt(lx0, ly0, boxW, boxH, iw, ih);
        return;
      }
      const pageX = ne.pageX;
      const pageY = ne.pageY;
      const shell = shellRef.current;
      if (shell && Number.isFinite(pageX) && Number.isFinite(pageY)) {
        shell.measureInWindow((sx, sy) => {
          applyTapAt(pageX - sx, pageY - sy, boxW, boxH, iw, ih);
        });
        return;
      }
      setError("Could not read tap position. Reload the snapshot and try again.");
    },
    [applyTapAt, imgNatural.h, imgNatural.w, previewWrapW, refH, refW, snapUri]
  );

  const resetTaps = () => {
    setA(null);
    setB(null);
    setTapA(null);
    setTapB(null);
    setStep(0);
  };

  const saveLine = async () => {
    const base = backendUrl.trim().replace(/\/+$/, "");
    const url = rtspUrl.trim();
    const pa = pointsRef.current.a;
    const pb = pointsRef.current.b;
    const iw = imgNatural.w > 0 && imgNatural.h > 0 ? imgNatural.w : refW;
    const ih = imgNatural.w > 0 && imgNatural.h > 0 ? imgNatural.h : refH;
    if (!pointsAreValid(pa, pb) || iw < 1 || ih < 1 || !url) {
      setError("Tap twice on the video to place both ends of the line, then save.");
      resetTaps();
      return;
    }
    const dx = pb.x - pa.x;
    const dy = pb.y - pa.y;
    if (Math.sqrt(dx * dx + dy * dy) < 8) {
      setError("Line is too short — tap two points farther apart.");
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await syncPreviewStream(base, url);
      const payload = {
        rtsp_url: url,
        ax: pa.x,
        ay: pa.y,
        bx: pb.x,
        by: pb.y,
        ref_width: iw,
        ref_height: ih,
        entry_on_positive_cross: true,
      };
      const res = await fetch(`${base}/api/camera/line`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const j = await res.json().catch(() => ({}));
      if (!res.ok || !j.ok) {
        throw new Error(fmtApiDetail(j.detail) || "Could not save line");
      }
      // Point the preview worker back at the primary (first saved) camera for the dashboard.
      const slots = await loadCameraSlots();
      const primaryRtsp = slots.map((s) => s.rtspUrl.trim()).find((u) => u.length > 0) ?? "";
      if (primaryRtsp) {
        await syncPreviewStream(base, primaryRtsp);
      }
      router.replace("/(tabs)/dashboard");
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e);
      setError(msg);
    } finally {
      setSaving(false);
    }
  };

  const skip = () => router.replace("/(tabs)/dashboard");

  const venueHint = countingLineContextMessage(setupType);
  const hint =
    step === 0
      ? "Tap where the counting line should start (for example one side of the doorway)."
      : step === 1
        ? "Tap where it should end (the other side of the path)."
        : "Happy with it? Save, or Retap to place both points again.";

  const usableCameras = cameras.filter((c) => c.rtspUrl.trim());

  const intrinsicW = imgNatural.w > 0 ? imgNatural.w : refW;
  const intrinsicH = imgNatural.h > 0 ? imgNatural.h : refH;
  const previewBoxH =
    previewWrapW > 0 && intrinsicW > 0 && intrinsicH > 0
      ? Math.max(120, Math.round((previewWrapW * intrinsicH) / intrinsicW))
      : 0;
  const previewShellH = previewWrapW > 0 ? (previewBoxH > 0 ? previewBoxH : 220) : 220;

  return (
    <Screen>
      <Container>
        <BrandHeader eyebrow="Setup" />
        <Title>Draw counting line</Title>
        <Sub>{venueHint}</Sub>
        <Text style={[styles.fine, { marginTop: 10 }]}>
          When someone crosses this line, Lupp Vision AI detects people on camera and counts that visit. Draw it once for each camera stream you use below.
        </Text>

        <Card>
          {usableCameras.length === 0 ? (
            <Text style={styles.error}>
              No RTSP URLs found. Go back to camera setup and add at least one stream, or paste the URL you tested successfully.
            </Text>
          ) : null}

          {usableCameras.length > 1 ? (
            <View style={{ marginBottom: 10 }}>
              <Text style={styles.label}>Which camera?</Text>
              <Text style={[styles.fine, { marginBottom: 8 }]}>
                Calibrate each stream that feeds your dashboard. Pick the entrance (or till) camera first if you use more than one.
              </Text>
              <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                <View style={{ flexDirection: "row", flexWrap: "wrap", alignItems: "center" }}>
                  {usableCameras.map((cam) => {
                    const sel = cam.id === activeId;
                    return (
                      <Pressable
                        key={cam.id}
                        onPress={() => {
                          setActiveId(cam.id);
                          resetTaps();
                        }}
                        style={[styles.chip, sel ? styles.chipOn : styles.chipOff]}
                      >
                        <Text style={[styles.chipText, sel && styles.chipTextOn]}>{cam.name.trim() || "Camera"}</Text>
                      </Pressable>
                    );
                  })}
                </View>
              </ScrollView>
            </View>
          ) : null}

          <View style={{ flexDirection: "row", alignItems: "center", flexWrap: "wrap" }}>
            <View style={{ marginRight: 8 }}>
              <Pill label={step >= 2 ? "READY" : step === 1 ? "POINT B" : "POINT A"} tone="emerald" />
            </View>
            <Text style={[styles.fine, { flex: 1 }]}>{hint}</Text>
          </View>

          <View
            style={styles.previewWrap}
            onLayout={(e) => {
              const w = Math.round(e.nativeEvent.layout.width);
              if (w > 0) setPreviewWrapW((prev) => (prev === w ? prev : w));
            }}
          >
            {loading ? (
              <View style={styles.loader}>
                <ActivityIndicator color="#a7f3d0" />
                <Text style={styles.fine}>Grabbing frame from this camera…</Text>
              </View>
            ) : snapUri ? (
              <View ref={shellRef} style={[styles.videoShell, { height: previewShellH }]}>
                {/* Image must not steal touches — overlay handles taps. */}
                <Image
                  pointerEvents="none"
                  source={{ uri: snapUri }}
                  style={StyleSheet.absoluteFillObject}
                  resizeMode="contain"
                  onLoad={(e) => {
                    const src = e.nativeEvent.source as { width?: number; height?: number } | undefined;
                    const w = typeof src?.width === "number" ? src.width : 0;
                    const h = typeof src?.height === "number" ? src.height : 0;
                    if (w > 0 && h > 0) setImgNatural({ w, h });
                  }}
                  onError={() => {
                    setSnapUri(null);
                    setError(
                      "Could not show the snapshot image. On a phone, use your computer's LAN IP for the backend (not 127.0.0.1). Reload after fixing."
                    );
                  }}
                />
                <TouchableOpacity
                  style={styles.hitLayer}
                  activeOpacity={1}
                  onPressIn={onPressInCanvas}
                  accessibilityLabel="Camera preview — tap to place line points"
                  accessibilityRole="button"
                />
                <View pointerEvents="none" style={[StyleSheet.absoluteFillObject, styles.drawLayer]}>
                  {tapA ? (
                    <View style={[styles.dotRing, { left: tapA.x - 18, top: tapA.y - 18 }]}>
                      <View style={styles.dotCore} />
                    </View>
                  ) : null}
                  {tapB ? (
                    <View style={[styles.dotRing, { left: tapB.x - 18, top: tapB.y - 18 }]}>
                      <View style={styles.dotCore} />
                    </View>
                  ) : null}
                  {tapA && tapB && Math.hypot(tapB.x - tapA.x, tapB.y - tapA.y) > 2 ? (
                    <View style={lineSegmentStyle(tapA, tapB)} />
                  ) : null}
                </View>
              </View>
            ) : (
              <View style={styles.loader}>
                <Text style={styles.error}>{error || "No image yet."}</Text>
              </View>
            )}
          </View>

          {error && snapUri ? <Text style={styles.error}>{error}</Text> : null}
          {intrinsicW > 0 && intrinsicH > 0 ? (
            <Text style={[styles.fine, { marginTop: 6 }]}>
              Frame {intrinsicW}×{intrinsicH}px — saved for this camera. If the stream resolution changes, reload and redraw once.
            </Text>
          ) : null}

          <ButtonPrimary
            label={saving ? "Saving…" : "Save counting line"}
            onPress={saveLine}
            disabled={
              step < 2 ||
              saving ||
              loading ||
              !snapUri ||
              !pointsAreValid(a, b) ||
              previewWrapW <= 0 ||
              previewBoxH <= 0
            }
          />
          <ButtonGhost label="Retap both points" onPress={resetTaps} disabled={loading || !snapUri} />
          <ButtonGhost label="Reload snapshot" onPress={loadSnapshot} disabled={loading || !rtspUrl} />
          <ButtonGhost
            label="Skip — use default line from backend settings"
            onPress={skip}
            disabled={saving}
          />
          <ButtonGhost label="Back" onPress={() => router.back()} />
        </Card>
      </Container>
    </Screen>
  );
}

const styles = StyleSheet.create({
  label: { color: "rgba(255,255,255,0.62)", fontSize: 12, fontWeight: "800", marginTop: 2 },
  fine: { color: "rgba(255,255,255,0.55)", fontSize: 12, lineHeight: 18 },
  error: { color: "#fca5a5", fontSize: 12, fontWeight: "700", marginTop: 6 },
  previewWrap: {
    marginTop: 10,
    borderRadius: 14,
    overflow: "hidden",
    backgroundColor: "rgba(255,255,255,0.06)",
    minHeight: 220,
  },
  loader: {
    minHeight: 220,
    justifyContent: "center",
    alignItems: "center",
    gap: 10,
    paddingVertical: 24,
  },
  videoShell: {
    width: "100%",
    alignSelf: "stretch",
    borderRadius: 12,
    overflow: "hidden",
    backgroundColor: "rgba(0,0,0,0.35)",
    position: "relative",
  },
  /** Full-area touch target above the image (image has pointerEvents none). */
  hitLayer: {
    ...StyleSheet.absoluteFillObject,
    zIndex: 2,
  },
  drawLayer: { zIndex: 3 },
  chip: {
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: 999,
    marginRight: 8,
    marginBottom: 6,
    borderWidth: 1,
  },
  chipOff: { borderColor: "rgba(255,255,255,0.25)", backgroundColor: "transparent" },
  chipOn: { borderColor: "rgba(52,211,153,0.9)", backgroundColor: "rgba(52,211,153,0.15)" },
  chipText: { color: "rgba(255,255,255,0.7)", fontSize: 13, fontWeight: "700" },
  chipTextOn: { color: "#a7f3d0" },
  dotRing: {
    position: "absolute",
    width: 36,
    height: 36,
    borderRadius: 18,
    borderWidth: 3,
    borderColor: "rgba(236,72,153,0.95)",
    backgroundColor: "rgba(0,0,0,0.35)",
    alignItems: "center",
    justifyContent: "center",
  },
  dotCore: {
    width: 12,
    height: 12,
    borderRadius: 6,
    backgroundColor: "#34d399",
    borderWidth: 2,
    borderColor: "#042f2e",
  },
});
