import React from "react";
import {
  ArrowRight,
  BarChart3,
  Brain,
  Clock,
  Cpu,
  Home,
  LayoutDashboard,
  Lock,
  Menu,
  PackageOpen,
  Plug,
  Shield,
  Sparkles,
  Store,
  Timer,
  TrendingUp,
  UserRound,
  Video,
  X,
  Zap,
} from "lucide-react";
import ZoneMonitorHud from "@/components/ui/zone-monitor-hud";
import { WordRotate } from "@/components/ui/word-rotate";
import brandLogo from "@/assets/lupp-logo.png";

const HERO_ROTATE_WORDS = ["shop", "business", "home", "salon", "car wash", "spaza"];

const sectionWrap = "mx-auto max-w-7xl px-6 lg:px-8";
const sectionEyebrow = "text-[11px] font-medium uppercase tracking-[0.2em] text-zinc-500";
const sectionTitle =
  "text-2xl font-medium tracking-tight text-white sm:text-3xl md:text-[2rem] md:leading-snug lg:text-4xl";
const sectionSub = "mt-4 max-w-2xl text-[15px] leading-relaxed text-zinc-400 md:text-base";
const cardBase =
  "rounded-lg border border-zinc-800/70 bg-zinc-950/30 p-6 transition-colors duration-200 hover:border-zinc-700/90 md:p-7";

