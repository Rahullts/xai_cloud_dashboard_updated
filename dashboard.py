# =============================================================
# dashboard.py  — XAI Cloud Operations Platform
# Premium UI Redesign (Phase 4A Final)
# ONLY presentation layer changed. No research logic modified.
# =============================================================

from flask import Flask, Response
import config
from api import api_bp, init_api_model, is_model_ready

app = Flask(__name__)
app.register_blueprint(api_bp)

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#11151E">
<title>XAI Cloud — Autonomous Operations | Temporal XAI Cloud Monitor</title>
<link rel="icon" href="data:,">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
/* ─────────────────────────────────────────────────────────────
   DESIGN TOKENS — REFINED BORDERLESS FROSTED DARK-SLATE SYSTEM
───────────────────────────────────────────────────────────── */
:where(*, *::before, *::after) { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; color-scheme: dark; }

:root {
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, 'Cascadia Code', monospace;

  /* Calm dark-slate palette + subtle frosted elevation tiers */
  --base:        #11151E;
  --glass-nav:   rgba(17, 21, 30, 0.84);
  --glass-sb:    rgba(20, 25, 36, 0.80);
  --glass-1:     rgba(25, 31, 43, 0.88);
  --glass-1h:    rgba(32, 40, 56, 0.90);
  --glass-2:     rgba(32, 40, 56, 0.88);
  --glass-well:  rgba(14, 18, 26, 0.84);

  /* Soft top catchlight & slate depth instead of hard borders */
  --rim-top:     inset 0 1px 0 rgba(255, 255, 255, 0.045);
  --shadow-card: var(--rim-top), 0 12px 32px -14px rgba(7, 10, 16, 0.58);
  --shadow-soft: var(--rim-top), 0 8px 20px -10px rgba(7, 10, 16, 0.48);
  --shadow-well: inset 0 2px 6px rgba(7, 10, 16, 0.42);
  --row-sep:     rgba(163, 173, 189, 0.08);

  /* Balanced primary & secondary typography contrast */
  --tx1:         #F1F3F7;
  --tx2:         #A3ADBD;
  --tx3:         #8F9BAE;

  /* Semantic accents */
  --green:       #42D69C;
  --amber:       #F5C45E;
  --orange:      #FB923C;
  --red:         #F47B82;
  --blue:        #6AA6FF;
  --violet:      #C1AAFF;

  --r-lg:        16px;
  --r-md:        12px;
  --r-sm:        9px;
  --nav-h:       3.75rem;
  --sb-w:        15.25rem;
  --sb-cw:       4.25rem;
  --pad-x:       clamp(1.5rem, 3vw, 2.75rem);

  scrollbar-width: thin;
  scrollbar-color: rgba(163, 173, 189, 0.24) transparent;
}

body {
  font-family: var(--font-sans);
  background-color: var(--base);
  background-image:
    radial-gradient(ellipse 68% 52% at 10% 0%, rgba(106, 166, 255, 0.035), transparent 65%),
    radial-gradient(ellipse 58% 48% at 92% 96%, rgba(66, 214, 156, 0.025), transparent 62%);
  background-attachment: fixed;
  color: var(--tx1);
  font-size: 0.9375rem;
  font-weight: 400;
  height: 100vh;
  height: 100dvh;
  overflow: hidden;
  line-height: 1.5;
  letter-spacing: -0.005em;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  overflow-x: clip;
  text-align: start;
}
.mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
.num  { font-family: var(--font-sans); font-variant-numeric: tabular-nums; }

.visually-hidden:where(:not(:focus-within, :active)) {
  position: absolute !important;
  clip-path: inset(50%) !important;
  overflow: hidden !important;
  width: 1px !important;
  height: 1px !important;
  margin: -1px !important;
  padding: 0 !important;
  border: 0 !important;
  white-space: nowrap !important;
}

:where(a, button, .sim-card):focus-visible {
  outline: 2px solid var(--blue);
  outline-offset: 2px;
}

@supports not (scrollbar-color: auto) {
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: rgba(163, 173, 189, 0.24); border-radius: 999px; }
}

/* ─────────────────────────────────────────────────────────────
   TOP NAV (UNIFIED LEFT RAIL ALIGNMENT, ZERO HARD BORDERS)
───────────────────────────────────────────────────────────── */
#topnav {
  position: fixed; top: 0; left: 0; right: 0; z-index: 200;
  height: var(--nav-h);
  background: var(--glass-nav);
  backdrop-filter: saturate(140%) blur(16px);
  -webkit-backdrop-filter: saturate(140%) blur(16px);
  box-shadow: inset 0 -1px 0 rgba(255, 255, 255, 0.035), 0 8px 24px -12px rgba(7, 10, 16, 0.55);
  display: flex; align-items: center;
  padding-inline-end: var(--pad-x);
}
.nav-rail {
  width: var(--sb-w);
  flex-shrink: 0;
  display: flex; align-items: center; justify-content: space-between;
  gap: 0.625rem;
  padding-inline: 1rem 0.75rem;
  transition: width .2s ease;
}
body.sb-collapsed .nav-rail { width: var(--sb-cw); justify-content: center; padding-inline: 0.5rem; }
body.sb-collapsed .nav-brand { display: none; }

.nav-brand { display: flex; align-items: center; gap: 0.6875rem; min-width: 0; }
.brand-mark {
  width: 2.05rem; height: 2.05rem;
  background: var(--glass-2);
  box-shadow: var(--rim-top), 0 4px 12px rgba(7, 10, 16, 0.34);
  border-radius: 9px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.brand-mark svg { width: 1.125rem; height: 1.125rem; stroke: var(--tx1); }
.brand-name { font-size: 0.9375rem; font-weight: 600; color: var(--tx1); letter-spacing: -0.015em; line-height: 1.2; white-space: nowrap; }
.brand-sub  { font-size: 0.75rem; font-weight: 400; color: var(--tx3); white-space: nowrap; }

.sb-toggle {
  background: transparent; border: none; color: var(--tx3);
  cursor: pointer; padding: 0.45rem; border-radius: 8px;
  min-width: 2rem; min-height: 2rem;
  display: inline-flex; align-items: center; justify-content: center;
  transition: color .15s, background-color .15s; flex-shrink: 0;
}
.sb-toggle:hover { color: var(--tx1); background: var(--glass-2); }

.nav-main {
  flex: 1; min-width: 0;
  display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  padding-inline-start: var(--pad-x);
}
.nav-title {
  font-size: 0.875rem; font-weight: 500; color: var(--tx2);
  min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.nav-right { display: flex; align-items: center; gap: 1rem; flex-shrink: 0; }
.nav-sys { display: inline-flex; align-items: center; gap: 0.45rem; font-size: 0.8125rem; color: var(--tx2); font-weight: 500; }
.sys-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); flex-shrink: 0; }
.nav-model { font-size: 0.78125rem; color: var(--tx3); font-weight: 500; }
#nav-risk-badge {
  font-size: 0.75rem; font-weight: 600; letter-spacing: 0.04em;
  padding: 0.3rem 0.78rem; border-radius: 999px; border: none;
  transition: color .2s, background-color .2s;
}

/* ─────────────────────────────────────────────────────────────
   SHELL & SIDEBAR
───────────────────────────────────────────────────────────── */
#shell {
  display: flex;
  padding-top: var(--nav-h);
  height: 100vh;
  height: 100dvh;
}

#sidebar {
  width: var(--sb-w);
  background: var(--glass-sb);
  backdrop-filter: saturate(135%) blur(14px);
  -webkit-backdrop-filter: saturate(135%) blur(14px);
  box-shadow: inset -1px 0 0 rgba(255, 255, 255, 0.03);
  display: flex; flex-direction: column;
  overflow: hidden; overflow-y: auto;
  overscroll-behavior: contain;
  flex-shrink: 0;
  padding-top: 0.625rem;
  transition: width .2s ease;
}
#sidebar.collapsed { width: var(--sb-cw); }
#sidebar::-webkit-scrollbar { width: 0; }

.sb-grp-label {
  font-size: 0.6875rem; font-weight: 600; letter-spacing: 0.07em; text-transform: uppercase;
  color: var(--tx3); padding: 1.05rem 1.15rem 0.4rem;
  white-space: nowrap; overflow: hidden;
  transition: opacity .15s;
}
#sidebar.collapsed .sb-grp-label { opacity: 0; }

.sb-nav { padding: 0.125rem 0.625rem; display: flex; flex-direction: column; gap: 3px; }
.sb-item {
  display: flex; align-items: center; gap: 0.7rem;
  padding: 0.54rem 0.75rem; border-radius: var(--r-sm);
  color: var(--tx2); font-size: 0.84375rem; font-weight: 500;
  cursor: pointer; text-decoration: none;
  transition: color .15s, background-color .15s, box-shadow .15s;
  white-space: nowrap; border: none;
}
.sb-item:hover { color: var(--tx1); background: rgba(32, 40, 56, 0.52); }
.sb-item.active {
  color: var(--tx1);
  background: var(--glass-2);
  box-shadow: var(--rim-top), 0 4px 12px -4px rgba(7, 10, 16, 0.42);
  font-weight: 600;
}
.sb-item svg { width: 1rem; height: 1rem; flex-shrink: 0; opacity: 0.8; }
.sb-item.active svg { opacity: 1; color: var(--blue); }
.sb-item-label { overflow: hidden; transition: opacity .15s; }
#sidebar.collapsed .sb-item-label { opacity: 0; width: 0; }
#sidebar.collapsed .sb-item { justify-content: center; padding-inline: 0.5rem; gap: 0; }

.sb-spacer { flex: 1; min-height: 1rem; }

.sb-footer {
  padding: 0.875rem 1.15rem 1rem;
  display: flex; flex-direction: column; gap: 0.4rem;
  background: rgba(14, 18, 26, 0.42);
}
.sb-stat { display: flex; align-items: center; gap: 0.55rem; padding: 0.125rem 0; }
.sb-stat-dot { width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }
.sb-stat-text { font-size: 0.78125rem; color: var(--tx2); white-space: nowrap; transition: opacity .15s; }
#sidebar.collapsed .sb-stat-text { opacity: 0; }

/* ─────────────────────────────────────────────────────────────
   MAIN CONTENT (BORDERLESS SPACIOUS CANVAS, ALIGNED GRID)
───────────────────────────────────────────────────────────── */
#content {
  position: relative;
  flex: 1; min-width: 0;
  overflow-y: auto; scrollbar-gutter: stable;
  background: transparent;
  padding-block: 0.5rem 2.5rem;
}

.section {
  padding: 1.5rem var(--pad-x);
  scroll-margin-top: calc(var(--nav-h) + 0.75rem);
}
.section:first-child { padding-top: 1.75rem; }
.sec-inner { width: 100%; max-width: 84rem; min-width: 0; }

.sec-head { margin-bottom: 1.125rem; }
.sec-title {
  display: flex; align-items: center; gap: 0.625rem;
  font-size: clamp(1.0625rem, 0.95rem + 0.45vw, 1.25rem);
  font-weight: 600; color: var(--tx1); letter-spacing: -0.02em;
  text-wrap: balance;
}
.sec-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.sec-sub {
  font-size: 0.875rem; color: var(--tx2); margin-top: 0.25rem;
  line-height: 1.5; max-width: 72ch; text-wrap: pretty;
}

/* Shared borderless frosted glass card & label primitives */
.label { font-size: 0.75rem; font-weight: 500; letter-spacing: 0.03em; color: var(--tx3); }
.surface {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none;
  border-radius: var(--r-lg);
  padding: 1.5rem 1.625rem;
  box-shadow: var(--shadow-card);
  min-width: 0;
}
.surface-2 {
  background: var(--glass-2);
  border: none;
  border-radius: var(--r-md);
  padding: 0.9rem 1.1rem;
  box-shadow: var(--shadow-soft);
  min-width: 0;
}
.chip {
  display: inline-flex; align-items: center;
  font-size: 0.71875rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;
  border: none; border-radius: 999px; padding: 0.28rem 0.72rem;
}
.hdiv { height: 1px; background: var(--row-sep); margin: 1rem 0; }

