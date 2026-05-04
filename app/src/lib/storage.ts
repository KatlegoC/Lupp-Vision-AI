import AsyncStorage from "@react-native-async-storage/async-storage";

export const StorageKeys = {
  seenIntro: "lupp.seenIntro",
  session: "lupp.session",
  setupType: "lupp.setupType",
  storeName: "lupp.storeName",
  rtspUrl: "lupp.rtspUrl",
  backendUrl: "lupp.backendUrl",
  /** JSON array of { id, name, rtspUrl } — primary stream is first non-empty URL synced to rtspUrl */
  camerasJson: "lupp.camerasJson",
} as const;

export type SetupType = "business" | "home" | "salon" | "car_wash" | "spaza";

export async function getString(key: string): Promise<string | null> {
  return AsyncStorage.getItem(key);
}

export async function setString(key: string, value: string): Promise<void> {
  await AsyncStorage.setItem(key, value);
}

export async function del(key: string): Promise<void> {
  await AsyncStorage.removeItem(key);
}

export async function clearAllAppState(): Promise<void> {
  await AsyncStorage.multiRemove([
    StorageKeys.seenIntro,
    StorageKeys.session,
    StorageKeys.setupType,
    StorageKeys.storeName,
    StorageKeys.rtspUrl,
    StorageKeys.backendUrl,
    StorageKeys.camerasJson,
  ]);
}

