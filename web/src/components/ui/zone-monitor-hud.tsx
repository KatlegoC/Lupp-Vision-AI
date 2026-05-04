import React, { useEffect, useRef, useState } from "react";
import mallBackdrop from "@/assets/mall-cctv-backdrop.png";

interface ZoneMonitorHudProps {
  width?: number;
  height?: number;
  className?: string;
}

/** White dome CCTV — sharp foreground “eye” like reference art. */
function DomeCameraIllustration({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 260 168" className={className} aria-hidden>
      <defs>
        <linearGradient id="dc-arm" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#fafafa" />
          <stop offset="100%" stopColor="#e7e5e4" />
        </linearGradient>
        <linearGradient id="dc-dome" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor="#fafafa" />
          <stop offset="55%" stopColor="#f5f5f4" />
          <stop offset="100%" stopColor="#d6d3d1" />
        </linearGradient>
        <radialGradient id="dc-glass" cx="45%" cy="40%">
          <stop offset="0%" stopColor="#475569" />
          <stop offset="70%" stopColor="#1e293b" />
          <stop offset="100%" stopColor="#020617" />
        </radialGradient>
      </defs>
      <path
        d="M 0 0 L 0 52 L 92 108 L 102 100 L 22 44 L 22 0 Z"
        fill="url(#dc-arm)"
        stroke="#d6d3d1"
        strokeWidth="1"
      />
      <ellipse cx="148" cy="122" rx="78" ry="44" fill="url(#dc-dome)" stroke="#d6d3d1" strokeWidth="1.5" />
      <ellipse cx="148" cy="112" rx="62" ry="34" fill="#fafafa" opacity="0.92" />
      <ellipse cx="148" cy="104" rx="32" ry="19" fill="url(#dc-glass)" stroke="#64748b" strokeWidth="2" />
      <ellipse cx="148" cy="101" rx="14" ry="8.5" fill="#0f172a" opacity="0.92" />
      <circle cx="114" cy="128" r="3.5" fill="#94a3b8" opacity="0.9" />
      <circle cx="182" cy="128" r="3.5" fill="#94a3b8" opacity="0.9" />
      <path d="M 138 134 L 148 138 L 158 134" fill="none" stroke="#a8a29e" strokeWidth="1.2" opacity="0.8" />
    </svg>
  );
}

/** Faint dashed paths suggesting tracked motion through concourse. */
function MotionTrails() {
  return (
    <svg
      className="pointer-events-none absolute inset-0 z-[5] h-full w-full"
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      aria-hidden
    >
      <path
        d="M 6 99 Q 14 74 19 58 Q 22 48 24 42"
        fill="none"
        stroke="rgba(52,211,153,0.42)"
        strokeWidth="0.35"
        strokeDasharray="1.8 1.8"
        vectorEffect="non-scaling-stroke"
      />
      <path
        d="M 46 98 L 45 82 Q 44 68 43 58"
        fill="none"
        stroke="rgba(52,211,153,0.28)"
        strokeWidth="0.3"
        strokeDasharray="1.8 1.8"
        vectorEffect="non-scaling-stroke"
      />
      <path
        d="M 93 99 Q 86 78 80 62 Q 77 52 76 46"
        fill="none"
        stroke="rgba(34,211,238,0.35)"
        strokeWidth="0.32"
        strokeDasharray="1.8 1.8"
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  );
}

function CornerBrackets() {
  const common = "pointer-events-none absolute border-cyan-400/65";
  const len = "h-5 w-5 sm:h-6 sm:w-6";
  return (
    <div className="pointer-events-none absolute inset-3 z-[18] sm:inset-4" aria-hidden>
      <div className={`${common} ${len} left-0 top-0 border-l-2 border-t-2`} />
      <div className={`${common} ${len} right-0 top-0 border-r-2 border-t-2`} />
      <div className={`${common} ${len} bottom-0 left-0 border-b-2 border-l-2`} />
      <div className={`${common} ${len} bottom-0 right-0 border-b-2 border-r-2`} />
    </div>
  );
}