/* ─────────────────────────────────────────────────────────────
   HERO STATUS & RISK DISPLAY
───────────────────────────────────────────────────────────── */
.hero-card {
  background: var(--glass-1);
  backdrop-filter: saturate(135%) blur(16px);
  -webkit-backdrop-filter: saturate(135%) blur(16px);
  border: none;
  border-radius: var(--r-lg);
  padding: 1.625rem 1.75rem;
  margin-bottom: 1rem;
  box-shadow: var(--shadow-card);
}
.hero-banner {
  display: flex; justify-content: space-between; align-items: flex-start;
  flex-wrap: wrap; gap: 1rem;
  padding-bottom: 1.25rem; margin-bottom: 1.25rem;
  border-bottom: 1px solid var(--row-sep);
}
.hero-scenario-wrap { flex: 1; min-width: 240px; }
.hero-scenario-title {
  font-size: clamp(1.375rem, 1.15rem + 0.9vw, 1.875rem);
  font-weight: 600; color: var(--tx1);
  letter-spacing: -0.025em; line-height: 1.15; margin-top: 0.25rem;
  text-wrap: balance;
}
.hero-badges { display: flex; align-items: center; flex-wrap: wrap; gap: 0.5625rem; flex-shrink: 0; }
.hero-sim-pill {
  display: inline-flex; align-items: center; gap: 0.45rem;
  font-size: 0.8125rem; font-weight: 500; color: var(--tx2);
  background: var(--glass-2); border: none;
  box-shadow: var(--rim-top);
  padding: 0.4rem 0.85rem; border-radius: 999px;
}
.hero-jump-link {
  font-size: 0.8125rem; font-weight: 500; color: var(--tx1);
  background: var(--glass-2); border: none;
  box-shadow: var(--rim-top);
  padding: 0.4rem 0.85rem; border-radius: 999px; text-decoration: none;
  transition: background-color .15s, transform .15s;
}
.hero-jump-link:hover { background: rgba(42, 52, 72, 0.90); }

.risk-layout {
  display: grid;
  grid-template-columns: minmax(170px, 1fr) minmax(230px, 1.4fr) minmax(150px, 0.85fr) minmax(210px, 1.15fr);
  align-items: start; gap: 1.5rem;
}
.risk-kpi-cell { min-width: 0; }
.risk-level-wrap { display: flex; align-items: baseline; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.35rem; }
.risk-level-lbl { font-size: clamp(1.375rem, 1.15rem + 0.75vw, 1.75rem); font-weight: 700; letter-spacing: -0.02em; line-height: 1.1; transition: color .2s; }
.risk-suffix { font-size: clamp(1rem, 0.9rem + 0.35vw, 1.1875rem); font-weight: 600; letter-spacing: -0.01em; }
.risk-desc-text { font-size: 0.875rem; color: var(--tx2); margin-top: 0.45rem; line-height: 1.5; max-width: 65ch; text-wrap: pretty; }
.hero-subline { font-size: 0.8125rem; color: var(--tx3); margin-top: 0.4rem; line-height: 1.45; }

.risk-track-wrap { display: flex; flex-direction: column; gap: 0.5rem; min-width: 0; padding-top: 0.125rem; }
.risk-track-labels { display: flex; justify-content: space-between; gap: 0.35rem; }
.risk-tl { font-size: 0.71875rem; font-weight: 500; color: var(--tx2); }
.risk-track {
  height: 7px; background: var(--glass-well); border: none; border-radius: 999px;
  box-shadow: var(--shadow-well);
  position: relative; overflow: visible;
}
.risk-fill { height: 100%; border-radius: 999px; transition: width .35s ease, background-color .2s; }
.risk-ticks { display: flex; justify-content: space-between; }
.risk-tick { font-size: 0.71875rem; color: var(--tx3); }
.risk-pointer {
  position: absolute; top: -3px; width: 3px; height: 13px;
  background: var(--tx1); border-radius: 999px; transform: translateX(-50%);
  box-shadow: 0 0 8px rgba(241, 243, 247, 0.40);
  transition: left .35s ease;
}

.score-block { text-align: left; }
.score-num { font-size: clamp(1.5rem, 1.25rem + 0.9vw, 1.95rem); font-weight: 600; line-height: 1.1; letter-spacing: -0.025em; transition: color .2s; margin-top: 0.35rem; }
.score-sub { font-size: 0.78125rem; color: var(--tx3); margin-top: 0.4rem; }
.hero-cond-val { font-size: clamp(1.125rem, 1rem + 0.45vw, 1.3125rem); font-weight: 600; letter-spacing: -0.015em; line-height: 1.25; margin-top: 0.35rem; }

/* ─────────────────────────────────────────────────────────────
   PIPELINE BAR (BORDERLESS ALIGNED TRACK)
───────────────────────────────────────────────────────────── */
#pipe-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 0.25rem;
  overflow-x: auto; padding: 0.95rem 1.25rem;
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(12px);
  -webkit-backdrop-filter: saturate(130%) blur(12px);
  border: none; border-radius: var(--r-md);
  box-shadow: var(--shadow-soft);
}
#pipe-bar::-webkit-scrollbar { height: 4px; }
.ps { display: flex; flex-direction: column; align-items: center; gap: 0.375rem; min-width: 72px; flex: 1; }
.ps-icon {
  width: 2rem; height: 2rem; border-radius: 50%;
  border: none;
  background: var(--glass-2);
  box-shadow: var(--rim-top);
  display: flex; align-items: center; justify-content: center;
  font-size: 0.75rem; font-weight: 600; color: var(--tx3);
  transition: background-color .2s, color .2s, box-shadow .2s;
}
.ps-name { font-size: 0.75rem; color: var(--tx3); font-weight: 500; text-align: center; white-space: nowrap; transition: color .2s; }
.ps.done .ps-icon  { background: rgba(66, 214, 156, 0.16); color: var(--green); box-shadow: inset 0 1px 0 rgba(66, 214, 156, 0.25); }
.ps.done .ps-name  { color: var(--tx2); }
.ps.active .ps-icon { background: rgba(106, 166, 255, 0.20); color: var(--blue); box-shadow: inset 0 1px 0 rgba(106, 166, 255, 0.32); }
.ps.active .ps-name { color: var(--tx1); font-weight: 600; }
.ps-arrow { color: var(--tx3); opacity: 0.45; font-size: 0.875rem; padding: 0 2px; margin-bottom: 1.1rem; flex-shrink: 0; }

/* ─────────────────────────────────────────────────────────────
   LIVE TELEMETRY GRID
───────────────────────────────────────────────────────────── */
#metric-row {
  display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 1rem;
}
.mc {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-md);
  padding: 1.25rem 1.35rem 1.1rem; min-width: 0;
  box-shadow: var(--shadow-soft);
  transition: background-color .18s, transform .18s;
}
.mc:hover { background: var(--glass-1h); transform: translateY(-1px); }
.mc-name { font-size: 0.8125rem; font-weight: 500; color: var(--tx2); margin-bottom: 0.5rem; }
.mc-val  { font-size: clamp(1.45rem, 1.2rem + 0.8vw, 1.8rem); font-weight: 600; letter-spacing: -0.025em; color: var(--tx1); line-height: 1.1; }
.mc-unit { font-size: 0.8125rem; color: var(--tx3); font-weight: 400; margin-left: 0.2rem; }
.mc-spark { height: 42px; margin-top: 0.75rem; }
.mc-delta { display: flex; align-items: center; gap: 0.35rem; font-size: 0.78125rem; font-weight: 500; margin-top: 0.65rem; }

/* ─────────────────────────────────────────────────────────────
   TEMPORAL CHART
───────────────────────────────────────────────────────────── */
#temporal-area {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-lg);
  padding: 1.5rem 1.625rem;
  box-shadow: var(--shadow-card);
  overflow: clip;
}
.chart-legend { display: flex; gap: 1.25rem; flex-wrap: wrap; margin-bottom: 0.875rem; align-items: center; }
.leg-item { display: flex; align-items: center; gap: 0.5rem; font-size: 0.8125rem; font-weight: 500; color: var(--tx2); }
.leg-dot { width: 1rem; height: 3px; border-radius: 2px; }
.chart-frame {
  position: relative; width: 100%;
  background: var(--glass-well);
  box-shadow: var(--shadow-well);
  border-radius: var(--r-md); padding: 0.625rem 0.375rem 0.375rem;
}
#main-chart { display: block; width: 100%; height: 245px; }
.chart-tooltip {
  position: absolute; top: 8px; left: 56px; z-index: 20;
  background: rgba(25, 31, 43, 0.94);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: none; border-radius: var(--r-sm);
  padding: 0.625rem 0.875rem; min-width: 195px;
  font-size: 0.8125rem; color: var(--tx1); line-height: 1.55;
  box-shadow: var(--rim-top), 0 12px 28px rgba(7, 10, 16, 0.65);
  pointer-events: none;
}
.chart-tooltip-head { font-size: 0.75rem; font-weight: 600; color: var(--tx2); margin-bottom: 0.375rem; border-bottom: 1px solid var(--row-sep); padding-bottom: 0.25rem; }
.chart-tooltip-row { display: flex; justify-content: space-between; align-items: center; gap: 0.875rem; }
#temporal-stats {
  display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 1rem; margin-top: 1rem;
}
.ts-cell {
  background: var(--glass-2); border: none; border-radius: var(--r-sm);
  padding: 0.9rem 1.05rem; min-width: 0;
  box-shadow: var(--rim-top);
}
.ts-name { font-size: 0.78125rem; font-weight: 500; color: var(--tx2); margin-bottom: 0.35rem; }
.ts-val  { font-size: 1.125rem; font-weight: 600; letter-spacing: -0.02em; color: var(--tx1); }
.ts-delta { font-size: 0.78125rem; font-weight: 500; margin-top: 0.25rem; }

/* ─────────────────────────────────────────────────────────────
   PREDICTION + MODEL INFO
───────────────────────────────────────────────────────────── */
.pred-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }
.cfg-row { display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; padding: 0.2rem 0; }
.cfg-k { font-size: 0.875rem; color: var(--tx2); }
.cfg-v { font-size: 0.875rem; font-weight: 500; color: var(--tx1); }
.pred-pill-box {
  margin-top: 0.875rem; font-size: 0.84375rem; font-weight: 500; color: var(--tx2);
  padding: 0.7rem 0.95rem; background: var(--glass-2); border: none; border-radius: var(--r-sm);
  box-shadow: var(--rim-top);
}

