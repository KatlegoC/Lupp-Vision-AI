/**
 * Live preview MJPEG URL.
 * When SHOPSIGHT_UI_STREAM=1, the backend serves AI overlay + counting line + stats from `/stream.mjpeg`
 * (after POST /api/preview/config). Otherwise use the lightweight RTSP→JPEG proxy (no overlay).
 */
export function mjpegPreviewUri(
  backendUrl: string,
  rtspUrl: string | null,
  opts: { workerStream: boolean }
): string | null {
  const u = (rtspUrl ?? "").trim();
  if (!u) return null;
  const base = backendUrl.trim().replace(/\/+$/, "");
  if (opts.workerStream) return `${base}/stream.mjpeg`;
  return `${base}/api/camera/preview.mjpeg?rtsp_url=${encodeURIComponent(u)}&fps=18`;
}
