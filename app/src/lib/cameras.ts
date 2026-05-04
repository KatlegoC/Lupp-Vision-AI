import { getString, setString, StorageKeys } from "./storage";

export type CameraSlot = {
  id: string;
  name: string;
  rtspUrl: string;
};

function newId(): string {
  return `cam-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
}

export function createCameraSlot(name?: string): CameraSlot {
  return { id: newId(), name: name ?? "Camera", rtspUrl: "" };
}

export async function loadCameraSlots(): Promise<CameraSlot[]> {
  const raw = await getString(StorageKeys.camerasJson);
  if (raw) {
    try {
      const parsed = JSON.parse(raw) as unknown;
      if (Array.isArray(parsed)) {
        return parsed
          .map((row) => {
            if (!row || typeof row !== "object") return null;
            const o = row as Record<string, unknown>;
            const id = typeof o.id === "string" ? o.id : newId();
            const name = typeof o.name === "string" ? o.name : "Camera";
            const rtspUrl = typeof o.rtspUrl === "string" ? o.rtspUrl : "";
            return { id, name, rtspUrl };
          })
          .filter((x): x is CameraSlot => x !== null);
      }
    } catch {
      /* fall through */
    }
  }
  const legacy = (await getString(StorageKeys.rtspUrl)) ?? "";
  if (legacy.trim()) {
    return [{ id: newId(), name: "Camera 1", rtspUrl: legacy.trim() }];
  }
  return [createCameraSlot("Camera 1")];
}

export async function saveCameraSlots(cameras: CameraSlot[]): Promise<void> {
  await setString(StorageKeys.camerasJson, JSON.stringify(cameras));
}