/* ─────────────────────────────────────────────────────────────
   XAI BARS (CSS GRID COLUMN ALIGNMENT, NO AWKWARD WIDTHS)
───────────────────────────────────────────────────────────── */
.xai-card {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-lg);
  padding: 1.5rem 1.625rem;
  box-shadow: var(--shadow-card);
}
.xai-intro {
  font-size: 0.875rem; color: var(--tx1); line-height: 1.6;
  background: var(--glass-2); border: none;
  box-shadow: inset 3px 0 0 var(--blue), var(--rim-top);
  padding: 0.9rem 1.15rem;
  border-radius: var(--r-sm); margin-bottom: 1.125rem;
  width: 100%; text-wrap: pretty;
}
.xai-row {
  display: grid;
  grid-template-columns: 2.25rem minmax(11rem, 15.5rem) minmax(6rem, 1fr) 5.25rem 5.25rem;
  align-items: center; gap: 0.875rem;
  padding: 0.75rem 0.25rem;
}
.xai-row:not(:last-of-type) { border-bottom: 1px solid var(--row-sep); }
.xai-rank { font-size: 0.78125rem; font-weight: 500; color: var(--tx3); }
.xai-name { font-size: 0.875rem; font-weight: 500; color: var(--tx1); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.xai-bar  { min-width: 0; }
.xai-track { height: 7px; background: var(--glass-well); box-shadow: var(--shadow-well); border: none; border-radius: 999px; overflow: hidden; }
.xai-fill  { height: 100%; border-radius: 999px; transition: width .35s ease; }
.xai-val  { font-size: 0.8125rem; font-weight: 500; text-align: right; }
.xai-dir  { font-size: 0.6875rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; padding: 0.24rem 0.55rem; border-radius: 999px; text-align: center; }
.xai-footer {
  font-size: 0.8125rem; color: var(--tx3); line-height: 1.55;
  border-top: 1px solid var(--row-sep); padding-top: 0.9rem; margin-top: 0.75rem;
  width: 100%; text-wrap: pretty;
}

/* ─────────────────────────────────────────────────────────────
   ROOT CAUSE
───────────────────────────────────────────────────────────── */
.rc-card {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-lg); padding: 1.5rem 1.625rem;
  box-shadow: var(--shadow-card);
}
.rc-layout { display: grid; grid-template-columns: 16rem 1fr; gap: 2rem; align-items: start; }
.rc-cat-name { font-size: 1.5rem; font-weight: 600; letter-spacing: -0.02em; line-height: 1.15; transition: color .2s; text-wrap: balance; }
.rc-cat-note { font-size: 0.8125rem; color: var(--tx2); margin-top: 0.625rem; line-height: 1.55; max-width: 26ch; text-wrap: pretty; }
.ev-item { margin-bottom: 0.875rem; }
.ev-header { display: flex; justify-content: space-between; font-size: 0.875rem; font-weight: 500; margin-bottom: 0.35rem; }
.ev-label { color: var(--tx1); }
.ev-strength { font-weight: 500; font-size: 0.8125rem; }
.ev-track { height: 7px; background: var(--glass-well); box-shadow: var(--shadow-well); border: none; border-radius: 999px; overflow: hidden; }
.ev-fill  { height: 100%; border-radius: 999px; transition: width .35s ease; }
.rc-explain {
  margin-top: 1rem; font-size: 0.875rem; color: var(--tx1); line-height: 1.6;
  padding: 0.9rem 1.15rem;
  box-shadow: inset 3px 0 0 var(--amber), var(--rim-top);
  border: none; background: var(--glass-2); border-radius: var(--r-sm); text-wrap: pretty;
}

/* ─────────────────────────────────────────────────────────────
   DECISION + HEALING
───────────────────────────────────────────────────────────── */
.dec-card {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-lg); padding: 1.5rem 1.625rem;
  box-shadow: var(--shadow-card);
}
.dec-grid { display: grid; grid-template-columns: 1fr 1px 1fr; gap: 1.75rem; }
.dec-vdiv { background: var(--row-sep); }
.dec-field-label { font-size: 0.75rem; font-weight: 500; color: var(--tx3); margin-bottom: 0.45rem; }
.dec-field-val   { font-size: 1rem; font-weight: 600; color: var(--tx1); line-height: 1.4; }
.dec-reason      { font-size: 0.875rem; color: var(--tx2); margin-top: 0.45rem; line-height: 1.5; text-wrap: pretty; }

/* ─────────────────────────────────────────────────────────────
   VERIFICATION
───────────────────────────────────────────────────────────── */
.ver-layout { display: grid; grid-template-columns: 1fr minmax(12.5rem, 15rem) 1fr; gap: 1.125rem; align-items: stretch; }
.ver-side {
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-lg);
  padding: 1.4rem 1.625rem;
  box-shadow: var(--shadow-card);
  display: flex; flex-direction: column; justify-content: center;
}
.ver-side-lbl { font-size: 0.75rem; font-weight: 500; color: var(--tx3); margin-bottom: 0.5rem; }
.ver-risk-txt  { font-size: 1.625rem; font-weight: 700; letter-spacing: -0.02em; line-height: 1.1; transition: color .2s; }
.ver-score-txt { font-size: 0.9375rem; font-weight: 500; color: var(--tx2); margin-top: 0.45rem; }
.ver-mid { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.5625rem; padding: 0.25rem 0.625rem; }
.ver-arrow { font-size: 1.125rem; color: var(--tx3); }
.ver-status {
  text-align: center; padding: 0.75rem 1.35rem; border-radius: 999px; border: none; min-width: 10.5rem;
  box-shadow: var(--rim-top);
}
.ver-status-txt { font-size: 0.875rem; font-weight: 700; letter-spacing: 0.04em; }
.ver-delta { font-size: 0.8125rem; font-weight: 500; }
.ver-note { font-size: 0.75rem; color: var(--tx3); text-align: center; line-height: 1.45; max-width: 22ch; }
.ver-footnote { margin-top: 1rem; font-size: 0.8125rem; color: var(--tx3); line-height: 1.55; max-width: 82ch; text-wrap: pretty; }

/* ─────────────────────────────────────────────────────────────
   EVENT TIMELINE
───────────────────────────────────────────────────────────── */
#tl-list {
  max-height: 22rem; overflow-y: auto; overscroll-behavior: contain;
  background: var(--glass-1);
  backdrop-filter: saturate(130%) blur(14px);
  -webkit-backdrop-filter: saturate(130%) blur(14px);
  border: none; border-radius: var(--r-lg); padding: 0.875rem 1.5rem;
  box-shadow: var(--shadow-card);
}
#tl-list::-webkit-scrollbar { width: 5px; }
.tl-item { display: flex; gap: 0.875rem; padding: 0.75rem 0; }
.tl-item:not(:last-child) { border-bottom: 1px solid var(--row-sep); }
.tl-ts { font-size: 0.78125rem; color: var(--tx3); width: 4.5rem; flex-shrink: 0; padding-top: 2px; }
.tl-track { display: flex; flex-direction: column; align-items: center; flex-shrink: 0; }
.tl-dot  { width: 7px; height: 7px; border-radius: 50%; margin-top: 0.35rem; flex-shrink: 0; }
.tl-line { width: 1px; background: var(--row-sep); flex: 1; margin-top: 0.25rem; }
.tl-body { flex: 1; min-width: 0; }
.tl-cat  { font-size: 0.71875rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 0.15rem; }
.tl-msg  { font-size: 0.875rem; color: var(--tx2); line-height: 1.45; }

/* ─────────────────────────────────────────────────────────────
   SIMULATION LAB
───────────────────────────────────────────────────────────── */
.sim-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin-bottom: 1rem; }
.sim-card {
  font: inherit; text-align: start;
  background: var(--glass-1);
  backdrop-filter: saturate(125%) blur(12px);
  -webkit-backdrop-filter: saturate(125%) blur(12px);
  border: none; border-radius: var(--r-md); padding: 1.2rem 1.35rem;
  box-shadow: var(--shadow-soft);
  cursor: pointer; transition: background-color .18s, box-shadow .18s, transform .18s;
}
.sim-card:hover { background: var(--glass-1h); transform: translateY(-1px); }
.sim-card.sel {
  background: var(--glass-2);
  box-shadow: inset 0 0 0 1.5px rgba(106, 166, 255, 0.55), var(--shadow-soft);
}
.sc-icon  { font-size: 1.125rem; margin-bottom: 0.5rem; color: var(--tx3); }
.sc-name  { font-size: 0.9375rem; font-weight: 600; color: var(--tx1); margin-bottom: 0.25rem; letter-spacing: -0.01em; }
.sc-desc  { font-size: 0.8125rem; color: var(--tx2); line-height: 1.45; }
.sim-card.sel .sc-icon { color: var(--blue); }

#run-sim {
  width: 100%; padding: 0.9rem 1.25rem; border: none; border-radius: var(--r-md);
  background: #F1F3F7;
  color: #11151E; font-family: var(--font-sans); font-size: 0.9375rem; font-weight: 600; letter-spacing: -0.01em;
  box-shadow: 0 8px 24px -8px rgba(7, 10, 16, 0.60);
  cursor: pointer; transition: background-color .15s, opacity .15s;
  display: flex; align-items: center; justify-content: center; gap: 0.5rem;
}
#run-sim:hover:not(:disabled) { background: #FFFFFF; }

.sim-active-box {
  margin-top: 0.875rem; padding: 0.8rem 1.1rem;
  background: var(--glass-1); border: none; border-radius: var(--r-sm);
  box-shadow: var(--rim-top);
  font-size: 0.875rem; font-weight: 500; color: var(--tx1);
  display: flex; align-items: center; gap: 0.625rem;
}
.sim-active-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); flex-shrink: 0; }

/* ─────────────────────────────────────────────────────────────
   EMPTY / LOADING STATES
───────────────────────────────────────────────────────────── */
.empty-state {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 0.45rem; padding: 2.25rem 1.5rem; color: var(--tx2);
  background: var(--glass-1); border: none; border-radius: var(--r-lg);
  box-shadow: var(--shadow-soft);
}
.empty-state-icon  { font-size: 1.375rem; opacity: .55; }
.empty-state-title { font-size: 0.9375rem; font-weight: 600; color: var(--tx1); }
.empty-state-sub   { font-size: 0.875rem; color: var(--tx2); text-align: center; line-height: 1.5; max-width: 48ch; }

/* ─────────────────────────────────────────────────────────────
   RESPONSIVE & PREFERENCES
───────────────────────────────────────────────────────────── */
@media (max-width: 1260px) {
  .risk-layout { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.25rem; }
  #metric-row { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  #temporal-stats { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .xai-row { grid-template-columns: 2rem minmax(10rem, 13rem) minmax(5rem, 1fr) 4.8rem 4.8rem; }
}
@media (max-width: 980px) {
  .sim-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .rc-layout { grid-template-columns: 1fr; gap: 1.25rem; }
  .dec-grid { grid-template-columns: 1fr; gap: 1.25rem; }
  .dec-vdiv { display: none; }
  .pred-grid { grid-template-columns: 1fr; }
  .nav-title { display: none; }
}
@media (max-width: 780px) {
  #sidebar, .sb-toggle { display: none; }
  .nav-rail { width: auto; padding-inline: 1rem 0; }
  .nav-main { padding-inline-start: 0.75rem; }
  .section { padding: 1.25rem 1rem; }
  #metric-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  #temporal-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .risk-layout { grid-template-columns: 1fr; gap: 1rem; }
  .ver-layout { grid-template-columns: 1fr; }
  .ver-mid { flex-direction: row; flex-wrap: wrap; justify-content: center; }
  .ver-arrow { transform: rotate(90deg); }
  .sim-grid { grid-template-columns: 1fr; }
  .xai-row { grid-template-columns: 2rem 1fr auto; gap: 0.5rem; }
  .xai-bar { grid-column: 2 / -1; order: 4; }
  .xai-dir { order: 3; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }
  html { scroll-behavior: auto; }
}
@media (forced-colors: active) {
  .surface, .surface-2, .hero-card, .mc, .sim-card, .ver-side, .xai-card, .rc-card, .dec-card, #pipe-bar, #tl-list, #temporal-area, .chip, #nav-risk-badge, #status-chip {
    border: 1px solid CanvasText;
  }
}
</style>
</head>
<body>

<!-- ═══════════════════════════════════════════
     TOP NAV (ALIGNED BRAND RAIL + HEADER)
════════════════════════════════════════════ -->
<header id="topnav">
  <div class="nav-rail">
    <div class="nav-brand">
      <div class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>
          <polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/>
        </svg>
      </div>
      <div class="nav-brand-text">
        <div class="brand-name">XAI Cloud</div>
        <div class="brand-sub">Autonomous Operations</div>
      </div>
    </div>
    <button type="button" class="sb-toggle" onclick="toggleSb()" aria-label="Toggle navigation sidebar" aria-expanded="true">
      <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
        <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>
      </svg>
    </button>
  </div>
  <div class="nav-main">
    <div class="nav-title">Temporal XAI Cloud Operations Platform</div>
    <div class="nav-right">
      <div class="nav-sys"><span class="sys-dot" aria-hidden="true"></span>Simulation Lab &middot; Synthetic Telemetry</div>
      <div class="nav-model" id="nav-model-lbl">LR &middot; Seed&nbsp;42 &middot; 45 Features</div>
      <div id="nav-risk-badge">—</div>
    </div>
  </div>
</header>

<!-- ═══════════════════════════════════════════
     SHELL
