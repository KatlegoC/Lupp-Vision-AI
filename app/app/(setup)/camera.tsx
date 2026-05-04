import { router } from "expo-router";
import React from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import {
  BrandHeader,
  ButtonGhost,
  ButtonPrimary,
  Card,
  Container,
  FocusableInput,
  Pill,
  Screen,
  Sub,
  Title,
} from "../../src/components/ui";
import type { CameraSlot } from "../../src/lib/cameras";
import { createCameraSlot, loadCameraSlots, saveCameraSlots } from "../../src/lib/cameras";
import { authUserIdForApi } from "../../src/lib/previewAuth";
import { getString, setString, StorageKeys } from "../../src/lib/storage";

export default function CameraSetupScreen() {
  const [storeName, setStoreName] = React.useState("My shop");
  const [cameras, setCameras] = React.useState<CameraSlot[]>([createCameraSlot("Camera 1")]);
  const [backendUrl, setBackendUrl] = React.useState("http://127.0.0.1:8844");
  const [error, setError] = React.useState<string | null>(null);
  const [testState, setTestState] = React.useState<{ ok: boolean; msg: string } | null>(null);
  const [testingId, setTestingId] = React.useState<string | null>(null);
  const [saving, setSaving] = React.useState(false);

  React.useEffect(() => {
    (async () => {
      const savedBackend = await getString(StorageKeys.backendUrl);
      if (savedBackend) setBackendUrl(savedBackend);
      const loaded = await loadCameraSlots();
      if (loaded.length) setCameras(loaded);
    })();
  }, []);

  const updateCam = (id: string, patch: Partial<Pick<CameraSlot, "name" | "rtspUrl">>) => {
    setCameras((prev) => prev.map((c) => (c.id === id ? { ...c, ...patch } : c)));
  };

  const addCamera = () => {
    setCameras((prev) => [...prev, createCameraSlot(`Camera ${prev.length + 1}`)]);
  };

  const removeCamera = (id: string) => {
    setCameras((prev) => (prev.length <= 1 ? prev : prev.filter((c) => c.id !== id)));
  };

  const testCameraRow = async (slot: CameraSlot) => {
    setError(null);
    setTestState(null);
    const url = slot.rtspUrl.trim();
    if (!url) {
      setError("Enter an RTSP URL for this camera before testing.");
      return;
    }
    const base = backendUrl.trim().replace(/\/+$/, "");
    if (!base.startsWith("http")) {
      setError("Backend URL should start with http:// or https://");
      return;
    }
    try {
      setTestingId(slot.id);
      await setString(StorageKeys.backendUrl, base);
      const r = await fetch(`${base}/api/camera/test`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rtsp_url: url }),
      });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || !j.ok) {
        const baseMsg = j.error || j.detail || "Camera test failed";
        const hint = j.hint ? `\n\n${j.hint}` : "";
        setTestState({ ok: false, msg: `${slot.name}: ${baseMsg}${hint}` });
        return;
      }
      const dims = j.width && j.height ? ` · ${j.width}×${j.height}` : "";
      setTestState({
        ok: true,
        msg: `${slot.name}: connected · frames ${j.frames_read ?? "?"}${dims}`,
      });
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : String(e);
      setTestState({ ok: false, msg: `${slot.name}: ${msg || "Network error"}` });
    } finally {
      setTestingId(null);
    }
  };

  const finish = async () => {
    setError(null);
    if (!storeName.trim()) {
      setError("Enter a name for your space.");
      return;
    }
    const b = backendUrl.trim().replace(/\/+$/, "");
    try {
      setSaving(true);
      await setString(StorageKeys.storeName, storeName.trim());
      await saveCameraSlots(cameras);
      const primaryStream = cameras.map((c) => c.rtspUrl.trim()).find((u) => u.length > 0) ?? "";
      await setString(StorageKeys.rtspUrl, primaryStream);
      if (b) await setString(StorageKeys.backendUrl, b);
      if (primaryStream && b) {
        const setupType = await getString(StorageKeys.setupType);
        const auth_user_id = await authUserIdForApi();
        await fetch(`${b}/api/preview/config`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            rtsp_url: primaryStream,
            store_name: storeName.trim(),
            auth_user_id,
            ...(setupType ? { setup_type: setupType } : {}),
          }),
        }).catch(() => {});
      }
      if (primaryStream && b) {
        router.replace("/(setup)/counting-line");
      } else {
        router.replace("/(tabs)/dashboard");
      }
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Could not finish setup. Try again.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Screen>
      <ScrollView contentContainerStyle={{ paddingBottom: 32 }} keyboardShouldPersistTaps="handled">
        <Container>
          <BrandHeader eyebrow="Setup" />
          <Title>Connect cameras</Title>
          <Sub>Add one or more RTSP streams, or skip and use demo data on the dashboard.</Sub>

          <Card>
            <Text style={styles.label}>Space name</Text>
            <FocusableInput
              value={storeName}
              onChangeText={setStoreName}
              autoCapitalize="words"
              placeholder="e.g. Lupp Downtown"
            />

            <Text style={styles.label}>Backend URL</Text>
            <FocusableInput
              value={backendUrl}
              onChangeText={setBackendUrl}
              autoCapitalize="none"
              autoCorrect={false}
              placeholder="http://192.168.1.5:8844"
            />
            <Text style={styles.fine}>
              On your phone, use your computer&apos;s LAN address (example above) — not 127.0.0.1 — so this device can reach your Lupp Vision AI server.
            </Text>

            <Text style={[styles.label, { marginTop: 10 }]}>Cameras</Text>
            <Text style={styles.fine}>
              Name each camera (e.g. &quot;Front door&quot;, &quot;Till&quot;) so you can pick the right one when drawing counting lines.
            </Text>

            {cameras.map((cam, idx) => (
              <View key={cam.id} style={styles.camBlock}>
                <Text style={styles.camHead}>{cam.name.trim() || `Camera ${idx + 1}`}</Text>
                <FocusableInput
                  value={cam.name}
                  onChangeText={(t) => updateCam(cam.id, { name: t })}
                  autoCapitalize="words"
                  placeholder="Camera label"
                />
                <FocusableInput
                  value={cam.rtspUrl}
                  onChangeText={(t) => updateCam(cam.id, { rtspUrl: t })}
                  autoCapitalize="none"
                  autoCorrect={false}
                  placeholder="rtsp://user:pass@192.168.1.10:554/stream"
                />
                <View style={styles.camActions}>
                  <ButtonGhost
                    label={testingId === cam.id ? "Testing…" : "Test this camera"}
                    onPress={() => testCameraRow(cam)}
                  />
                  <ButtonGhost label="Remove" onPress={() => removeCamera(cam.id)} disabled={cameras.length <= 1} />
                </View>
              </View>
            ))}

            <ButtonGhost label="Add another camera" onPress={addCamera} />

            {testState ? (
              <View style={{ marginTop: 8 }}>
                <Pill label={testState.ok ? "PASS" : "FAIL"} tone={testState.ok ? "emerald" : "amber"} />
                <Text style={[styles.fine, { marginTop: 6 }]}>{testState.msg}</Text>
              </View>
            ) : null}

            {error ? <Text style={styles.error}>{error}</Text> : null}

            <ButtonPrimary label={saving ? "Saving…" : "Finish setup"} onPress={finish} />
            <ButtonGhost label={saving ? "Saving…" : "Skip (demo dashboard)"} onPress={finish} />
          </Card>

          <ButtonGhost label="Back" onPress={() => router.back()} />
        </Container>
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  label: { color: "rgba(255,255,255,0.62)", fontSize: 12, fontWeight: "800", marginTop: 2 },
  fine: { color: "rgba(255,255,255,0.55)", fontSize: 12, lineHeight: 18 },
  error: { color: "#fca5a5", fontSize: 12, fontWeight: "700", marginTop: 8 },
  camBlock: {
    marginTop: 12,
    paddingTop: 12,
    borderTopWidth: StyleSheet.hairlineWidth,
    borderTopColor: "rgba(255,255,255,0.12)",
  },
  camHead: {
    color: "rgba(255,255,255,0.85)",
    fontSize: 13,
    fontWeight: "800",
    marginBottom: 6,
  },
  camActions: { marginTop: 8 },
});