function AIHudReadouts({
  isoTime,
  fps,
  detections,
  totalVisitors,
  occupancy,
}: {
  isoTime: string;
  fps: number;
  detections: number;
  totalVisitors: number;
  occupancy: number;
}) {
  return (
    <>
      <div className="absolute left-3 top-[4.75rem] z-[19] flex max-w-[46%] flex-col gap-1 font-mono text-[8px] leading-tight text-emerald-400/90 drop-shadow-[0_0_8px_rgba(0,0,0,0.9)] sm:left-4 sm:top-[5rem] sm:text-[9px]">
        <span className="rounded border border-emerald-500/40 bg-black/55 px-1.5 py-0.5 text-emerald-300">
          AI STACK · Lupp Vision AI
        </span>
        <span className="text-emerald-400/75">INPUT · FIXED CAM · 1920×1080</span>
        <span className="text-emerald-400/75">TRACKING · {detections} TARGETS</span>
      </div>
      <div className="absolute right-3 top-[4.75rem] z-[19] flex flex-col items-end gap-2 font-mono text-[8px] leading-tight text-white/85 drop-shadow-md sm:right-4 sm:top-[5rem] sm:text-[9px]">
        <div className="rounded border border-white/15 bg-black/55 px-2 py-1 text-right backdrop-blur-sm">
          <div className="text-[10px] tracking-wider text-white">{isoTime}</div>
          <div className="mt-0.5 text-emerald-400/90">
            FPS <span className="tabular-nums">{fps.toFixed(2)}</span>
          </div>
        </div>
        <div className="rounded border border-emerald-500/35 bg-black/60 px-2 py-1.5 text-right backdrop-blur-sm">
          <div className="text-[9px] uppercase tracking-wide text-emerald-300/95">Footfall</div>
          <div className="text-[11px] tabular-nums text-white">
            TOTAL · {totalVisitors.toLocaleString()}
          </div>
          <div className="mt-0.5 text-[10px] tabular-nums text-emerald-200/95">
            IN ZONE · {occupancy}
          </div>
        </div>
      </div>
    </>
  );
}

/** Bounding box + telemetry anchored on pedestrians in frame. */
function PedestrianDetection({
  id,
  status,
  confidence,
  footfall,
  boxHeightClass,
  boxWidthClass,
  className,
  compact,
  emphasize,
}: {
  id: string;
  status: string;
  confidence: number;
  footfall?: number;
  boxHeightClass: string;
  boxWidthClass: string;
  className: string;
  compact?: boolean;
  emphasize?: boolean;
}) {
  return (
    <div className={`pointer-events-none absolute z-10 flex flex-col items-start ${className}`}>
      <div
        className={`mb-1 rounded border px-1.5 py-1 font-mono text-emerald-50 shadow-[0_4px_18px_rgba(0,0,0,0.75)] backdrop-blur-sm ${
          emphasize ? "border-emerald-400/75 bg-black/78" : "border-emerald-500/45 bg-black/68"
        } ${compact ? "text-[6px] leading-tight sm:text-[7px]" : "text-[7px] leading-snug sm:text-[8px]"}`}
      >
        <div className={`font-semibold ${emphasize ? "text-emerald-300" : "text-emerald-400/95"}`}>ID · {id}</div>
        <div>STATUS · {status}</div>
        <div>CLASS · HUMAN</div>
        <div>CONF · {confidence}%</div>
        {footfall != null ? <div className="text-emerald-200/95">FOOTFALL · {footfall}</div> : null}
      </div>
      <div
        className={`relative rounded-[4px] border-2 bg-transparent ${
          emphasize
            ? "animate-pulse border-emerald-400 shadow-[0_0_26px_rgba(52,211,153,0.42)] ring-2 ring-emerald-400/25"
            : "border-emerald-400/85 shadow-[0_0_16px_rgba(52,211,153,0.22)]"
        }`}
      >
        <div className={`${boxWidthClass} ${boxHeightClass}`} />
        <div className="pointer-events-none absolute -left-px -top-px h-2 w-2 border-l-2 border-t-2 border-white/90" />
        <div className="pointer-events-none absolute -right-px -top-px h-2 w-2 border-r-2 border-t-2 border-white/90" />
        <div className="pointer-events-none absolute -bottom-px -left-px h-2 w-2 border-b-2 border-l-2 border-white/90" />
        <div className="pointer-events-none absolute -bottom-px -right-px h-2 w-2 border-b-2 border-r-2 border-white/90" />
      </div>
    </div>
  );
}