════════════════════════════════════════════ -->
<div id="shell">

  <!-- SIDEBAR -->
  <aside id="sidebar" aria-label="Dashboard sections">
    <nav aria-label="Primary navigation">
    <div class="sb-grp-label">Monitor</div>
    <div class="sb-nav">
      <a class="sb-item active" href="#sec-overview" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
        <span class="sb-item-label">Overview</span>
      </a>
      <a class="sb-item" href="#sec-telemetry" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
        <span class="sb-item-label">Live Monitoring</span>
      </a>
      <a class="sb-item" href="#sec-temporal" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
        <span class="sb-item-label">Temporal Intelligence</span>
      </a>
    </div>

    <div class="sb-grp-label">AI Layer</div>
    <div class="sb-nav">
      <a class="sb-item" href="#sec-prediction" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
        <span class="sb-item-label">Failure Intelligence</span>
      </a>
      <a class="sb-item" href="#sec-xai" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 1v3M12 20v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M1 12h3M20 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12"/></svg>
        <span class="sb-item-label">XAI Reasoning</span>
      </a>
      <a class="sb-item" href="#sec-rootcause" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
        <span class="sb-item-label">Incident Intelligence</span>
      </a>
    </div>

    <div class="sb-grp-label">Operations</div>
    <div class="sb-nav">
      <a class="sb-item" href="#sec-decision" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/></svg>
        <span class="sb-item-label">Decision &amp; Recovery</span>
      </a>
      <a class="sb-item" href="#sec-verification" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 11-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
        <span class="sb-item-label">Verification</span>
      </a>
      <a class="sb-item" href="#sec-timeline" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><circle cx="4" cy="6" r="1" fill="currentColor"/><circle cx="4" cy="12" r="1" fill="currentColor"/><circle cx="4" cy="18" r="1" fill="currentColor"/></svg>
        <span class="sb-item-label">Event Timeline</span>
      </a>
      <a class="sb-item" href="#sec-simulation" onclick="sbClick(this)">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg>
        <span class="sb-item-label">Simulation Lab</span>
      </a>
    </div>
    </nav>

    <div class="sb-spacer"></div>

    <div class="sb-footer">
      <div class="sb-stat"><div class="sb-stat-dot" style="background:var(--green)"></div><span class="sb-stat-text">Model loaded</span></div>
      <div class="sb-stat"><div class="sb-stat-dot" style="background:var(--green)"></div><span class="sb-stat-text">API online</span></div>
      <div class="sb-stat"><div class="sb-stat-dot" id="tel-dot" style="background:var(--green)"></div><span class="sb-stat-text" id="tel-txt">Streaming</span></div>
    </div>
  </aside>

  <!-- MAIN -->
  <main id="content">
    <h1 class="visually-hidden">Temporal XAI Cloud Operations Platform</h1>

    <!-- ═══ OVERVIEW ═══ -->
    <section class="section" id="sec-overview">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--blue)" aria-hidden="true"></span>System Overview</h2>
          <div class="sec-sub">Active simulation context, failure risk index, and pipeline stage status</div>
        </div>

        <!-- Prominent Active Scenario + Risk Status Hero -->
        <div class="hero-card">
          <div class="hero-banner">
            <div class="hero-scenario-wrap">
              <div class="label">Active Scenario</div>
              <div class="hero-scenario-title" id="hero-scenario-name">Normal Baseline</div>
              <div id="risk-desc" class="risk-desc-text">Warming up — collecting temporal buffer…</div>
            </div>
            <div class="hero-badges">
              <div class="hero-sim-pill">
                <span class="sim-active-dot" id="hero-sim-dot"></span>
                <span id="hero-sim-state">Running simulation</span>
              </div>
              <a class="hero-jump-link" href="#sec-simulation">Switch Scenario ↓</a>
              <div id="status-chip" style="display:inline-flex;align-items:center;gap:6px;font-size:0.78125rem;font-weight:600;padding:0.4rem 0.85rem;border-radius:999px;border:none;letter-spacing:.03em;transition:color .2s,background-color .2s;">
                <span id="status-chip-dot" style="width:6px;height:6px;border-radius:50%;display:inline-block;"></span>
                <span id="status-chip-txt">—</span>
              </div>
            </div>
          </div>
          <div class="risk-layout">
            <div class="risk-kpi-cell">
              <div class="label">Risk Status</div>
              <div class="risk-level-wrap">
                <span class="risk-level-lbl" id="risk-level-lbl" style="color:var(--green)">—</span>
                <span class="risk-suffix" id="risk-suffix" style="color:var(--green)">Risk</span>
              </div>
              <div class="hero-subline" id="risk-scenario-lbl">Collecting 10-step baseline</div>
            </div>
            <div class="risk-track-wrap">
              <div class="risk-track-labels">
                <span class="risk-tl">Low &lt;0.30</span><span class="risk-tl">Medium</span>
                <span class="risk-tl">High ≥0.60</span><span class="risk-tl">Critical ≥0.85</span>
              </div>
              <div class="risk-track" id="risk-track">
                <div class="risk-fill" id="risk-fill" style="width:0%;background:var(--green)"></div>
                <div class="risk-pointer" id="risk-ptr" style="left:0%"></div>
              </div>
              <div class="risk-ticks">
                <span class="risk-tick mono">0.00</span><span class="risk-tick mono">0.25</span>
                <span class="risk-tick mono">0.50</span><span class="risk-tick mono">0.75</span>
                <span class="risk-tick mono">1.00</span>
              </div>
            </div>
            <div class="score-block risk-kpi-cell">
              <div class="label">Prediction Probability</div>
              <div class="score-num num" id="score-num" style="color:var(--green)">0.0000</div>
              <div class="score-sub">LR · Cutoff 0.50</div>
            </div>
            <div class="risk-kpi-cell">
              <div class="label">Detected Condition</div>
              <div class="hero-cond-val" id="hero-condition-lbl" style="color:var(--tx1)">Awaiting Buffer</div>
              <div class="hero-subline" id="hero-verdict-lbl">Monitoring telemetry</div>
            </div>
          </div>
        </div>

        <!-- Pipeline bar -->
        <div id="pipe-bar">
          <div class="ps" id="ps0"><div class="ps-icon">M</div><div class="ps-name">Monitor</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps1"><div class="ps-icon">T</div><div class="ps-name">Temporal</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps2"><div class="ps-icon">P</div><div class="ps-name">Predict</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps3"><div class="ps-icon">X</div><div class="ps-name">XAI</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps4"><div class="ps-icon">R</div><div class="ps-name">Root&nbsp;Cause</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps5"><div class="ps-icon">D</div><div class="ps-name">Decide</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps6"><div class="ps-icon">H</div><div class="ps-name">Heal</div></div>
          <div class="ps-arrow">›</div>
          <div class="ps" id="ps7"><div class="ps-icon">V</div><div class="ps-name">Verify</div></div>
        </div>
      </div>
    </section>

    <!-- ═══ TELEMETRY ═══ -->
    <section class="section" id="sec-telemetry">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--green)" aria-hidden="true"></span>Live Infrastructure Telemetry</h2>
          <div class="sec-sub">Real-time metrics from the active simulation scenario — all values sourced from the backend</div>
        </div>
        <div id="metric-row"></div>
      </div>
    </section>

    <!-- ═══ TEMPORAL INTELLIGENCE ═══ -->
    <section class="section" id="sec-temporal">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--violet)" aria-hidden="true"></span>Temporal Intelligence</h2>
          <div class="sec-sub">10-step sliding window — the predictive model analyzes behavioral trajectories, not individual snapshots. Hover over the chart for step-by-step values.</div>
        </div>
        <div id="temporal-area">
          <div class="chart-legend">
            <div class="leg-item"><div class="leg-dot" style="background:#f97316"></div>CPU (%)</div>
            <div class="leg-item"><div class="leg-dot" style="background:#6AA6FF"></div>Memory (%)</div>
            <div class="leg-item"><div class="leg-dot" style="background:#F5C45E"></div>Disk (%)</div>
            <div class="leg-item"><div class="leg-dot" style="background:#42D69C"></div>Net Sent (MB/s)</div>
            <div class="leg-item"><div class="leg-dot" style="background:#C1AAFF"></div>Net Recv (MB/s)</div>
          </div>
          <div class="chart-frame">
            <svg id="main-chart" role="img" aria-label="10-step temporal telemetry line chart" viewBox="0 0 900 250" preserveAspectRatio="none"></svg>
            <div id="chart-tooltip" class="chart-tooltip" hidden></div>
          </div>
          <div id="temporal-stats"></div>
        </div>
      </div>
    </section>

    <!-- ═══ AI FAILURE INTELLIGENCE ═══ -->
    <section class="section" id="sec-prediction">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--violet)" aria-hidden="true"></span>AI Failure Intelligence</h2>
          <div class="sec-sub">Logistic Regression model trained on Phase 3C temporal features — re-evaluated at each timestep</div>
        </div>
        <div class="pred-grid">
          <div class="surface">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;margin-bottom:1.125rem;">
              <div>
                <div class="label" style="margin-bottom:0.4rem;">Predicted Risk</div>
                <div style="font-size:1.75rem;font-weight:700;letter-spacing:-0.02em;transition:color .2s;" id="pred-risk-lbl">—</div>
              </div>
              <div style="text-align:right;">
                <div class="label" style="margin-bottom:0.4rem;">Prediction Score</div>
                <div style="font-size:1.5rem;font-weight:600;letter-spacing:-0.02em;transition:color .2s;" id="pred-score-lbl" class="num">0.0000</div>
              </div>
            </div>
            <div class="hdiv"></div>
            <div style="font-size:0.875rem;color:var(--tx2);line-height:1.55;">
              Prediction horizon: failure active <em>now</em> or within the next 10 timesteps
            </div>
            <div id="pred-status-msg" class="pred-pill-box">
              Awaiting temporal buffer…
            </div>
          </div>
          <div class="surface">
            <div class="label" style="margin-bottom:14px;">Model Configuration</div>
            <div style="display:flex;flex-direction:column;gap:8px;">
              <div class="cfg-row"><span class="cfg-k">Algorithm</span><span class="cfg-v">Logistic Regression</span></div>
              <div class="cfg-row"><span class="cfg-k">Regularization C</span><span class="cfg-v mono">1.0</span></div>
              <div class="cfg-row"><span class="cfg-k">Random seed</span><span class="cfg-v mono">42</span></div>
              <div class="cfg-row"><span class="cfg-k">Scaling</span><span class="cfg-v">StandardScaler</span></div>
              <div class="cfg-row"><span class="cfg-k">Feature count</span><span class="cfg-v">45 temporal</span></div>
              <div class="cfg-row"><span class="cfg-k">Train sequences</span><span class="cfg-v">120 (Phase 3C audit)</span></div>
              <div class="hdiv"></div>
              <div style="font-size:13px;color:var(--tx3);line-height:1.55;">
                LR selected over Gradient Boosting for native coefficient interpretability — no SHAP approximation required.
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ XAI: MODEL CONTRIBUTIONS ═══ -->
    <section class="section" id="sec-xai">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--violet)" aria-hidden="true"></span>Why Did the Model Decide This?</h2>
          <div class="sec-sub">Model contribution analysis — coefficient attribution per feature (scaled value × LR coefficient). Deterministic, exact, no approximation.</div>
        </div>
        <div id="xai-content">
          <div class="empty-state">
            <div class="empty-state-icon">◌</div>
            <div class="empty-state-title">Awaiting Prediction</div>
            <div class="empty-state-sub">Contributions will appear once the temporal buffer is warm and a live prediction is generated.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ INCIDENT INTELLIGENCE ═══ -->
    <section class="section" id="sec-rootcause">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--amber)" aria-hidden="true"></span>Likely Failure Category</h2>
          <div class="sec-sub">Evidence-based model interpretation of XAI attributions — does not establish mechanical causality</div>
        </div>
        <div id="rc-content">
          <div class="empty-state">
            <div class="empty-state-icon">○</div>
            <div class="empty-state-title">No Active Incident</div>
            <div class="empty-state-sub">Failure category inference appears once a prediction is live.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ DECISION & RECOVERY ═══ -->
    <section class="section" id="sec-decision">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--amber)" aria-hidden="true"></span>Autonomous Decision &amp; Recovery</h2>
          <div class="sec-sub">Decision engine selects a recovery action based on the inferred failure category. Healing is simulated — not production.</div>
        </div>
        <div id="dec-content">
          <div class="empty-state">
            <div class="empty-state-icon">○</div>
            <div class="empty-state-title">Decision Engine Idle</div>
            <div class="empty-state-sub">Engine activates when risk reaches HIGH or CRITICAL threshold.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ RECOVERY VERIFICATION ═══ -->
    <section class="section" id="sec-verification">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--green)" aria-hidden="true"></span>Recovery Verification</h2>
          <div class="sec-sub">Post-healing re-evaluation — same ML model, simulated normal telemetry sequence. Detect → Act → Verify.</div>
        </div>
        <div id="ver-content">
          <div class="empty-state">
            <div class="empty-state-icon">○</div>
            <div class="empty-state-title">No Recovery Executed</div>
            <div class="empty-state-sub">Verification runs automatically after a HIGH or CRITICAL risk triggers a healing action.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ EVENT TIMELINE ═══ -->
    <section class="section" id="sec-timeline">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--blue)" aria-hidden="true"></span>Incident &amp; Event Timeline</h2>
          <div class="sec-sub">Chronological pipeline event log — predictions, actions, verifications</div>
        </div>
        <div id="tl-list"></div>
      </div>
    </section>

    <!-- ═══ SIMULATION LAB ═══ -->
    <section class="section" id="sec-simulation">
      <div class="sec-inner">
        <div class="sec-head">
          <h2 class="sec-title"><span class="sec-dot" style="background:var(--blue)" aria-hidden="true"></span>Simulation Lab</h2>
          <div class="sec-sub">Inject controlled infrastructure failure scenarios into the predictive AI pipeline</div>
        </div>
        <div class="sim-grid">
          <button type="button" class="sim-card sel" aria-pressed="true" data-s="normal" onclick="pickSim(this)">
            <div class="sc-icon" aria-hidden="true">◉</div>
            <div class="sc-name">Normal Baseline</div>
            <div class="sc-desc">Healthy operation with expected variance</div>
          </button>
          <button type="button" class="sim-card" aria-pressed="false" data-s="cpu_spike" onclick="pickSim(this)">
            <div class="sc-icon" aria-hidden="true">▲</div>
            <div class="sc-name">CPU Spike</div>
            <div class="sc-desc">Sudden sustained CPU resource overload</div>
          </button>
          <button type="button" class="sim-card" aria-pressed="false" data-s="memory_leak" onclick="pickSim(this)">
            <div class="sc-icon" aria-hidden="true">⊛</div>
            <div class="sc-name">Memory Leak</div>
            <div class="sc-desc">Progressive memory consumption</div>
          </button>
          <button type="button" class="sim-card" aria-pressed="false" data-s="disk_full" onclick="pickSim(this)">
            <div class="sc-icon" aria-hidden="true">▦</div>
            <div class="sc-name">Disk Exhaustion</div>
            <div class="sc-desc">Gradual storage depletion</div>
          </button>
          <button type="button" class="sim-card" aria-pressed="false" data-s="network_issue" onclick="pickSim(this)">
            <div class="sc-icon" aria-hidden="true">⊙</div>
            <div class="sc-name">Network Degradation</div>
            <div class="sc-desc">Throughput and packet loss degradation</div>
          </button>
          <button type="button" class="sim-card" aria-pressed="false" data-s="combined" onclick="pickSim(this)">
            <div class="sc-icon" aria-hidden="true">✦</div>
            <div class="sc-name">Combined Failure</div>
            <div class="sc-desc">Multi-resource simultaneous degradation</div>
          </button>
        </div>
        <button type="button" id="run-sim" onclick="runSim()">
          <svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
          Run Simulation
        </button>
        <div class="sim-active-box">
          <div class="sim-active-dot" aria-hidden="true"></div>
          <span style="font-size:0.78125rem;color:var(--tx3);margin-right:0.25rem;">Running Scenario:</span>
          <span id="sim-active-name">Normal Baseline</span>
        </div>
      </div>
    </section>

  </main>