function TrustStrip() {
  const items = [
    { icon: Video, title: "Works with your existing cameras" },
    { icon: PackageOpen, title: "No new hardware required" },
    { icon: Clock, title: "Setup in minutes" },
  ] as const;
  return (
    <section id="trust" className={`border-y border-zinc-800/60 bg-zinc-950/20 py-12 md:py-14 ${sectionWrap}`}>
      <div className="grid gap-10 sm:grid-cols-3 sm:gap-8 lg:gap-12">
        {items.map(({ icon: Icon, title }) => (
          <div
            key={title}
            className="flex flex-col items-center gap-3.5 text-center sm:flex-row sm:items-start sm:gap-4 sm:text-left"
          >
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md border border-zinc-800 bg-zinc-950/80 text-zinc-400">
              <Icon className="h-[18px] w-[18px]" strokeWidth={1.5} aria-hidden />
            </span>
            <p className="text-[15px] font-normal leading-snug text-zinc-300 sm:pt-0.5">{title}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function HowItWorks() {
  const steps = [
    {
      n: "1",
      title: "Connect your camera",
      body: "Add your existing CCTV or IP camera in seconds.",
      icon: Plug,
    },
    {
      n: "2",
      title: "We analyze the feed",
      body: "AI detects people, movement, and activity in real time.",
      icon: Sparkles,
    },
    {
      n: "3",
      title: "Get clear insights",
      body: "See what happened—without watching footage.",
      icon: BarChart3,
    },
  ] as const;
  return (
    <section id="how-it-works" className={`scroll-mt-24 py-24 md:py-28 ${sectionWrap}`}>
      <p className={sectionEyebrow}>How it works</p>
      <h2 className={`${sectionTitle} mt-2`}>From camera to insight in seconds</h2>
      <div className="mt-14 grid gap-6 md:grid-cols-3 md:gap-5">
        {steps.map(({ n, title, body, icon: Icon }) => (
          <div key={n} className={cardBase}>
            <div className="flex items-start justify-between gap-4 border-b border-zinc-800/60 pb-4">
              <span className="font-mono text-[11px] font-medium tabular-nums text-zinc-500">0{n}</span>
              <Icon className="h-5 w-5 shrink-0 text-zinc-500" strokeWidth={1.5} aria-hidden />
            </div>
            <h3 className="mt-5 text-base font-medium text-white md:text-[17px]">{title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-zinc-400">{body}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function CoreValue() {
  const cards = [
    {
      icon: UserRound,
      title: "People detection",
      body: "Know when people arrive, move, and leave.",
    },
    {
      icon: TrendingUp,
      title: "Foot traffic",
      body: "Track how busy your space really is.",
    },
    {
      icon: Timer,
      title: "Dwell time",
      body: "See how long people stay and where.",
    },
    {
      icon: Zap,
      title: "Real-time activity",
      body: "Understand what’s happening as it happens.",
    },
  ] as const;
  return (
    <section id="value" className={`scroll-mt-24 border-t border-zinc-800/60 bg-black py-24 md:py-28 ${sectionWrap}`}>
      <p className={sectionEyebrow}>Capabilities</p>
      <h2 className={`${sectionTitle} mt-2`}>Turn video into answers</h2>
      <p className={sectionSub}>Not just recordings—structured understanding of activity in your space.</p>
      <div className="mt-14 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map(({ icon: Icon, title, body }) => (
          <div key={title} className={cardBase}>
            <Icon className="mb-5 h-5 w-5 text-zinc-500" strokeWidth={1.5} aria-hidden />
            <h3 className="text-[15px] font-medium text-white">{title}</h3>
            <p className="mt-2 text-sm leading-relaxed text-zinc-400">{body}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function ProductPreview() {
  return (
    <section id="preview" className={`scroll-mt-24 py-24 md:py-28 ${sectionWrap}`}>
      <p className={sectionEyebrow}>Mobile app</p>
      <h2 className={`${sectionTitle} mt-2`}>Built for clarity</h2>
      <p className={sectionSub}>
        A clean, real-time dashboard that shows you what matters—instantly.
      </p>
      <p className="mt-3 text-sm text-zinc-500">No clutter. No confusion. Just insight.</p>

      <div className="mt-12 grid gap-6 lg:grid-cols-2 lg:gap-5">
        <div className="overflow-hidden rounded-lg border border-zinc-800/80 bg-zinc-950/40 p-6 sm:p-8">
          <div className="mb-6 flex items-center justify-between border-b border-zinc-800/60 pb-4">
            <div className="flex items-center gap-2.5 text-sm font-medium text-zinc-200">
              <LayoutDashboard className="h-4 w-4 text-zinc-500" strokeWidth={1.5} aria-hidden />
              Activity feed
            </div>
            <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">Preview</span>
          </div>
          <div className="grid gap-3">
            {[0, 1, 2, 3].map((i) => (
              <div key={i} className="flex items-center gap-3 rounded-md border border-zinc-800/50 bg-black/30 p-4">
                <div className="h-9 w-9 rounded-md bg-zinc-800/60" />
                <div className="min-w-0 flex-1">
                  <div className="h-2 w-32 max-w-[70%] rounded-sm bg-zinc-700/70" />
                  <div className="mt-2 h-1.5 w-44 max-w-[85%] rounded-sm bg-zinc-800/40" />
                </div>
                <div className="h-2 w-10 rounded-sm bg-zinc-800/50" />
              </div>
            ))}
          </div>
        </div>

        <div className="overflow-hidden rounded-lg border border-zinc-800/80 bg-zinc-950/40 p-6 sm:p-8">
          <div className="mb-6 flex items-center justify-between border-b border-zinc-800/60 pb-4">
            <div className="flex items-center gap-2.5 text-sm font-medium text-zinc-200">
              <BarChart3 className="h-4 w-4 text-zinc-500" strokeWidth={1.5} aria-hidden />
              Insights at a glance
            </div>
            <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">Preview</span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2 sm:gap-4">
            {[
              { k: "Visitors", v: "124" },
              { k: "Occupancy", v: "18" },
              { k: "Peak hour", v: "16:00" },
              { k: "Dwell", v: "4m 12s" },
            ].map(({ k, v }) => (
              <div key={k} className="rounded-md border border-zinc-800/50 bg-black/30 p-4">
                <div className="text-[11px] font-medium uppercase tracking-wider text-zinc-500">{k}</div>
                <div className="mt-3 text-2xl font-medium tracking-tight text-white">{v}</div>
                <div className="mt-2 h-1.5 w-[78%] rounded-sm bg-zinc-800/40" />
              </div>
            ))}
          </div>
          <div className="mt-5 h-28 rounded-md border border-zinc-800/40 bg-zinc-950/60 sm:h-36" />
        </div>
      </div>
    </section>
  );
}

function UseCases() {
  const business = [
    "Track daily visitors",
    "Identify peak hours",
    "Monitor staff activity",
    "Spot missed opportunities",
  ];
  const home = [
    "Detect movement around your home",
    "Know when someone arrives",
    "Review activity without scrolling footage",
    "Get peace of mind",
  ];
  return (
    <section id="use-cases" className={`scroll-mt-24 border-t border-zinc-800/60 bg-zinc-950/15 py-24 md:py-28 ${sectionWrap}`}>
      <p className={sectionEyebrow}>Use cases</p>
      <h2 className={`${sectionTitle} mt-2`}>Commercial and residential deployments</h2>
      <p className={sectionSub}>
        One platform—applied where foot traffic, perimeter awareness, or occupancy matter.
      </p>
      <div className="mt-14 grid gap-6 lg:grid-cols-2 lg:gap-5">
        <div className={cardBase}>
          <div className="mb-1 flex items-center gap-2.5 text-base font-medium text-white md:text-lg">
            <Store className="h-5 w-5 text-zinc-500" strokeWidth={1.5} aria-hidden />
            For businesses
          </div>
          <p className="mb-6 text-sm leading-relaxed text-zinc-400">
            Know your store, even when you&apos;re not on site.
          </p>
          <ul className="space-y-3.5 border-l border-zinc-800/80 pl-4 text-sm leading-relaxed text-zinc-300">
            {business.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className={cardBase}>
          <div className="mb-1 flex items-center gap-2.5 text-base font-medium text-white md:text-lg">
            <Home className="h-5 w-5 text-zinc-500" strokeWidth={1.5} aria-hidden />
            For homes
          </div>
          <p className="mb-6 text-sm leading-relaxed text-zinc-400">
            Stay aware of activity around your property.
          </p>
          <ul className="space-y-3.5 border-l border-zinc-800/80 pl-4 text-sm leading-relaxed text-zinc-300">
            {home.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

function Differentiation() {
  const rows = [
    { left: "Hours of footage", right: "Instant summaries" },
    { left: "Manual checking", right: "Automatic insights" },
    { left: "Passive recording", right: "Active intelligence" },
  ];
  return (
    <section id="difference" className={`scroll-mt-24 py-24 md:py-28 ${sectionWrap}`}>
      <p className={sectionEyebrow}>Comparison</p>
      <h2 className={`${sectionTitle} mt-2`}>Not another camera app</h2>
      <p className={sectionSub}>
        Most systems prioritize storage and playback. Lupp Vision AI prioritizes interpretation and summary.
      </p>
      <div className="mt-12 overflow-hidden rounded-lg border border-zinc-800/80">
        <div className="grid grid-cols-2 border-b border-zinc-800/80 bg-zinc-950/50">
          <div className="px-4 py-3.5 text-[11px] font-medium uppercase tracking-wider text-zinc-500 sm:px-6 sm:text-xs">
            Traditional CCTV
          </div>
          <div className="border-l border-zinc-800/80 px-4 py-3.5 text-[11px] font-medium uppercase tracking-wider text-zinc-400 sm:px-6 sm:text-xs">
            Lupp Vision AI
          </div>
        </div>
        {rows.map((row) => (
          <div
            key={row.left}
            className="grid grid-cols-2 border-b border-zinc-800/50 last:border-0 bg-black/20 text-sm sm:text-[15px]"
          >
            <div className="px-4 py-3.5 text-zinc-500 sm:px-6 sm:py-4">{row.left}</div>
            <div className="border-l border-zinc-800/50 bg-zinc-950/20 px-4 py-3.5 text-zinc-200 sm:px-6 sm:py-4">
              {row.right}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

function AIInsight() {
  return (
    <section id="ai-insight" className={`scroll-mt-24 border-t border-zinc-800/60 bg-zinc-950/20 py-24 md:py-28 ${sectionWrap}`}>
      <div className="max-w-3xl border-l-2 border-zinc-700 pl-6 md:pl-8">
        <p className={`${sectionEyebrow} flex items-center gap-2`}>
          <Brain className="h-3.5 w-3.5 text-zinc-600" strokeWidth={1.5} aria-hidden />
          Intelligence layer
        </p>
        <h2 className={`${sectionTitle} mt-3`}>AI that understands your space</h2>
        <p className={`${sectionSub} mt-4 max-w-none`}>
          Detection is only the first step. Lupp Vision AI aggregates movement and presence into patterns you
          can act on—so the camera functions as an operational sensor, not only a recorder.
        </p>
      </div>
    </section>
  );
}

function CtaSection() {
  return (
    <section id="cta" className={`scroll-mt-24 py-24 md:py-28 ${sectionWrap}`}>
      <div className="rounded-lg border border-zinc-800/80 bg-zinc-950/30 px-6 py-14 text-center sm:px-12 sm:py-16">
        <p className={sectionEyebrow}>Get the app</p>
        <h2 className={`${sectionTitle} mx-auto mt-3 max-w-xl`}>Start seeing clearly</h2>
        <p className="mx-auto mt-4 max-w-md text-[15px] leading-relaxed text-zinc-400">
          Download the mobile app, connect your camera, and get your first insight in minutes.
        </p>
        <div className="mt-10 flex flex-wrap items-center justify-center gap-3">
          <a
            href="/download"
            className="inline-flex h-11 min-w-[140px] items-center justify-center rounded-md bg-white px-7 text-sm font-medium text-zinc-950 transition-colors hover:bg-zinc-200"
          >
            Download app
          </a>
          <a
            href="/download"
            className="inline-flex h-11 min-w-[140px] items-center justify-center rounded-md border border-zinc-600 bg-transparent px-7 text-sm font-medium text-zinc-100 transition-colors hover:border-zinc-500 hover:bg-zinc-900/50"
          >
            Get install link
          </a>
        </div>
      </div>
    </section>
  );
}

function FooterTrust() {
  const items = [
    { icon: Cpu, text: "Works with RTSP / IP cameras" },
    { icon: Lock, text: "Privacy-first (processed locally / securely)" },
    { icon: Shield, text: "No complex setup" },
  ] as const;
  return (
    <footer className="border-t border-zinc-800/60 bg-black py-12">
      <div
        className={`${sectionWrap} flex flex-col items-stretch gap-8 sm:flex-row sm:flex-wrap sm:items-start sm:justify-between sm:gap-x-8`}
      >
        {items.map(({ icon: Icon, text }) => (
          <div key={text} className="flex max-w-sm gap-3 sm:max-w-[220px]">
            <Icon className="mt-0.5 h-4 w-4 shrink-0 text-zinc-600" strokeWidth={1.5} aria-hidden />
            <span className="text-[13px] leading-snug text-zinc-500">{text}</span>
          </div>
        ))}
      </div>
      <p className="mt-10 border-t border-zinc-900 pt-8 text-center text-[12px] text-zinc-600">
        © {new Date().getFullYear()} Lupp Vision AI. All rights reserved.
      </p>
    </footer>
  );
}

const Navigation = React.memo(() => {
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  const linkClass =
    "text-[13px] font-medium tracking-wide text-zinc-600 transition-colors hover:text-zinc-900";
  const navLinks = [
    { href: "#how-it-works", label: "How it works" },
    { href: "#value", label: "Features" },
    { href: "#use-cases", label: "Use cases" },
  ] as const;

  return (
    <header className="fixed top-0 z-50 w-full">
      <nav className="mx-auto max-w-7xl px-4 py-3 lg:px-8">
        <div className="rounded-full border border-black/10 bg-white/95 px-4 py-3 shadow-[0_14px_40px_rgba(0,0,0,0.25)] backdrop-blur">
          <div className="flex items-center justify-between">
            <a href="/" className="flex items-center gap-2.5">
              <span className="flex h-10 w-10 items-center justify-center overflow-hidden rounded-md">
                <img src={brandLogo} alt="Lupp Vision AI" className="h-full w-full object-contain" />
              </span>
              <span className="text-[17px] font-semibold tracking-tight text-black">Lupp Vision AI</span>
            </a>

            <div className="hidden items-center gap-10 md:flex">
              {navLinks.map(({ href, label }) => (
                <a key={href} href={href} className={linkClass}>
                  {label}
                </a>
              ))}
            </div>

            <div className="hidden items-center gap-3 md:flex">
              <a
                href="/download"
                className="inline-flex h-9 items-center justify-center rounded-md px-3 text-[13px] font-medium text-zinc-700 transition-colors hover:text-zinc-950"
              >
                Download app
              </a>
              <a
                href="/download"
                className="inline-flex h-9 items-center justify-center rounded-md bg-black px-4 text-[13px] font-medium text-white transition-colors hover:bg-zinc-900"
              >
                Get the app
              </a>
            </div>

            <button
              type="button"
              className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-black text-white md:hidden"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              aria-label="Toggle menu"
            >
              {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </nav>

      {mobileMenuOpen && (
        <div className="animate-slideDown mx-auto mt-2 max-w-7xl px-4 md:hidden lg:px-8">
          <div className="overflow-hidden rounded-2xl border border-black/10 bg-white/95 shadow-[0_14px_40px_rgba(0,0,0,0.25)] backdrop-blur">
            <div className="flex flex-col gap-1 px-6 py-4">
            {navLinks.map(({ href, label }) => (
              <a
                key={href}
                href={href}
                className="py-2.5 text-[13px] font-medium text-zinc-700 transition-colors hover:text-zinc-950"
                onClick={() => setMobileMenuOpen(false)}
              >
                {label}
              </a>
            ))}
            <div className="mt-3 flex flex-col gap-2 border-t border-zinc-800/60 pt-4">
              <a
                href="/download"
                className="inline-flex h-10 items-center justify-center rounded-md border border-black/10 px-5 text-[13px] font-medium text-zinc-900 hover:bg-black/5"
              >
                Download app
              </a>
              <a
                href="/download"
                className="inline-flex h-10 items-center justify-center rounded-md bg-black px-5 text-[13px] font-medium text-white hover:bg-zinc-900"
              >
                Get the app
              </a>
            </div>
          </div>
          </div>
        </div>
      )}
    </header>
  );
});

Navigation.displayName = "Navigation";

const Hero = React.memo(() => {
  return (
    <section
      className="relative mx-auto flex min-h-[85vh] max-w-7xl flex-col px-6 pb-8 pt-24 md:pb-12 md:pt-28"
      style={{ animation: "fadeIn 0.6s ease-out" }}
    >
      <aside className="mb-10 flex w-full justify-center">
        <div className="inline-flex max-w-full flex-wrap items-center justify-center gap-3 rounded-full border border-zinc-800/80 bg-zinc-950/60 px-4 py-2 backdrop-blur-sm">
          <span className="whitespace-nowrap text-center text-[11px] font-medium uppercase tracking-wider text-zinc-500">
            Visitor intelligence
          </span>
          <span className="hidden h-3 w-px bg-zinc-800 sm:block" aria-hidden />
          <a
            href="/stats"
            className="flex items-center gap-1 whitespace-nowrap text-[12px] font-medium text-zinc-400 transition-colors hover:text-zinc-200"
            aria-label="Open live statistics"
          >
            View live stats
            <ArrowRight size={12} strokeWidth={2} />
          </a>
        </div>
      </aside>

      <div className="flex flex-col items-center gap-10 lg:flex-row lg:items-center lg:justify-between lg:gap-8 xl:gap-12">
        <div className="flex w-full max-w-xl flex-col items-center text-center lg:max-w-[min(34rem,52%)] lg:items-start lg:text-left">
          <h1
            className="text-5xl font-medium leading-[1.04] tracking-tight sm:text-6xl lg:text-[3.35rem] lg:leading-[1.02] xl:text-[3.9rem]"
            style={{
              background: "linear-gradient(to bottom, #ffffff, #ffffff, rgba(255, 255, 255, 0.6))",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              backgroundClip: "text",
              letterSpacing: "-0.05em",
            }}
          >
            <span className="block">See what actually happens</span>
            <span className="mt-2 block">
              <span className="whitespace-nowrap">in your </span>
              <WordRotate
                words={HERO_ROTATE_WORDS}
                duration={1800}
                className="font-semibold tracking-tight"
              />
            </span>
          </h1>

          <p className="mt-6 max-w-lg text-[15px] leading-relaxed text-zinc-400 md:text-base">
            Turn your cameras into real-time insight—so you don&apos;t have to watch footage.
          </p>

          <div className="relative z-10 mt-9 flex flex-wrap items-center justify-center gap-3 lg:justify-start">
            <a
              href="/download"
              className="inline-flex h-11 min-w-[132px] items-center justify-center rounded-md bg-white px-7 text-sm font-medium text-zinc-950 transition-colors hover:bg-zinc-200"
              aria-label="Download the Lupp Vision AI mobile app"
            >
              Download app
            </a>
            <a
              href="/download"
              className="inline-flex h-11 min-w-[132px] items-center justify-center rounded-md border border-zinc-600 px-7 text-sm font-medium text-zinc-100 transition-colors hover:border-zinc-500 hover:bg-zinc-900/40"
              aria-label="Get the install link for Lupp Vision AI"
            >
              Get install link
            </a>
          </div>
        </div>

        <div className="relative z-10 w-full min-w-0 shrink lg:max-w-[min(520px,48%)] xl:max-w-[560px]">
          <ZoneMonitorHud width={560} height={400} className="mx-auto w-full max-w-lg lg:mx-0 lg:max-w-none" />
        </div>
      </div>
    </section>
  );
});

Hero.displayName = "Hero";

export default function Component() {
  return (
    <main className="min-h-screen bg-black text-white">
      <Navigation />
      <Hero />
      <TrustStrip />
      <HowItWorks />
      <CoreValue />
      <ProductPreview />
      <UseCases />
      <Differentiation />
      <AIInsight />
      <CtaSection />
      <FooterTrust />
    </main>
  );
}