export default function ZoneMonitorHud({ width = 560, height = 400, className = "" }: ZoneMonitorHudProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [zoom, setZoom] = useState(1);
  const [liveFootfall, setLiveFootfall] = useState(1);
  const [isoTime, setIsoTime] = useState("");
  const [fps, setFps] = useState(29.97);
  const [totalVisitors, setTotalVisitors] = useState(1248);
  const [occupancy, setOccupancy] = useState(47);

  useEffect(() => {
    const tick = () => {
      const d = new Date();
      setIsoTime(
        `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")} ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}:${String(d.getSeconds()).padStart(2, "0")}.${String(d.getMilliseconds()).padStart(3, "0")}`,
      );
    };
    tick();
    const i = window.setInterval(tick, 80);
    return () => window.clearInterval(i);
  }, []);

  useEffect(() => {
    const iv = window.setInterval(() => {
      setFps(29.45 + Math.random() * 0.65);
    }, 450);
    return () => window.clearInterval(iv);
  }, []);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const delta = e.deltaY > 0 ? -0.06 : 0.06;
      setZoom((z) => Math.min(1.22, Math.max(0.78, z + delta)));
    };

    el.addEventListener("wheel", onWheel, { passive: false });
    return () => el.removeEventListener("wheel", onWheel);
  }, []);

  useEffect(() => {
    const t = window.setInterval(() => {
      if (Math.random() > 0.72) {
        setLiveFootfall((n) => Math.min(999, n + 1));
      }
    }, 11000);
    return () => window.clearInterval(t);
  }, []);

  useEffect(() => {
    const t = window.setInterval(() => {
      setOccupancy((o) => {
        const delta = Math.floor(Math.random() * 3) - 1;
        return Math.min(95, Math.max(28, o + delta));
      });
      if (Math.random() > 0.82) {
        setTotalVisitors((v) => v + 1);
      }
    }, 4200);
    return () => window.clearInterval(t);
  }, []);

  return (
    <div
      ref={containerRef}
      className={`relative select-none rounded-2xl border border-zinc-800 bg-black ${className}`}
      style={{ maxWidth: width, maxHeight: height }}
      role="presentation"
      aria-label="AI retail CCTV mock: dome camera and pedestrian HUD. Scroll to zoom."
    >
      <div className="pointer-events-none absolute inset-0 z-[15] rounded-2xl opacity-[0.11]" aria-hidden>
        <div
          className="h-full w-full mix-blend-overlay"
          style={{
            backgroundImage: `repeating-linear-gradient(
              0deg,
              transparent,
              transparent 2px,
              rgba(255,255,255,0.055) 2px,
              rgba(255,255,255,0.055) 4px
            )`,
          }}
        />
      </div>

      <div className="relative overflow-hidden rounded-2xl pb-10 pt-3">
        <div className="relative mx-auto origin-center will-change-transform" style={{ transform: `scale(${zoom})` }}>
          <div className="relative aspect-[4/3] min-h-[240px] w-full overflow-hidden rounded-xl border border-cyan-900/35 shadow-[inset_0_0_80px_rgba(0,0,0,0.78)] sm:min-h-[280px] sm:aspect-video">
            <img
              src={mallBackdrop}
              alt=""
              className="absolute inset-0 h-full w-full object-cover object-center"
              draggable={false}
            />
            <div
              className="pointer-events-none absolute inset-0 bg-gradient-to-r from-black/45 via-transparent to-black/25"
              aria-hidden
            />
            <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-black/35" aria-hidden />
            <div
              className="pointer-events-none absolute inset-0 mix-blend-soft-light"
              style={{ backgroundColor: "rgba(16, 185, 129, 0.055)" }}
              aria-hidden
            />

            <MotionTrails />

            <DomeCameraIllustration className="pointer-events-none absolute left-0 top-0 z-[25] w-[min(46%,240px)] max-w-[260px] drop-shadow-[0_12px_28px_rgba(0,0,0,0.55)]" />

            <CornerBrackets />

            <div className="absolute left-3 top-3 z-[21] flex flex-wrap items-center gap-2 sm:left-4 sm:top-4">
              <span className="flex items-center gap-1.5 rounded-sm bg-red-600 px-2 py-0.5 font-mono text-[9px] font-semibold uppercase tracking-wide text-white shadow-lg">
                <span className="relative flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-white opacity-60" />
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-white" />
                </span>
                REC
              </span>
              <span className="max-w-[min(100%,14rem)] font-mono text-[8px] uppercase tracking-wide text-white drop-shadow-md sm:text-[10px]">
                RETAIL CONCOURSE · OVERHEAD CAM — CH-07
              </span>
            </div>

            <AIHudReadouts
              isoTime={isoTime}
              fps={fps}
              detections={3}
              totalVisitors={totalVisitors}
              occupancy={occupancy}
            />

            <div className="absolute bottom-10 left-3 z-[19] max-w-[54%] rounded border border-white/10 bg-black/45 px-2 py-1 font-mono text-[7px] leading-snug text-zinc-400 backdrop-blur-sm sm:bottom-11 sm:left-4 sm:text-[8px]">
              Mock AI overlay · Bounding boxes track inferred pedestrians in-frame. Not live inference.
            </div>

            {/* Left — foreground shopper */}
            <PedestrianDetection
              id="042"
              status="ENTERING"
              confidence={98}
              footfall={liveFootfall}
              emphasize
              boxHeightClass="h-[min(34vw,150px)] sm:h-[152px]"
              boxWidthClass="w-[min(13vw,58px)] sm:w-14"
              className="bottom-[9%] left-[11%]"
            />

            {/* Mid-field */}
            <PedestrianDetection
              id="057"
              status="BROWSING"
              confidence={91}
              compact
              boxHeightClass="h-[min(19vw,88px)] sm:h-[92px]"
              boxWidthClass="w-[min(8vw,40px)] sm:w-10"
              className="bottom-[23%] left-[43%]"
            />

            {/* Right — escalator zone */}
            <PedestrianDetection
              id="063"
              status="DESCENDING"
              confidence={94}
              compact
              boxHeightClass="h-[min(26vw,118px)] sm:h-[124px]"
              boxWidthClass="w-[min(9vw,44px)] sm:w-11"
              className="bottom-[15%] right-[14%]"
            />
          </div>
        </div>
      </div>

      <div className="pointer-events-none absolute bottom-3 left-3 z-20 rounded-md bg-black/75 px-2 py-1 font-mono text-[9px] text-zinc-400 backdrop-blur-sm sm:text-[10px]">
        Scroll to zoom · HUD mock
      </div>
    </div>
  );
}