</div>

<script>
// ================================================================
// STATE & TAB SESSION ISOLATION
// ================================================================
const TAB_SID = (window.crypto && crypto.randomUUID)
  ? crypto.randomUUID()
  : ('tab_' + Math.random().toString(36).slice(2, 10) + '_' + Date.now().toString(36));

const S = {
  scenario: 'normal',
  hBuf: { cpu_percent:[], memory_percent:[], disk_percent:[], net_bytes_sent_rate:[], net_bytes_recv_rate:[] },
  HMAX: 22,
  events: [],
  EMAX: 50,
  lastHealId: null,

  // Active simulation & concurrency control
  simPlaying: false,
  simStarting: false,
  statusInFlight: false,
  idleInFlight: false,
  activeRunId: 0,
  localToken: 0,
  stepQueue: [],
  statusTimer: null,
  playbackTimer: null,
  idleTimer: null,
  abortCtrl: null,

  // Persistent components state for the active scenario session
  latestValidPrediction: null,
  latestXAI: null,
  latestRC: null,
  latestDecision: null,
  latestHealing: null,
};

const MCFG = [
  { key:'cpu_percent',          lbl:'CPU',      unit:'%',    col:'#f97316' },
  { key:'memory_percent',       lbl:'Memory',   unit:'%',    col:'#6AA6FF' },
  { key:'disk_percent',         lbl:'Disk',     unit:'%',    col:'#F5C45E' },
  { key:'net_bytes_sent_rate',  lbl:'Net Sent', unit:'MB/s', col:'#42D69C' },
  { key:'net_bytes_recv_rate',  lbl:'Net Recv', unit:'MB/s', col:'#C1AAFF' },
];

function rcol(lvl) { return {LOW:'#42D69C',MEDIUM:'#F5C45E',HIGH:'#FB923C',CRITICAL:'#F47B82',WARMING_UP:'#6AA6FF'}[lvl]||'#A3ADBD'; }
function rbg(lvl)  { return {LOW:'rgba(66,214,156,.14)',MEDIUM:'rgba(245,196,94,.15)',HIGH:'rgba(251,146,60,.15)',CRITICAL:'rgba(244,123,130,.16)',WARMING_UP:'rgba(106,166,255,.15)'}[lvl]||'transparent'; }
function rsurface(lvl) { return {LOW:'rgba(66,214,156,.065)',MEDIUM:'rgba(245,196,94,.065)',HIGH:'rgba(251,146,60,.075)',CRITICAL:'rgba(244,123,130,.08)',WARMING_UP:'rgba(106,166,255,.065)'}[lvl]||'var(--glass-1)'; }
const $ = id => document.getElementById(id);

// ================================================================
// SIDEBAR
// ================================================================
let sbOpen = true;
function toggleSb() {
  sbOpen = !sbOpen;
  document.getElementById('sidebar').classList.toggle('collapsed', !sbOpen);
  document.body.classList.toggle('sb-collapsed', !sbOpen);
  const btn = document.querySelector('.sb-toggle');
  if (btn) btn.setAttribute('aria-expanded', String(sbOpen));
}
function sbClick(el) {
  document.querySelectorAll('.sb-item').forEach(i=>i.classList.remove('active'));
  el.classList.add('active');
  const href = el.getAttribute('href');
  const target = href && document.querySelector(href);
  const scroller = $('content');
  if (target && scroller) {
    if (window.event) window.event.preventDefault();
    scroller.scrollTo({ top: Math.max(0, target.offsetTop), behavior: 'smooth' });
  }
}

// ================================================================
// SIMULATION LIFECYCLE & DEDUPLICATION
// ================================================================
function stopAllLoops() {
  if (S.statusTimer)   { clearTimeout(S.statusTimer);   S.statusTimer = null; }
  if (S.playbackTimer) { clearTimeout(S.playbackTimer); S.playbackTimer = null; }
  if (S.idleTimer)     { clearTimeout(S.idleTimer);     S.idleTimer = null; }
  if (S.abortCtrl)     { try { S.abortCtrl.abort(); } catch (_) {} S.abortCtrl = null; }
  S.statusInFlight = false;
  S.idleInFlight = false;
}

function setRunBtnBusy(busy, labelText) {
  const btn = $('run-sim');
  if (!btn) return;
  btn.disabled = busy;
  btn.style.opacity = busy ? '0.72' : '';
  btn.style.cursor = busy ? 'wait' : 'pointer';
  const svgHtml = '<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg> ';
  btn.innerHTML = svgHtml + (labelText || 'Run Simulation');
}

function setTelIndicator(txt, col) {
  const t = $('tel-txt'), d = $('tel-dot');
  if (t) t.textContent = txt;
  if (d && col) d.style.background = col;
  const hs = $('hero-sim-state'), hd = $('hero-sim-dot');
  if (hs) hs.textContent = txt;
  if (hd && col) hd.style.background = col;
}

function pickSim(el) {
  document.querySelectorAll('.sim-card').forEach(c=>{
    c.classList.remove('sel');
    c.setAttribute('aria-pressed', 'false');
  });
  el.classList.add('sel');
  el.setAttribute('aria-pressed', 'true');
  S.scenario = el.dataset.s;
}

function runSim() {
  if (S.simStarting) return; // Prevent rapid double-click duplicate requests
  S.simStarting = true;
  S.localToken += 1;
  const myToken = S.localToken;

  stopAllLoops();
  S.abortCtrl = new AbortController();
  S.stepQueue = [];
  S.simPlaying = true;

  Object.keys(S.hBuf).forEach(k=>S.hBuf[k]=[]);
  S.lastHeal = null;
  S.lastHealId = null;
  S.latestValidPrediction = null;
  S.latestXAI = null;
  S.latestRC = null;
  S.latestDecision = null;
  S.latestHealing = null;

  // Reset UI cards immediately to honest waiting/buffer state for new scenario
  renderXAI(null);
  renderRC(null);
  renderDecision(null, null);
  renderVerif(null);
  setPipe(0);

  const nm = document.querySelector('.sim-card.sel .sc-name')?.textContent || S.scenario;
  $('sim-active-name').textContent = nm;
  if ($('hero-scenario-name')) $('hero-scenario-name').textContent = nm;
  if ($('risk-scenario-lbl')) $('risk-scenario-lbl').textContent = 'Collecting 10-step baseline';
  if ($('hero-condition-lbl')) { $('hero-condition-lbl').textContent = 'Awaiting Buffer'; $('hero-condition-lbl').style.color = 'var(--tx1)'; }
  if ($('hero-verdict-lbl')) $('hero-verdict-lbl').textContent = 'Awaiting 10-step window';
  const tt = $('chart-tooltip'); if (tt) tt.hidden = true;
  setRunBtnBusy(true, 'Running Simulation...');
  setTelIndicator('Running simulation', 'var(--blue)');
  addEv('info','SIMULATION',`Scenario activated: ${nm}`);

  fetch('/api/simulate/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scenario: S.scenario, sid: TAB_SID, max_steps: 25 }),
    signal: S.abortCtrl.signal,
  })
    .then(r => r.json())
    .then(startData => {
      S.simStarting = false;
      if (myToken !== S.localToken) return;
      if (startData.error) {
        setRunBtnBusy(false, 'Run Simulation');
        S.simPlaying = false;
        addEv('alert', 'API ERROR', startData.message || startData.error);
        return;
      }
      S.activeRunId = startData.run_id;
      pollSimulationStatus(myToken, startData.run_id, 0);
    })
    .catch(err => {
      S.simStarting = false;
      if (myToken !== S.localToken || err.name === 'AbortError') return;
      setRunBtnBusy(false, 'Run Simulation');
      S.simPlaying = false;
      setTelIndicator('Error', 'var(--red)');
      addEv('alert', 'FETCH ERROR', err.toString());
    });
}

// ================================================================
// EVENTS / TIMELINE
// ================================================================
function addEv(type, cat, msg) {
  const n=new Date(), ts=`${n.getHours().toString().padStart(2,'0')}:${n.getMinutes().toString().padStart(2,'0')}:${n.getSeconds().toString().padStart(2,'0')}`;
  const cm={info:'#60a5fa',success:'#34d399',warning:'#fbbf24',alert:'#f87171',action:'#fb923c'};
  S.events.unshift({ts, cat, msg, col: cm[type]||'#A3ADBD'});
  if (S.events.length > S.EMAX) S.events.length = S.EMAX;
  renderTimeline();
}
function renderTimeline() {
  const el=$('tl-list'); if(!el) return;
  el.innerHTML = S.events.map((e,i) => `
    <div class="tl-item">
      <div class="tl-ts">${e.ts}</div>
      <div class="tl-track">
        <div class="tl-dot" style="background:${e.col}"></div>
        ${i < S.events.length-1 ? '<div class="tl-line"></div>' : ''}
      </div>
      <div class="tl-body">
        <div class="tl-cat" style="color:${e.col}">${e.cat}</div>
        <div class="tl-msg">${e.msg}</div>
      </div>
    </div>`).join('');
}

// ================================================================
// PIPELINE
// ================================================================
function setPipe(active) {
  for(let i=0;i<8;i++){
    const el=$(`ps${i}`); if(!el) continue;
    el.classList.remove('done','active');
    if(i<active) el.classList.add('done');
    else if(i===active) el.classList.add('active');
  }
}

// ================================================================
// SPARKLINE SVG
// ================================================================
function spark(vals, col, h=46) {
  if(!vals||vals.length<2) return `<svg style="width:100%;height:${h}px"></svg>`;
  const mn=Math.min(...vals), mx=Math.max(...vals), rng=mx-mn||.001;
  const W=180, pad=3;
  const pts=vals.map((v,i)=>[
    (pad + (i/(vals.length-1))*(W-pad*2)).toFixed(1),
    (h-pad - ((v-mn)/rng)*(h-pad*2)).toFixed(1)
  ]);
  const line=`M${pts[0].join(',')}${pts.slice(1).map(p=>`L${p.join(',')}`).join('')}`;
  const area=`${line} L${pts[pts.length-1][0]},${h} L${pts[0][0]},${h} Z`;
  const gid=`sg${col.replace('#','')}`;
  return `<svg viewBox="0 0 ${W} ${h}" preserveAspectRatio="none" style="width:100%;height:${h}px">
    <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${col}" stop-opacity=".26"/>
      <stop offset="100%" stop-color="${col}" stop-opacity="0"/>
    </linearGradient></defs>
    <path d="${area}" fill="url(#${gid})"/>
    <path d="${line}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="${pts[pts.length-1][0]}" cy="${pts[pts.length-1][1]}" r="3" fill="${col}"/>
  </svg>`;
}

// ================================================================
// MULTI-LINE CHART & READABLE HOVER TOOLTIP
// ================================================================
const CHART_GEOM = { W: 900, H: 250, pL: 52, pR: 66, pT: 20, pB: 30 };

function mlChart(datasets, hoverIdx=-1) {
  const { W, H, pL, pR, pT, pB } = CHART_GEOM;
  if(!datasets||!datasets[0]||datasets[0].values.length<2) return '';
  const n=datasets[0].values.length;
  const cW=W-pL-pR, cH=H-pT-pB;
  let out='';
  // Horizontal & vertical gridlines
  for(let g=0;g<=4;g++){
    const y=pT+(g/4)*cH;
    out+=`<line x1="${pL}" y1="${y.toFixed(1)}" x2="${W-pR}" y2="${y.toFixed(1)}" stroke="rgba(255,255,255,0.06)" stroke-width="1" stroke-dasharray="3,5"/>`;
  }
  for(let g=0;g<n;g++){
    const x=pL+(g/(n-1))*cW;
    out+=`<line x1="${x.toFixed(1)}" y1="${pT}" x2="${x.toFixed(1)}" y2="${H-pB}" stroke="rgba(255,255,255,0.03)" stroke-width="1"/>`;
    const tLbl = (g === n - 1) ? 'NOW' : `t-${(n - 1 - g)}`;
    out+=`<text x="${x.toFixed(1)}" y="${(H-pB+18).toFixed(1)}" font-size="11" fill="#8F9BAE" text-anchor="middle" font-family="'JetBrains Mono', monospace">${tLbl}</text>`;
  }
  // Y-axis ticks
  for(let g=0;g<=4;g++){
    const y=pT+(g/4)*cH;
    out+=`<text x="${pL-9}" y="${y.toFixed(1)}" font-size="11.5" fill="#A3ADBD" text-anchor="end" dominant-baseline="middle" font-family="'JetBrains Mono', monospace">${(100-g*25)}%</text>`;
  }
  // Series lines + collect endpoint labels to avoid overlap
  const endLabels=[];
  datasets.forEach(ds=>{
    if(!ds.values||ds.values.length<2) return;
    const mn=Math.min(...ds.values), mx=Math.max(...ds.values), rng=mx-mn||.001;
    const pts=ds.values.map((v,i)=>[
      (pL+(i/(n-1))*cW),
      (pT+cH-((v-mn)/rng)*cH)
    ]);
    const lp=`M${pts[0].map(z=>z.toFixed(1)).join(',')}${pts.slice(1).map(p=>`L${p.map(z=>z.toFixed(1)).join(',')}`).join('')}`;
    out+=`<path d="${lp}" fill="none" stroke="${ds.col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
    const lpt=pts[pts.length-1];
    out+=`<circle cx="${lpt[0].toFixed(1)}" cy="${lpt[1].toFixed(1)}" r="3.4" fill="${ds.col}"/>`;
    if(hoverIdx>=0 && hoverIdx<pts.length){
      const hp=pts[hoverIdx];
      out+=`<circle cx="${hp[0].toFixed(1)}" cy="${hp[1].toFixed(1)}" r="4.6" fill="${ds.col}" stroke="#F1F3F7" stroke-width="1.5"/>`;
    }
    endLabels.push({ y: lpt[1], col: ds.col, text: ds.values[ds.values.length-1].toFixed(1) });
  });
  // De-overlap right-edge value labels
  endLabels.sort((a,b)=>a.y-b.y);
  const minGap=16;
  for(let i=1;i<endLabels.length;i++){
    if(endLabels[i].y-endLabels[i-1].y<minGap) endLabels[i].y=endLabels[i-1].y+minGap;
  }
  const maxY=H-pB-6;
  if(endLabels.length && endLabels[endLabels.length-1].y>maxY){
    endLabels[endLabels.length-1].y=maxY;
    for(let i=endLabels.length-2;i>=0;i--){
      if(endLabels[i+1].y-endLabels[i].y<minGap) endLabels[i].y=endLabels[i+1].y-minGap;
    }
  }
  endLabels.forEach(el=>{
    out+=`<text x="${(W-pR+9).toFixed(1)}" y="${el.y.toFixed(1)}" font-size="11.5" font-weight="600" fill="${el.col}" dominant-baseline="middle" font-family="'JetBrains Mono', monospace">${el.text}</text>`;
  });
  // Hover vertical guide
  if(hoverIdx>=0 && hoverIdx<n){
    const hx=(pL+(hoverIdx/(n-1))*cW).toFixed(1);
    out+=`<line x1="${hx}" y1="${pT}" x2="${hx}" y2="${H-pB}" stroke="rgba(241,243,247,0.40)" stroke-width="1"/>`;
  }
  // NOW marker line
  out+=`<line x1="${W-pR}" y1="${pT}" x2="${W-pR}" y2="${H-pB}" stroke="rgba(255,255,255,0.18)" stroke-width="1" stroke-dasharray="3,4"/>`;
  return out;
}

function bindChartTooltip() {
  const mc=$('main-chart'), tt=$('chart-tooltip');
  if(!mc||!tt||mc.dataset.tipBound) return;
  mc.dataset.tipBound='1';
  mc.addEventListener('mousemove', e=>{
    const dsList=S.lastChartDatasets;
    if(!dsList||!dsList[0]||dsList[0].values.length<2){ tt.hidden=true; return; }
    const rect=mc.getBoundingClientRect();
    const { W, pL, pR } = CHART_GEOM;
    const relX=((e.clientX-rect.left)/rect.width)*W;
    const n=dsList[0].values.length, cW=W-pL-pR;
    const frac=Math.max(0, Math.min(1, (relX-pL)/cW));
    const idx=Math.round(frac*(n-1));
    mc.innerHTML=mlChart(dsList, idx);
    const stepLbl = (idx === n - 1) ? 'Current Step (NOW)' : `Step t-${n - 1 - idx}`;
    const rows=dsList.map(d=>`<div class="chart-tooltip-row"><span style="color:${d.col};font-weight:600;">${d.lbl}</span><span class="num" style="font-weight:600;color:var(--tx1);">${d.values[idx].toFixed(2)} ${d.unit}</span></div>`).join('');
    tt.innerHTML=`<div class="chart-tooltip-head">${stepLbl}</div>${rows}`;
    tt.hidden=false;
    const tipX=Math.min(Math.max(8, e.clientX-rect.left+14), Math.max(8, rect.width-220));
    tt.style.left=`${tipX}px`;
  });
  mc.addEventListener('mouseleave', ()=>{
    tt.hidden=true;
    if(S.lastChartDatasets && $('main-chart')) $('main-chart').innerHTML=mlChart(S.lastChartDatasets, -1);
  });
}

// ================================================================
// RENDER OVERVIEW
// ================================================================
function renderOverview(data, holdMitigated) {
  const pred=data.prediction, rl=pred.risk_level, rs=pred.risk_score;
  const col=rcol(rl), bg=rbg(rl), isWarm=(pred.status==='WARMING_UP');
  const descMap={
    WARMING_UP:'Collecting temporal history — prediction activates after 10 timesteps are buffered.',
    LOW:'No impending failure predicted within the current 10-step horizon. System is operating normally.',
    MEDIUM:'Temporal trajectory shows elevated patterns. System is under observation.',
    HIGH:'Temporal features indicate high failure probability. Decision engine has been engaged.',
    CRITICAL:'Critical failure risk. Immediate simulated recovery triggered by the decision engine.',
  };
  const activeTitle = document.querySelector('.sim-card.sel .sc-name')?.textContent || (S.scenario||'').replace(/_/g,' ').replace(/\b\w/g,c=>c.toUpperCase());
  if ($('hero-scenario-name')) $('hero-scenario-name').textContent = activeTitle || 'Normal Baseline';
  $('risk-desc').textContent = descMap[rl]||'';
  $('risk-level-lbl').textContent = rl||'—';
  $('risk-level-lbl').style.color = col;
  if ($('risk-suffix')) {
    $('risk-suffix').textContent = isWarm ? '' : 'Risk';
    $('risk-suffix').style.color = col;
  }
  const bandMap = {
    LOW: 'Band: < 0.30 · Nominal',
    MEDIUM: 'Band: 0.30 – 0.59 · Observation',
    HIGH: 'Band: 0.60 – 0.84 · Alert Gate',
    CRITICAL: 'Band: >= 0.85 · Critical',
    WARMING_UP: 'Collecting 10-step baseline',
  };
  $('risk-scenario-lbl').textContent = bandMap[rl] || (activeTitle || 'Monitoring');
  $('score-num').textContent = rs.toFixed(4);
  $('score-num').style.color = col;

  const pct = Math.min(rs*100,100);
  $('risk-fill').style.width = `${pct.toFixed(1)}%`;
  $('risk-fill').style.background = col;
  $('risk-ptr').style.left = `calc(${pct.toFixed(1)}% - 1.5px)`;

  const chip=$('status-chip');
  chip.style.color=col; chip.style.background=bg;
  $('status-chip-dot').style.background=col;
  $('status-chip-txt').textContent=isWarm?'WARMING UP':`${rl} RISK`;

  const nb=$('nav-risk-badge');
  nb.textContent=isWarm?'INIT':`${rl} RISK`; nb.style.color=col; nb.style.background=bg;

  // Detected Condition & Recovery summary in hero card
  const rcObj = holdMitigated ? S.latestRC : (data.root_cause && data.root_cause.category && data.root_cause.category !== 'N/A' ? data.root_cause : S.latestRC);
  const cat = rcObj?.category;
  const catCol = {'CPU Spike':'#f97316','Memory Leak':'#60a5fa','Disk Exhaustion':'#fbbf24','Network Degradation':'#a78bfa','Combined Failure':'#f87171','Unknown / Mixed':'#A3ADBD','No Active Failure':'#34d399','Elevated Variance':'#fbbf24'};
  if ($('hero-condition-lbl')) {
    $('hero-condition-lbl').textContent = isWarm ? 'Collecting Buffer' : (cat || 'Monitoring');
    $('hero-condition-lbl').style.color = isWarm ? 'var(--blue)' : (catCol[cat] || col);
  }
  const healObj = (data.healing && data.healing.status === 'Executed') ? data.healing : S.latestHealing;
  if ($('hero-verdict-lbl')) {
    if (isWarm) {
      $('hero-verdict-lbl').textContent = `Step ${pred.buffer_count||0}/${pred.buffer_target||10} buffered`;
    } else if (healObj && healObj.status === 'Executed') {
      $('hero-verdict-lbl').textContent = `Verdict: ${healObj.verification}`;
    } else {
      $('hero-verdict-lbl').textContent = data.decision?.recommended_action || 'Monitoring telemetry';
    }
  }

  // Prediction section
  $('pred-risk-lbl').textContent=rl; $('pred-risk-lbl').style.color=col;
  $('pred-score-lbl').textContent=rs.toFixed(4); $('pred-score-lbl').style.color=col;
  const bufInfo = (pred.buffer_count && pred.buffer_target) ? ` (${pred.buffer_count}/${pred.buffer_target})` : '';
  $('pred-status-msg').textContent=isWarm?`Warming up — building 10-step temporal buffer${bufInfo}…`:`Label: ${pred.label===1?'FAILURE RISK':'NOMINAL'} · Status: LIVE`;
  $('pred-status-msg').style.color=isWarm?'var(--tx2)':col;
}

// ================================================================
// RENDER METRICS
// ================================================================
function renderMetrics(tel) {
  MCFG.forEach(m=>{ const v=tel[m.key]; if(v!==undefined){ S.hBuf[m.key].push(parseFloat(v.toFixed(4))); if(S.hBuf[m.key].length>S.HMAX) S.hBuf[m.key].shift(); }});
  const el=$('metric-row'); if(!el) return;
  let h='';
  MCFG.forEach(m=>{
    const v=tel[m.key], buf=S.hBuf[m.key], prev=buf.length>=2?buf[buf.length-2]:v;
    const d=v!==undefined?(v-prev):0;
    const ds=d>0.05?'▲':(d<-0.05?'▼':'—');
    const dc=d>0.05?'#f87171':(d<-0.05?'#34d399':'#A3ADBD');
    h+=`<div class="mc">
      <div class="mc-name">${m.lbl}</div>
      <div class="mc-val num">${v!==undefined?v.toFixed(2):'—'}<span class="mc-unit">${m.unit}</span></div>
      <div class="mc-spark">${spark(buf,m.col,42)}</div>
      <div class="mc-delta" style="color:${dc}"><span>${ds}</span><span style="color:var(--tx2);">${Math.abs(d).toFixed(2)} ${m.unit}</span></div>
    </div>`;
  });
  el.innerHTML=h;
}

// ================================================================
// RENDER TEMPORAL
// ================================================================
function renderTemporal() {
  const datasets=MCFG.map(m=>({ lbl:m.lbl, unit:m.unit, col:m.col, values:S.hBuf[m.key].slice(-10) }));
  S.lastChartDatasets=datasets;
  const mc=$('main-chart'); if(mc){ mc.innerHTML=mlChart(datasets, -1); bindChartTooltip(); }
  const st=$('temporal-stats'); if(!st) return;
  let h='';
  MCFG.forEach(m=>{
    const buf=S.hBuf[m.key].slice(-10), last=buf[buf.length-1];
    const slope=buf.length>=2?(buf[buf.length-1]-buf[0]):0;
    const sd=slope>0.5?'▲':(slope<-0.5?'▼':'→');
    const sc=slope>0.5?'#f87171':(slope<-0.5?'#34d399':'#A3ADBD');
    h+=`<div class="ts-cell">
      <div class="ts-name">${m.lbl}</div>
      <div class="ts-val num">${last!==undefined?last.toFixed(2):'—'}<span style="font-size:12px;color:var(--tx2);margin-left:3px;">${m.unit}</span></div>
      <div class="ts-delta" style="color:${sc}">${sd} ${Math.abs(slope).toFixed(2)}</div>
    </div>`;
  });
  st.innerHTML=h;
}

// ================================================================
// RENDER XAI
// ================================================================
function renderXAI(xai) {
  const el=$('xai-content'); if(!el) return;
  const data = (xai && xai.top_features && xai.top_features.length) ? xai : S.latestXAI;
  if(!data || !data.top_features || !data.top_features.length){
    el.innerHTML=`<div class="empty-state"><div class="empty-state-icon">◌</div><div class="empty-state-title">Awaiting Prediction</div><div class="empty-state-sub">XAI contributions appear once a live prediction is generated.</div></div>`;
    return;
  }
  const maxA=Math.max(...data.top_features.map(f=>f.abs_contribution));
  const nPos=data.top_features.filter(f=>f.direction==='positive').length;
  const nNeg=data.top_features.filter(f=>f.direction==='negative').length;
  let interp='Evidence shows a moderate mix of risk-increasing and risk-reducing factors.';
  if(nPos>=4) interp='Multiple features are actively increasing failure probability. The model sees strong risk signals.';
  else if(nNeg>=4) interp='Most contributing features are suppressing failure probability. System trajectory appears stable from the model\'s perspective.';
  else if(nPos>=3) interp='More features push toward failure than away. Elevated caution is warranted.';

  let h=`<div class="xai-card"><div class="xai-intro">${interp}</div>`;
  data.top_features.forEach((f,i)=>{
    const isP=f.direction==='positive';
    const col=isP?'#f87171':'#60a5fa';
    const cbg=isP?'rgba(248,113,113,.15)':'rgba(96,165,250,.15)';
    const w=maxA>0?((f.abs_contribution/maxA)*100).toFixed(1):0;
    const sign=isP?'+':'';
    h+=`<div class="xai-row">
      <div class="xai-rank">#${i+1}</div>
      <div class="xai-name" title="${f.feature}">${f.human_readable_name}</div>
      <div class="xai-bar">
        <div class="xai-track"><div class="xai-fill" style="width:${w}%;background:${col}"></div></div>
      </div>
      <div class="xai-val mono" style="color:${col}">${sign}${f.contribution.toFixed(4)}</div>
      <div class="xai-dir" style="color:${col};background:${cbg}">${isP?'RISK ↑':'RISK ↓'}</div>
    </div>`;
  });
  h+=`<div class="xai-footer">Method: Logistic Regression linear coefficient attribution — contribution = (scaled feature value) × (model coefficient). Deterministic and mathematically exact for LR. No SHAP approximation. Positive values increase failure probability; negative values decrease it.</div></div>`;
  el.innerHTML=h;
}

// ================================================================
// RENDER ROOT CAUSE
// ================================================================
function renderRC(rc) {
  const el=$('rc-content'); if(!el) return;
  const data = (rc && rc.category && rc.category !== 'N/A') ? rc : S.latestRC;
  if(!data || data.category==='N/A'){
    el.innerHTML=`<div class="empty-state"><div class="empty-state-icon">○</div><div class="empty-state-title">No Active Incident</div><div class="empty-state-sub">Root-cause inference appears once a prediction is live.</div></div>`;
    return;
  }
  const catCol={'CPU Spike':'#f97316','Memory Leak':'#60a5fa','Disk Exhaustion':'#fbbf24','Network Degradation':'#a78bfa','Combined Failure':'#f87171','Unknown / Mixed':'#A3ADBD','No Active Failure':'#34d399','Elevated Variance':'#fbbf24'};
  const col=catCol[data.category]||'#fbbf24';
  const isNominal=data.category==='No Active Failure'||data.category==='Elevated Variance';
  const evCol={CPU:'#f97316',Memory:'#60a5fa',Disk:'#fbbf24',Network:'#a78bfa'};
  const maxE=data.evidence_scores?Math.max(...Object.values(data.evidence_scores)):1;
  let evH='';
  if(data.evidence_scores) {
    Object.entries(data.evidence_scores).forEach(([k,v])=>{
      const w=maxE>0?((v/maxE)*100).toFixed(1):0;
      const ec=evCol[k]||'#A3ADBD';
      const str=isNominal?'Baseline share':(v>0.4?'Strong evidence':(v>0.2?'Moderate evidence':'Weak evidence'));
      evH+=`<div class="ev-item">
        <div class="ev-header"><span class="ev-label">${k}</span><span class="ev-strength" style="color:${ec}">${str}</span></div>
        <div class="ev-track"><div class="ev-fill" style="width:${w}%;background:${ec}"></div></div>
      </div>`;
    });
  }
  const catNote=data.category==='No Active Failure'
    ?'Model failure probability is in the LOW tier; small baseline fluctuations are within normal operating variance.'
    :(data.category==='Elevated Variance'
      ?'Model failure probability is in the MEDIUM observation band (0.30–0.59); below active intervention criteria.'
      :'Evidence-based model interpretation of XAI attributions. Does not establish mechanical causality.');
  el.innerHTML=`<div class="rc-card"><div class="rc-layout">
    <div>
      <div class="label" style="margin-bottom:8px;">Inferred Category</div>
      <div class="rc-cat-name" style="color:${col}">${data.category}</div>
      <div class="rc-cat-note">${catNote}</div>
    </div>
    <div>
      <div class="label" style="margin-bottom:14px;">Evidence Breakdown</div>
      ${evH}
      ${data.explanation_text?`<div class="rc-explain">${data.explanation_text}</div>`:''}
    </div>
  </div></div>`;
}

// ================================================================
// RENDER DECISION
// ================================================================
function renderDecision(dec, heal) {
  const el=$('dec-content'); if(!el) return;
  const h = (heal && heal.status === 'Executed') ? heal : S.latestHealing;
  const d = (dec && dec.recommended_action && !dec.recommended_action.includes('Waiting')) ? dec : (S.latestDecision || dec || {});
  const healed = (h && h.status === 'Executed');
  if(!healed){
    el.innerHTML=`<div class="dec-card"><div class="dec-grid">
      <div><div class="dec-field-label">Recommended Recovery</div><div class="dec-field-val">${d.recommended_action||'Monitoring telemetry'}</div><div class="dec-reason">${d.reason||'Risk level within acceptable baseline.'}</div></div>
      <div class="dec-vdiv"></div>
      <div><div class="dec-field-label">Engine Status</div><div class="dec-field-val" style="color:var(--tx2)">Monitoring — below action threshold</div><div style="margin-top:12px;"><span class="chip" style="color:var(--tx2);background:var(--glass-2);">IDLE</span></div></div>
    </div></div>`;
    return;
  }
  el.innerHTML=`<div class="dec-card"><div class="dec-grid">
    <div>
      <div class="dec-field-label">Policy Decision</div>
      <div class="dec-field-val">${d.recommended_action||h.action||'—'}</div>
      <div class="dec-reason">${d.reason||'Automated policy triggered by risk threshold.'}</div>
    </div>
    <div class="dec-vdiv"></div>
    <div>
      <div class="dec-field-label">Simulated Recovery Action</div>
      <div class="dec-field-val" style="color:var(--amber)">${h.action||'—'}</div>
      <div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap;">
        <span class="chip" style="color:var(--amber);background:rgba(245,196,94,.14);">SIMULATED ACTION</span>
        <span class="chip" style="color:var(--green);background:rgba(66,214,156,.14);">EXECUTED</span>
        <span class="chip" style="color:var(--tx2);background:var(--glass-2);">NOT PRODUCTION</span>
      </div>
    </div>
  </div></div>`;
}

// ================================================================
// RENDER VERIFICATION
// ================================================================
function renderVerif(heal) {
  const el=$('ver-content'); if(!el) return;
  const h = (heal && heal.status === 'Executed' && heal.evidence) ? heal : S.latestHealing;
  if(!h || h.status!=='Executed' || !h.evidence){
    el.innerHTML=`<div class="empty-state"><div class="empty-state-icon">○</div><div class="empty-state-title">No Recovery Executed</div><div class="empty-state-sub">Verification runs after HIGH or CRITICAL risk triggers healing.</div></div>`;
    return;
  }
  const bef=h.evidence.before, aft=h.evidence.after, ver=h.verification;
  const vm={RECOVERED:{col:'#42D69C',bg:'rgba(66,214,156,.16)',lbl:'RECOVERED'},NOT_RECOVERED:{col:'#F47B82',bg:'rgba(244,123,130,.16)',lbl:'NOT RECOVERED'},INCONCLUSIVE:{col:'#F5C45E',bg:'rgba(245,196,94,.16)',lbl:'INCONCLUSIVE'}};
  const vs=vm[ver]||{col:'#A3ADBD',bg:'transparent',lbl:ver||'—'};
  const delta=bef&&aft?(bef.risk_score-aft.risk_score):null;
  const improved=delta!==null&&delta>0;
  el.innerHTML=`<div class="ver-layout">
    <div class="ver-side" style="background:linear-gradient(155deg, ${rsurface(bef?.risk_level)}, var(--glass-1))">
      <div class="ver-side-lbl">Before Recovery</div>
      <div class="ver-risk-txt" style="color:${rcol(bef?.risk_level)}">${bef?.risk_level||'—'}</div>
      <div class="ver-score-txt num">Score: ${bef?.risk_score?.toFixed(4)||'—'}</div>
      <div style="margin-top:10px;"><span class="chip" style="color:${rcol(bef?.risk_level)};background:${rbg(bef?.risk_level)}">${bef?.risk_level||'—'}</span></div>
    </div>
    <div class="ver-mid">
      <div class="ver-arrow" aria-hidden="true">→</div>
      <div class="ver-status" style="color:${vs.col};background:${vs.bg}">
        <div class="ver-status-txt">${vs.lbl}</div>
      </div>
      ${delta!==null?`<div class="ver-delta" style="color:${improved?'#42D69C':'#F47B82'}">${improved?'▼':'▲'} ${(Math.abs(delta)*100).toFixed(1)}% score change</div>`:''}
      <div class="ver-note">Re-prediction on simulated telemetry</div>
    </div>
    <div class="ver-side" style="background:linear-gradient(155deg, ${rsurface(aft?.risk_level)}, var(--glass-1))">
      <div class="ver-side-lbl">After Recovery</div>
      <div class="ver-risk-txt" style="color:${rcol(aft?.risk_level)}">${aft?.risk_level||'—'}</div>
      <div class="ver-score-txt num">Score: ${aft?.risk_score?.toFixed(4)||'—'}</div>
      <div style="margin-top:10px;"><span class="chip" style="color:${rcol(aft?.risk_level)};background:${rbg(aft?.risk_level)}">${aft?.risk_level||'—'}</span></div>
    </div>
  </div>
  <div class="ver-footnote">Simulated recovery: a 10-step normal baseline telemetry sequence was generated and evaluated by the same Logistic Regression model. INCONCLUSIVE indicates risk decreased but did not reach the LOW threshold. This does not represent real cloud infrastructure recovery.</div>`;
}

// ================================================================
// PROGRESSIVE STEP APPLICATION & NON-BLOCKING POLLING
// ================================================================
function applyStepPayload(d) {
  if (!d || d.error) {
    if (d?.error) addEv('alert', 'API ERROR', d.message || d.error);
    return;
  }
  const pred = d.prediction, rl = pred.risk_level, isW = pred.status === 'WARMING_UP';
  const prevHeal = (S.latestHealing && S.latestHealing.status === 'Executed') ? S.latestHealing : null;
  const stepHeal = (d.healing && d.healing.status === 'Executed')
    ? d.healing
    : ((d.last_healing && d.last_healing.status === 'Executed') ? d.last_healing : null);
  if (stepHeal) S.latestHealing = stepHeal;

  // Preserve the incident XAI attributions and diagnosed root cause once simulated
  // recovery succeeds/stabilizes; keep live updates when unrecovered outage continues.
  const holdMitigatedIncident = !!(prevHeal && prevHeal.verification !== 'NOT_RECOVERED' && rl !== 'HIGH' && rl !== 'CRITICAL');

  if (!isW && pred) S.latestValidPrediction = pred;
  if (!holdMitigatedIncident) {
    if (d.xai && d.xai.top_features && d.xai.top_features.length > 0) S.latestXAI = d.xai;
    if (d.root_cause && d.root_cause.category && d.root_cause.category !== 'N/A') S.latestRC = d.root_cause;
    if (d.decision && d.decision.recommended_action && !d.decision.recommended_action.includes('Waiting')) S.latestDecision = d.decision;
  }

  if (isW && !S.latestHealing) setPipe(0);
  else if ((d.healing?.status === 'Executed') || (S.latestHealing?.status === 'Executed')) setPipe(7);
  else if (rl === 'HIGH' || rl === 'CRITICAL') setPipe(5);
  else setPipe(3);

  renderOverview(d, holdMitigatedIncident);
  renderMetrics(d.telemetry);
  renderTemporal();
  renderXAI(holdMitigatedIncident ? S.latestXAI : d.xai);
  renderRC(holdMitigatedIncident ? S.latestRC : d.root_cause);
  renderDecision(holdMitigatedIncident ? S.latestDecision : d.decision, d.healing);
  renderVerif(d.healing);

  const curHeal = (d.healing && d.healing.status === 'Executed') ? d.healing : null;
  if (curHeal) {
    const healTs = (d.last_healing && d.last_healing.timestep !== undefined) ? d.last_healing.timestep : 'h';
    const healId = `${S.activeRunId}_${healTs}_${curHeal.action}_${curHeal.verification}`;
    if (healId !== S.lastHealId) {
      S.lastHealId = healId;
      addEv('action', 'HEALING', `Simulated: ${curHeal.action}`);
      const verType = curHeal.verification === 'RECOVERED' ? 'success' : (curHeal.verification === 'INCONCLUSIVE' ? 'warning' : 'alert');
      addEv(verType, 'VERIFICATION',
        `Result: ${curHeal.verification} — Before: ${curHeal.evidence?.before?.risk_level} (${curHeal.evidence?.before?.risk_score?.toFixed(4)}) → After: ${curHeal.evidence?.after?.risk_level} (${curHeal.evidence?.after?.risk_score?.toFixed(4)})`);
    }
  }
}

function schedulePlayback(myToken, backendCompleted) {
  if (S.playbackTimer) return;
  const tick = () => {
    S.playbackTimer = null;
    if (myToken !== S.localToken) return;
    if (S.stepQueue.length > 0) {
      const nextStep = S.stepQueue.shift();
      applyStepPayload(nextStep);
      if (S.stepQueue.length > 0 || !S._jobCompleted) {
        S.playbackTimer = setTimeout(tick, 45);
        return;
      }
    }
    if (S._jobCompleted && S.stepQueue.length === 0) {
      S.simPlaying = false;
      setRunBtnBusy(false, 'Run Simulation');
      if (S.scenario === 'normal') {
        setTelIndicator('Streaming', 'var(--green)');
        scheduleIdleTick(myToken);
      } else {
        setTelIndicator('Complete', 'var(--green)');
      }
    }
  };
  S.playbackTimer = setTimeout(tick, 10);
}

function pollSimulationStatus(myToken, runId, sinceIdx) {
  if (myToken !== S.localToken || S.statusInFlight) return;
  S.statusInFlight = true;
  S._jobCompleted = false;

  fetch(`/api/simulate/status?sid=${encodeURIComponent(TAB_SID)}&run_id=${runId}&since=${sinceIdx}`, {
    signal: S.abortCtrl ? S.abortCtrl.signal : undefined,
  })
    .then(r => r.json())
    .then(d => {
      S.statusInFlight = false;
      if (myToken !== S.localToken) return;
      if (d.superseded) return;
      if (d.error) {
        S.simPlaying = false;
        setRunBtnBusy(false, 'Run Simulation');
        setTelIndicator('Error', 'var(--red)');
        addEv('alert', 'SIM ERROR', d.error);
        return;
      }

      if (Array.isArray(d.steps) && d.steps.length > 0) {
        for (const s of d.steps) S.stepQueue.push(s);
      }

      const nextSince = d.next_index || sinceIdx;
      if (d.status === 'completed') {
        S._jobCompleted = true;
        schedulePlayback(myToken, true);
      } else {
        schedulePlayback(myToken, false);
        S.statusTimer = setTimeout(() => pollSimulationStatus(myToken, runId, nextSince), 60);
      }
    })
    .catch(err => {
      S.statusInFlight = false;
      if (myToken !== S.localToken || err.name === 'AbortError') return;
      S.simPlaying = false;
      setRunBtnBusy(false, 'Run Simulation');
      setTelIndicator('Error', 'var(--red)');
      addEv('alert', 'FETCH ERROR', err.toString());
    });
}

function scheduleIdleTick(myToken) {
  if (S.idleTimer) clearTimeout(S.idleTimer);
  S.idleTimer = setTimeout(() => {
    if (myToken !== S.localToken || S.simPlaying || S.scenario !== 'normal') return;
    if (document.visibilityState && document.visibilityState !== 'visible') {
      scheduleIdleTick(myToken);
      return;
    }
    if (S.idleInFlight) return;
    S.idleInFlight = true;
    fetch(`/api/scan?scenario=${encodeURIComponent(S.scenario)}&sid=${encodeURIComponent(TAB_SID)}`)
      .then(r => r.json())
      .then(d => {
        S.idleInFlight = false;
        if (myToken !== S.localToken || S.simPlaying) return;
        applyStepPayload(d);
        scheduleIdleTick(myToken);
      })
      .catch(() => {
        S.idleInFlight = false;
        if (myToken === S.localToken && !S.simPlaying) scheduleIdleTick(myToken);
      });
  }, 2500);
}

// ================================================================
// BOOT
// ================================================================
(() => {
  const scroller = $('content');
  const secs = Array.from(document.querySelectorAll('#content > section[id]'));
  const links = new Map(Array.from(document.querySelectorAll('.sb-item[href^="#"]')).map(a => [a.getAttribute('href').slice(1), a]));
  let spyRaf = null;
  const syncSpy = () => {
    spyRaf = null;
    if (!scroller || !secs.length) return;
    const cutoff = scroller.scrollTop + 48;
    let activeId = secs[0].id;
    for (const s of secs) { if (s.offsetTop <= cutoff) activeId = s.id; }
    links.forEach((a, id) => a.classList.toggle('active', id === activeId));
  };
  const heroJump = document.querySelector('.hero-jump-link[href^="#"]');
  if (heroJump && scroller) {
    heroJump.addEventListener('click', e => {
      const target = document.querySelector(heroJump.getAttribute('href'));
      if (target) {
        e.preventDefault();
        scroller.scrollTo({ top: Math.max(0, target.offsetTop), behavior: 'smooth' });
      }
    });
  }
  document.querySelectorAll('.sb-item[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      e.preventDefault();
      sbClick(a);
    });
  });
  if (scroller) scroller.addEventListener('scroll', () => { if (!spyRaf) spyRaf = requestAnimationFrame(syncSpy); }, { passive: true });
})();
addEv('success','SYSTEM','Platform online — LR model loaded (Phase 3C · Seed 42 · 45 features).');
addEv('info','CONFIG','10-step temporal prediction horizon · StandardScaler · class_weight=balanced');
renderTimeline();
runSim();
</script>
</body>
</html>"""


@app.route("/healthz")
@app.route("/health")
def health_check():
    """Health check endpoint for cloud load balancers and deployment monitoring."""
    return {
        "status": "ok",
        "service": "xai-cloud-platform",
        "mode": "simulation",
        "model_ready": is_model_ready(),
        "version": "1.0.0",
    }, 200


@app.route("/")
def index():
    """Serve the XAI Cloud Operations Platform without Jinja re-parsing overhead."""
    return Response(HTML, mimetype="text/html")


# Load cached Seed-42 weights immediately (~2 ms) so workers are ready immediately
init_api_model()

if __name__ == "__main__":
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
