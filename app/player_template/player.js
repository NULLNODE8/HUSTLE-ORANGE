'use strict';

/* ==========================================================================
   1. 原始範本資料介面（與 b-gemini.html 100% 相容）
   ========================================================================== */
/* __HUSTLE_DATA__ 由產生器注入：VIDEO_ID / SEGMENTS / ARCHIVE_WORKS */
const VIDEO_ID = __VIDEO_ID_JSON__;
const SEGMENTS = __SEGMENTS_JSON__;
let ARCHIVE_WORKS = __ARCHIVE_JSON__;
let activeVideoId = VIDEO_ID;
let activeSegments = SEGMENTS.slice();
let activeWorkId = ARCHIVE_WORKS.length ? ARCHIVE_WORKS[0].id : '';

/* ==========================================================================
   2. VERI 共用骨架層（Node Standard v8 ＋ hustle-orange-nodes ＋ seam-handoffs）
   ========================================================================== */
const VERI_NODES = Object.freeze([
  {
    uid: 'node:hustle-archive-shelf',
    nodeRef: 'archiveSection',
    mother: 'list',
    variant: 'list-variant-generic',
    slots: ['list.header', 'list.group'],
    strength: 1,
    emotion: { label: 'calm', valence: 0.62, arousal: 0.25 },
    loom: 'archive-shelf',
    evidence: 'E4',
  },
  {
    uid: 'node:hustle-masthead',
    nodeRef: 'masthead',
    mother: 'nav',
    variant: 'nav-variant-topbar',
    slots: ['nav.brand', 'nav.icon', 'nav.action', 'nav.item'],
    strength: 2,
    emotion: { label: 'light', valence: 0.72, arousal: 0.42 },
    loom: 'site-header',
    evidence: 'E4',
  },
  {
    uid: 'node:hustle-editorial-player',
    nodeRef: 'playerFrame',
    mother: 'media',
    variant: 'media-variant-player',
    nebulaRef: 'fx:subtitle-editorial-player',
    slots: ['media.stage', 'media.source', 'media.caption', 'media.overlay'],
    strength: 3,
    emotion: { label: 'focus', valence: 0.80, arousal: 0.68 },
    loom: 'video-embed',
    evidence: 'E3',
  },
  {
    uid: 'node:hustle-player-toolbar',
    nodeRef: 'controlBar',
    mother: 'button',
    variant: 'button-variant-secondary',
    slots: ['button.leading', 'button.trailing'],
    strength: 1,
    emotion: { label: 'calm', valence: 0.55, arousal: 0.25 },
    loom: 'icon-row',
    evidence: 'E4',
  },
  {
    uid: 'node:hustle-transcript-list',
    nodeRef: 'transcriptSection',
    mother: 'list',
    variant: 'list-variant-generic',
    slots: ['list.header', 'list.group'],
    strength: 2,
    emotion: { label: 'editorial', valence: 0.65, arousal: 0.35 },
    loom: 'course-playlist',
    evidence: 'E4',
  },
  {
    uid: 'node:hustle-meta-accordion',
    nodeRef: 'accSection',
    mother: 'accordion',
    variant: 'accordion-variant-single',
    slots: ['accordion.trigger', 'accordion.panel'],
    strength: 1,
    emotion: { label: 'quiet', valence: 0.50, arousal: 0.15 },
    loom: 'faq-accordion',
    evidence: 'E4',
  },
]);

const VERI_SEAMS = Object.freeze([
  {
    from: 'node:hustle-archive-shelf',
    to: 'node:hustle-masthead',
    cause: '上窄下寬歷史作品列收束視線，自然帶入趕橘主識別列',
    carrier: 'list.group → nav.brand',
    velocity: { inherit: 0.72, direction: 'down' },
    peak: { from: 1, to: 2, handoff: 'rise' },
  },
  {
    from: 'node:hustle-masthead',
    to: 'node:hustle-editorial-player',
    cause: 'RISO 橘品牌識別與標題向下引導至唯一峰值 HLE 舞台',
    carrier: 'nav.brand → media.stage',
    velocity: { inherit: 0.78, direction: 'down' },
    peak: { from: 2, to: 3, handoff: 'transfer' },
  },
  {
    from: 'node:hustle-editorial-player',
    to: 'node:hustle-player-toolbar',
    cause: '字幕帶緊貼單行控制列，峰值退後為快速 UI 操作',
    carrier: 'media.caption → button.leading',
    velocity: { inherit: 0.65, direction: 'down' },
    peak: { from: 3, to: 1, handoff: 'decay' },
  },
  {
    from: 'node:hustle-player-toolbar',
    to: 'node:hustle-transcript-list',
    cause: '控制列下方銜接玻璃霧化字幕總覽，點擊任一句可回吸舞台',
    carrier: 'button.trailing → list.header',
    velocity: { inherit: 0.70, direction: 'down' },
    peak: { from: 1, to: 2, handoff: 'transfer' },
  },
  {
    from: 'node:hustle-transcript-list',
    to: 'node:hustle-meta-accordion',
    cause: '字幕清單底部自然收尾至折疊說明與 DB 狀態',
    carrier: 'list.group → accordion.trigger',
    velocity: { inherit: 0.55, direction: 'down' },
    peak: { from: 2, to: 1, handoff: 'decay' },
  },
]);

/* ==========================================================================
   3. THETA 動效決策表 ＋ M31 單一真值專案模型（project.json v2 合約）
   ========================================================================== */
const THETA_DECISIONS = Object.freeze([
  { role: 'playerFrame',       strength: 3, strengthLabel: '峰值', fx: 'fx:clip-reveal',      durationMs: 540, delayMs: 50,  kind: 'narrative', reason: 'HLE 影片舞台為整頁唯一視覺峰值', basis: 'E4' },
  { role: 'masthead',          strength: 2, strengthLabel: '強',   fx: 'fx:hustle-dash-left', durationMs: 440, delayMs: 0,   kind: 'narrative', reason: '趕橘聯集懸停時 icon 由右至左急促衝刺放大', basis: 'E4' },
  { role: 'transcriptSection', strength: 2, strengthLabel: '強',   fx: 'fx:glass-edge-light', durationMs: 460, delayMs: 120, kind: 'narrative', reason: '玻璃霧化字幕總覽柔和浮現', basis: 'E4' },
  { role: 'controlBar',        strength: 1, strengthLabel: '適中', fx: 'fx:press-feedback',   durationMs: 180, delayMs: 0,   kind: 'ui',        reason: '工具列快速就位不擋操作', basis: 'E4' },
  { role: 'accSection',        strength: 1, strengthLabel: '適中', fx: 'fx:cinema-crossfade', durationMs: 200, delayMs: 0,   kind: 'ui',        reason: '頁尾說明保持安靜退後', basis: 'E4' },
]);

const M31_PROJECT = Object.freeze({
  schema: 'm31-project/v2',
  brief: {
    name: '趕橘 Hustle Orange｜範例播放頁',
    team: 'HLE (Hanwha Life Esports)',
    architecture: ['VERI v8', 'M31 Runtime', 'THETA', 'NEBULA', 'NodeRef'],
  },
  direction: {
    palette: 'riso-orange',
    tokens: { paper: '#FCF8F2', accent: '#FF6C2F', signal: '#E89341', ink: '#1F1916' },
    dark: { enabled: true },
  },
  pages: [{
    id: 'watch',
    slug: 'index',
    sections: VERI_NODES,
    seams: VERI_SEAMS,
    effects: [
      { id: 'ef-1', trigger: 'load',        effect: 'clip-reveal',      target: 'node:hustle-editorial-player', strength: 3, durationMs: 540, kind: 'narrative' },
      { id: 'ef-2', trigger: 'scroll-stop', effect: 'magnetic-snap',    target: 'node:hustle-editorial-player', strength: 2, durationMs: 480, kind: 'narrative' },
      { id: 'ef-3', trigger: 'play-idle',   effect: 'cinema-crossfade', target: 'node:hustle-masthead',         strength: 1, durationMs: 600, kind: 'narrative' },
      { id: 'ef-4', trigger: 'hover',       effect: 'hustle-dash-left', target: 'node:hustle-masthead',         strength: 2, durationMs: 440, kind: 'narrative' },
      { id: 'ef-5', trigger: 'click',       effect: 'liquid-glider',    target: 'node:hustle-masthead',         strength: 1, durationMs: 220, kind: 'ui' },
      { id: 'ef-6', trigger: 'change',      effect: 'enter-caption-bar',target: 'node:hustle-editorial-player', strength: 1, durationMs: 200, kind: 'ui' },
      { id: 'ef-7', trigger: 'click',       effect: 'press-feedback',   target: 'node:hustle-player-toolbar',   strength: 1, durationMs: 140, kind: 'ui' },
      { id: 'ef-8', trigger: 'mount',       effect: 'glass-edge-light', target: 'node:hustle-transcript-list',  strength: 2, durationMs: 460, kind: 'narrative' },
    ],
  }],
  gates: {
    maxStrongPerSection: 1,
    maxWeakPerSection: 4,
    maxEffectsPerPage: 24,
    uiMs: [140, 240],
    narrativeMs: [400, 800],
    seamThresholds: { emotionJumpValence: 0.6, emotionJumpArousal: 0.5, velocityInheritMin: 0.3, cutBudgetPerPage: 1, screenBudget: 12 },
  },
});

/* ==========================================================================
   4. NodeRef 集中式綁定（完全依照 nodref 模式）
   ========================================================================== */
function bindNodeRefs(root) {
  const map = Object.create(null);
  const nodes = root.querySelectorAll('[data-nodref]');
  for (let i = 0; i < nodes.length; i++) {
    const el = nodes[i];
    const key = el.getAttribute('data-nodref');
    if (key) map[key] = el;
  }
  return Object.freeze(map);
}

const nodeRef = bindNodeRefs(document);
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
/* 平台判定（boot.js 已同步寫入 data-platform/data-motion 防閃爍）：
   Windows 首次預設動效關，使用者手動切換後照偏好。 */
const isWindows = document.documentElement.dataset.platform === 'windows' ||
  /win/i.test((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '') ||
  /Windows/i.test(navigator.userAgent || '');
const canHover = window.matchMedia('(hover: hover)').matches;
const darkQuery = window.matchMedia('(prefers-color-scheme: dark)');

/* ==========================================================================
   5. VERI × M31 執行期門禁引擎（validateSeams ＋ 動效預算 ＋ DOM 接線）
   ========================================================================== */
const M31Runtime = (() => {
  function validateSeams(sections, seams, th) {
    const errors = [];
    let cuts = 0;
    for (let i = 0; i < sections.length - 1; i++) {
      const a = sections[i];
      const b = sections[i + 1];
      const seam = seams.find((s) => s.from === a.uid && s.to === b.uid);
      if (!seam) { errors.push('缺縫登記：' + a.uid + ' → ' + b.uid); continue; }
      if (!seam.cause) errors.push(a.uid + '→' + b.uid + ' 缺 cause');
      const [src, dst] = String(seam.carrier || '').split('→').map((x) => x.trim());
      if (!src || !dst) errors.push(a.uid + '→' + b.uid + ' carrier 格式不符');
      else {
        if (!a.slots.includes(src)) errors.push('源槽位不存在：' + src);
        if (!b.slots.includes(dst)) errors.push('目標槽位不存在：' + dst);
      }
      if (!seam.velocity || seam.velocity.inherit < th.velocityInheritMin) cuts++;
      if (a.strength >= 3 && b.strength >= 3) errors.push('相鄰雙峰值 3+3：' + a.uid + '→' + b.uid);
      if ((a.strength + b.strength) > th.screenBudget) errors.push('跨縫強度超預算');
      const dV = Math.abs((b.emotion.valence || 0) - (a.emotion.valence || 0));
      const dA = Math.abs((b.emotion.arousal || 0) - (a.emotion.arousal || 0));
      if ((dV > th.emotionJumpValence || dA > th.emotionJumpArousal) && !seam.emotionOverrideReason) {
        errors.push('情緒跳變超門檻：' + a.uid + '→' + b.uid);
      }
    }
    if (cuts > th.cutBudgetPerPage) errors.push('硬切超全頁預算');
    return { ok: errors.length === 0, errors, seamCount: seams.length };
  }

  function validateProject(project, refs) {
    const page = project.pages[0];
    const errors = [];
    const gates = project.gates;

    // 1. VERI NodeRef & Slot 實綁驗證
    page.sections.forEach((sec) => {
      const el = refs[sec.nodeRef];
      if (!el) errors.push('缺少 NodeRef：' + sec.nodeRef);
      else if (el.dataset.veriNode !== sec.uid) errors.push('VERI uid 不一致：' + sec.uid);
    });

    // 2. THETA 唯一峰值與 M31 動效預算驗證
    const peaks = page.sections.filter((s) => s.strength === 3);
    if (peaks.length !== 1) errors.push('全頁峰值應唯一，目前 ' + peaks.length);
    if (page.effects.length > gates.maxEffectsPerPage) errors.push('動效總數超預算');
    page.effects.forEach((ef) => {
      const [lo, hi] = ef.kind === 'ui' ? gates.uiMs : gates.narrativeMs;
      if (ef.durationMs < lo || ef.durationMs > hi) {
        errors.push('時長超出門禁：' + ef.effect + ' (' + ef.durationMs + 'ms)');
      }
    });

    // 3. VERI 縫門禁驗證
    const seamResult = validateSeams(page.sections, page.seams, gates.seamThresholds);
    errors.push(...seamResult.errors);

    return Object.freeze({
      ok: errors.length === 0,
      errors,
      nodes: page.sections.length,
      seams: seamResult.seamCount,
      effects: page.effects.length,
      peak: peaks[0] ? peaks[0].uid : null,
    });
  }

  function hydrate() {
    // M31 page-runtime 標準：掛載 [data-fx] class 並綁定列印終態
    document.querySelectorAll('[data-fx]').forEach((el) => {
      el.dataset.fx.split(/\s+/).filter(Boolean).forEach((cls) => el.classList.add(cls));
    });
    window.addEventListener('beforeprint', () => document.documentElement.classList.add('wfs-print-final'));
    window.addEventListener('afterprint', () => document.documentElement.classList.remove('wfs-print-final'));
  }

  return Object.freeze({ validateProject, hydrate });
})();

/* ==========================================================================
   6. HustleOrangeDB（IndexedDB + localStorage 備援）
   ========================================================================== */
const DEFAULT_PREFS = Object.freeze({
  theme: 'auto',
  palette: 'riso-orange',
  bgtheme: 'ambient',
  subfont: 'round',
  subtheme: 'auto',
  scale: 1,
  accOpen: false,
  manualFocus: false,
  lastTime: 0,
  motion: 'auto', /* auto = Windows 關、其他開；on/off = 使用者手動 */
});

const HustleOrangeDB = (() => {
  const DB_NAME = 'hustle-orange-hle-db';
  const DB_VERSION = 2;
  const STORE = 'prefs';
  const WORKS_STORE = 'works';
  const LS_PREFIX = 'hustle-orange-';
  let dbPromise = null;

  function openDB() {
    if (dbPromise) return dbPromise;
    dbPromise = new Promise((resolve) => {
      if (typeof indexedDB === 'undefined') { resolve(null); return; }
      try {
        const req = indexedDB.open(DB_NAME, DB_VERSION);
        req.onupgradeneeded = () => {
          const db = req.result;
          if (!db.objectStoreNames.contains(STORE)) {
            db.createObjectStore(STORE, { keyPath: 'key' });
          }
          /* v2：匯入歷史作品（字幕段一起存，重整/重開還在） */
          if (!db.objectStoreNames.contains(WORKS_STORE)) {
            db.createObjectStore(WORKS_STORE, { keyPath: 'id' });
          }
        };
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => resolve(null);
      } catch (e) { resolve(null); }
    });
    return dbPromise;
  }

  function mirrorToLocalStorage(key, value) {
    try {
      localStorage.setItem(LS_PREFIX + key, typeof value === 'string' ? value : JSON.stringify(value));
    } catch (e) {}
  }

  function readFromLocalStorage() {
    const out = {};
    try {
      Object.keys(DEFAULT_PREFS).forEach((k) => {
        const raw = localStorage.getItem(LS_PREFIX + k);
        if (raw === null) return;
        if (typeof DEFAULT_PREFS[k] === 'boolean') out[k] = raw === 'true';
        else if (typeof DEFAULT_PREFS[k] === 'number') {
          const n = parseFloat(raw);
          if (!Number.isNaN(n)) out[k] = n;
        } else out[k] = raw;
      });
    } catch (e) {}
    return out;
  }

  async function loadAll() {
    const fallback = Object.assign({}, DEFAULT_PREFS, readFromLocalStorage());
    const db = await openDB();
    if (!db) return { prefs: fallback, backend: 'localStorage' };
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(STORE, 'readonly');
        const req = tx.objectStore(STORE).getAll();
        req.onsuccess = () => {
          const merged = Object.assign({}, fallback);
          (req.result || []).forEach((row) => {
            if (row && Object.prototype.hasOwnProperty.call(DEFAULT_PREFS, row.key)) {
              merged[row.key] = row.value;
            }
          });
          resolve({ prefs: merged, backend: 'IndexedDB' });
        };
        req.onerror = () => resolve({ prefs: fallback, backend: 'localStorage' });
      } catch (e) { resolve({ prefs: fallback, backend: 'localStorage' }); }
    });
  }

  async function set(key, value) {
    mirrorToLocalStorage(key, value);
    const db = await openDB();
    if (!db) return 'localStorage';
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(STORE, 'readwrite');
        tx.objectStore(STORE).put({ key, value, updatedAt: Date.now() });
        tx.oncomplete = () => resolve('IndexedDB');
        tx.onerror = () => resolve('localStorage');
      } catch (e) { resolve('localStorage'); }
    });
  }

  async function clearAll() {
    try {
      Object.keys(DEFAULT_PREFS).forEach((k) => localStorage.removeItem(LS_PREFIX + k));
    } catch (e) {}
    const db = await openDB();
    if (!db) return;
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(STORE, 'readwrite');
        tx.objectStore(STORE).clear();
        tx.oncomplete = () => resolve();
        tx.onerror = () => resolve();
      } catch (e) { resolve(); }
    });
  }

  async function loadWorks() {
    const db = await openDB();
    if (!db || !db.objectStoreNames.contains(WORKS_STORE)) return [];
    return new Promise((resolve) => {
      try {
        const req = db.transaction(WORKS_STORE, 'readonly').objectStore(WORKS_STORE).getAll();
        req.onsuccess = () => resolve((req.result || [])
          .filter((w) => w && w.id && Array.isArray(w.segments))
          .sort((a, b) => (b.savedAt || 0) - (a.savedAt || 0)));
        req.onerror = () => resolve([]);
      } catch (e) { resolve([]); }
    });
  }

  async function saveWork(work) {
    const db = await openDB();
    if (!db || !db.objectStoreNames.contains(WORKS_STORE)) return false;
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(WORKS_STORE, 'readwrite');
        tx.objectStore(WORKS_STORE).put(Object.assign({}, work, { savedAt: Date.now() }));
        tx.oncomplete = () => resolve(true);
        tx.onerror = () => resolve(false);
      } catch (e) { resolve(false); }
    });
  }

  async function deleteWork(id) {
    const db = await openDB();
    if (!db || !db.objectStoreNames.contains(WORKS_STORE)) return false;
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(WORKS_STORE, 'readwrite');
        tx.objectStore(WORKS_STORE).delete(id);
        tx.oncomplete = () => resolve(true);
        tx.onerror = () => resolve(false);
      } catch (e) { resolve(false); }
    });
  }

  return Object.freeze({ loadAll, set, clearAll, loadWorks, saveWork, deleteWork });
})();

/* ==========================================================================
   7. 狀態與常數
   ========================================================================== */
const BG_THEMES = Object.freeze([
  { id: 'ambient',     label: '柔霧光暈' },
  { id: 'riso-dots',   label: 'RISO 網點' },
  { id: 'paper-grid',  label: '方格手稿' },
  { id: 'studio-warm', label: '純淨暖紙' },
]);

const PALETTES = Object.freeze([
  { id: 'riso-orange', label: 'RISO 橘' },
  { id: 'hle-amber',   label: 'HLE 金橘' },
  { id: 'riso-coral',  label: 'RISO 珊瑚' },
  { id: 'riso-mint',   label: 'RISO 薄荷' },
]);

const SUBFONTS = Object.freeze([
  { id: 'movie', label: '電影字幕' },
  { id: 'mono',  label: 'Mono' },
  { id: 'sans',  label: 'Sans' },
  { id: 'round', label: 'open粉圓' },
  { id: 'serif', label: '宋體' },
]);

const MODE_ORDER = Object.freeze(['light', 'auto', 'dark']);
const SCALE_MIN = 0.6;
const SCALE_MAX = 1.9;
const SCALE_STEP = 0.15;
const IDLE_FADE_MS = 3500;

const state = {
  theme: 'auto',
  palette: 'riso-orange',
  subfont: 'round',
  subtheme: 'dark',
  scale: 1,
  magneticSnap: false, /* 2026-12-26 使用者定：垂直置中停掉，固定位置（磁吸捲動是抖動來源） */
  autoFade: true,
  accOpen: false,
  lastTime: 0,
  fakeTime: null,
  player: null,
  isPlaying: false,
  isDemoPlaying: false,
  demoStartPerf: 0,
  demoBaseTime: 0,
  rafId: null,
  lastText: '',
  nowIdx: -1,
  idleTimer: null,
  isCinemaIdle: false,
  manualFocus: false,
  bgtheme: 'ambient',
  scrollSnapTimer: null,
  isAutoScrolling: false,
  toastTimer: null,
  motion: 'auto',
  motionOn: document.documentElement.dataset.motion !== 'off',
  lastCaptionKey: '',
  lastCaptionAnimAt: 0,
  shelfEntered: false,
  lastCenterAt: 0,
};

function showSwitchToast(msg) {
  if (!nodeRef.switchToast) return;
  nodeRef.switchToast.textContent = msg;
  nodeRef.switchToast.classList.add('is-visible');
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => {
    nodeRef.switchToast.classList.remove('is-visible');
  }, 1500);
}

function formatClock(sec) {
  const safe = Math.max(0, Number.isFinite(sec) ? sec : 0);
  return Math.floor(safe / 60) + ':' + String(Math.floor(safe % 60)).padStart(2, '0');
}

function triggerEcho(el) {
  if (!el || reducedMotion || !state.motionOn) return;
  el.classList.remove('echo-confirm');
  void el.offsetWidth;
  el.classList.add('echo-confirm');
}

function savePref(key, value) {
  state[key] = value;
  HustleOrangeDB.set(key, value);
}

/* ==========================================================================
   8. 視覺套用器（100% 經由 nodeRef）
   ========================================================================== */
function applyMode(modeVal, syncSub = false) {
  const valid = MODE_ORDER.includes(modeVal) ? modeVal : 'auto';
  state.theme = valid;
  const isDark = valid === 'dark' || (valid === 'auto' && darkQuery.matches);
  document.documentElement.dataset.theme = valid;
  document.documentElement.dataset.mode = isDark ? 'dark' : 'light';
  document.documentElement.style.colorScheme = isDark ? 'dark' : 'light';

  const idx = MODE_ORDER.indexOf(valid);
  nodeRef.modeSwitch.dataset.activeIndex = String(idx);
  [nodeRef.modeLightBtn, nodeRef.modeAutoBtn, nodeRef.modeDarkBtn].forEach((btn, i) => {
    btn.setAttribute('aria-checked', String(i === idx));
  });

  if (syncSub || state.subtheme === 'auto') {
    applySubTheme(isDark ? 'dark' : 'light', !syncSub);
  }
}

function applyBgTheme(bgId) {
  const found = BG_THEMES.find((b) => b.id === bgId) || BG_THEMES[0];
  state.bgtheme = found.id;
  document.documentElement.dataset.bgtheme = found.id;
  nodeRef.bgThemeToggle.setAttribute('aria-label', '切換背景主題，目前 ' + found.label);
  nodeRef.bgThemeToggle.title = '切換背景主題（目前：' + found.label + '）';
}

function applyPalette(paletteId) {
  const found = PALETTES.find((p) => p.id === paletteId) || PALETTES[0];
  state.palette = found.id;
  document.documentElement.dataset.palette = found.id;
  nodeRef.paletteToggle.setAttribute('aria-label', '更換主題色，目前 ' + found.label);
  nodeRef.paletteToggle.title = '更換主題色（目前：' + found.label + '）';
}

function applySubfont(fontId) {
  const found = SUBFONTS.find((f) => f.id === fontId) || SUBFONTS[0];
  state.subfont = found.id;
  nodeRef.subtitleBar.dataset.subfont = found.id;
  nodeRef.fontToggle.textContent = found.label;
  nodeRef.fontToggle.setAttribute('aria-label', '切換字幕字體，目前' + found.label);
}

function applySubTheme(subthemeVal, keepAuto = false) {
  const modeIsDark = document.documentElement.dataset.mode === 'dark';
  const resolved = (subthemeVal === 'light' || subthemeVal === 'dark')
    ? subthemeVal
    : (modeIsDark ? 'dark' : 'light');
  state.subtheme = keepAuto ? 'auto' : resolved;
  document.documentElement.dataset.subtheme = resolved;
  const isDark = resolved === 'dark';
  nodeRef.subThemeLabel.textContent = isDark ? '深底' : '淺底';
  nodeRef.subThemeToggle.setAttribute('aria-pressed', String(isDark));
}

function applyMotion(pref) {
  const valid = (pref === 'on' || pref === 'off' || pref === 'auto') ? pref : 'auto';
  state.motion = valid;
  state.motionOn = valid === 'on' || (valid === 'auto' && !isWindows);
  document.documentElement.dataset.motion = state.motionOn ? 'on' : 'off';
  if (nodeRef.motionLabel) nodeRef.motionLabel.textContent = state.motionOn ? '動效開' : '動效關';
  if (nodeRef.motionToggle) nodeRef.motionToggle.setAttribute('aria-pressed', String(state.motionOn));
  if (!state.motionOn) {
    nodeRef.playerFrame.style.transform = '';
    nodeRef.subtitleText.classList.remove('sub-enter');
  }
}

function fitSubtitleSize() {
  const stageW = nodeRef.stage.clientWidth || 720;
  const maxBase = state.manualFocus ? 42 : 30;
  const base = Math.min(maxBase, Math.max(16, stageW * 0.026));
  const clampedScale = Math.min(SCALE_MAX, Math.max(SCALE_MIN, state.scale));
  state.scale = +clampedScale.toFixed(2);
  nodeRef.subtitleBar.style.fontSize = (base * state.scale).toFixed(1) + 'px';

  const pct = Math.round(state.scale * 100);
  nodeRef.scaleReadout.textContent = pct + '%';
  nodeRef.smallerBtn.disabled = state.scale <= SCALE_MIN + 0.001;
  nodeRef.biggerBtn.disabled = state.scale >= SCALE_MAX - 0.001;
}

function applyAccordionState(open) {
  state.accOpen = Boolean(open);
  nodeRef.accTrigger.setAttribute('aria-expanded', String(state.accOpen));
  nodeRef.accPanel.classList.toggle('is-open', state.accOpen);
}

/* ==========================================================================
   9. 垂直置中已停用（2026-12-26 使用者定）
   磁吸置中（syncVerticalCenterPadding 改 --stage-top-pad＋centerPlayerSmoothly
   自動捲動）是播放頁抖動來源：ResizeObserver／捲動／cinema idle 多處觸發，
   padding 變→版面移→再觸發，形成迴圈。改固定位置：上距由 CSS 固定值決定，
   以下函數保留簽名但不做事，靜止完全靜止。
   ========================================================================== */
function syncVerticalCenterPadding() { /* 固定位置：不改 padding */ }
function centerPlayerSmoothly(instant = false) { /* 固定位置：不自動捲動 */ }
function checkMagneticSnapOnScrollStop() { /* 磁吸已停用 */ }

/* ==========================================================================
   10. NEBULA fx-cinema-crossfade（播放後自動淡出）
   ========================================================================== */
function syncCinemaPillUI() {
  const active = state.isCinemaIdle || state.manualFocus;
  nodeRef.cinemaPill.setAttribute('aria-pressed', String(active));
  nodeRef.cinemaPillLabel.textContent = state.manualFocus ? '退出專注' : (state.isCinemaIdle ? '專注觀看中' : '專注觀看');
}

function enterCinemaIdle(manual = false) {
  if (!manual && (!state.motionOn || !state.autoFade || (!state.isPlaying && !state.isDemoPlaying))) return;
  if (manual) {
    state.manualFocus = true;
    savePref('manualFocus', true);
    document.body.classList.add('is-cinema-expanded');
    nodeRef.playerFrame.style.transform = '';
    nodeRef.playerFrame.classList.remove('is-hovered');
  }
  state.isCinemaIdle = true;
  document.body.classList.add('is-cinema-idle');
  syncCinemaPillUI();
  if (manual) {
    requestAnimationFrame(fitSubtitleSize);
    return;
  }
  centerPlayerSmoothly();
  clearTimeout(state.cinemaCenterTimer);
  state.cinemaCenterTimer = setTimeout(() => {
    if (state.isCinemaIdle && !state.manualFocus) centerPlayerSmoothly();
  }, 540);
}

function exitCinemaIdle(force = false) {
  clearTimeout(state.idleTimer);
  state.idleTimer = null;
  if (force) {
    state.manualFocus = false;
    savePref('manualFocus', false);
    document.body.classList.remove('is-cinema-expanded');
  }
  if (state.manualFocus && !force) return;
  if (!state.isCinemaIdle) { syncCinemaPillUI(); return; }
  state.isCinemaIdle = false;
  document.body.classList.remove('is-cinema-idle');
  syncCinemaPillUI();
  requestAnimationFrame(() => {
    fitSubtitleSize();
    syncVerticalCenterPadding();
  });
}

function scheduleCinemaIdle() {
  clearTimeout(state.idleTimer);
  if (!state.autoFade || state.manualFocus || (!state.isPlaying && !state.isDemoPlaying)) return;
  state.idleTimer = setTimeout(() => enterCinemaIdle(false), IDLE_FADE_MS);
}

function onUserActivity() {
  if (state.manualFocus) return;
  if (state.isCinemaIdle) exitCinemaIdle(false);
  if (state.isPlaying || state.isDemoPlaying) scheduleCinemaIdle();
}

/* ==========================================================================
   11. 字幕引擎與歷史作品對接（閒置零 rAF，支援 SRT / VTT / JSON）
   ========================================================================== */
function parseTimecode(tc) {
  const parts = String(tc).trim().replace(',', '.').split(':').map(Number);
  if (parts.some(Number.isNaN)) return 0;
  if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];
  if (parts.length === 2) return parts[0] * 60 + parts[1];
  return parts[0] || 0;
}

function parseSubtitleText(raw) {
  const trimmed = String(raw || '').trim();
  if (!trimmed) return [];
  if (trimmed.startsWith('[') || trimmed.startsWith('{')) {
    try {
      const parsed = JSON.parse(trimmed);
      const arr = Array.isArray(parsed) ? parsed : (parsed.segments || parsed.subs || []);
      return arr
        .map((item) => ({
          start: Number(item.start ?? item.t ?? 0),
          end: Number(item.end ?? item.e ?? (Number(item.start ?? item.t ?? 0) + 3)),
          kind: item.kind || 'dialog',
          text: String(item.text || '').trim(),
        }))
        .filter((s) => s.text);
    } catch (e) {}
  }
  const blocks = trimmed.replace(/^WEBVTT[^\n]*\n*/i, '').replace(/\r\n/g, '\n').split(/\n\n+/);
  const out = [];
  blocks.forEach((blk) => {
    const lines = blk.split('\n').map((l) => l.trim()).filter(Boolean);
    const tcIdx = lines.findIndex((l) => l.includes('-->'));
    if (tcIdx < 0) return;
    const [a, b] = lines[tcIdx].split('-->').map((s) => s.trim().split(/\s+/)[0]);
    const text = lines.slice(tcIdx + 1).join('\n').replace(/<[^>]+>/g, '').trim();
    if (!text) return;
    out.push({ start: parseTimecode(a), end: parseTimecode(b), kind: 'dialog', text });
  });
  return out;
}

function extractYouTubeId(url) {
  const m = String(url || '').match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/|shorts\/))([A-Za-z0-9_-]{6,})/);
  return m ? m[1] : 'VIDEO_ID';
}

function activeSegmentsAt(t) {
  return activeSegments.filter((s) => t >= s.start && t < s.end)
    .sort((a, b) => (a.kind === 'caption' ? 0 : 1) - (b.kind === 'caption' ? 0 : 1));
}
function subtitleAt(t) {
  return activeSegmentsAt(t).map((s) => s.text).join('\n');
}
window.__subtitleAt = subtitleAt;

let transcriptItems = [];
function rebuildTranscript() {
  nodeRef.segCount.textContent = activeSegments.length + ' 段';
  nodeRef.transcriptList.innerHTML = '';
  state.nowIdx = -1;
  state.lastText = '';

  transcriptItems = activeSegments.map((seg) => {
    const li = document.createElement('li');
    li.tabIndex = 0;
    li.setAttribute('role', 'button');

    const timeEl = document.createElement('time');
    timeEl.textContent = formatClock(seg.start);

    const bodyEl = document.createElement('div');
    bodyEl.className = 'line-body';
    bodyEl.textContent = seg.text;

    const dotEl = document.createElement('span');
    dotEl.className = 'now-dot';
    dotEl.setAttribute('aria-hidden', 'true');

    li.append(timeEl, bodyEl, dotEl);

    const jump = () => {
      if (state.player && state.player.seekTo && activeVideoId !== 'VIDEO_ID') {
        state.player.seekTo(seg.start, true);
        state.player.playVideo();
      } else {
        state.demoBaseTime = seg.start;
        state.demoStartPerf = performance.now();
        state.fakeTime = seg.start;
        nodeRef.demoClock.textContent = formatClock(seg.start);
      }
      renderAt(seg.start);
      savePref('lastTime', seg.start);
      triggerEcho(timeEl);
      if (state.magneticSnap) centerPlayerSmoothly();
    };

    li.addEventListener('click', jump);
    li.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); jump(); }
    });
    nodeRef.transcriptList.appendChild(li);
    return li;
  });
}

function renderArchiveShelf() {
  if (!nodeRef.archiveList) return;
  /* 進場動畫只播首次渲染，之後重渲染不重播（防抖） */
  if (!state.shelfEntered) {
    state.shelfEntered = true;
    if (state.motionOn) {
      nodeRef.archiveList.classList.add('shelf-enter');
      setTimeout(() => nodeRef.archiveList.classList.remove('shelf-enter'), 700);
    }
  }
  nodeRef.archiveCount.textContent = ARCHIVE_WORKS.length + ' 部';
  nodeRef.archiveList.innerHTML = '';
  ARCHIVE_WORKS.forEach((work) => {
    const li = document.createElement('li');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'archive-card' + (work.id === activeWorkId ? ' is-active' : '');
    btn.setAttribute('aria-pressed', String(work.id === activeWorkId));
    btn.title = work.title + ' → ' + work.url;

    const titleRow = document.createElement('span');
    titleRow.className = 'archive-card-title';
    const dot = document.createElement('span');
    dot.className = 'archive-active-dot';
    dot.setAttribute('aria-hidden', 'true');
    const label = document.createElement('span');
    label.textContent = work.title;
    label.style.overflow = 'hidden';
    label.style.textOverflow = 'ellipsis';
    titleRow.append(dot, label);

    const metaRow = document.createElement('span');
    metaRow.className = 'archive-card-meta';
    const leftMeta = document.createElement('span');
    leftMeta.textContent = (((work.segments && work.segments.length) ? work.segments.length : work.segCount) != null ? ((work.segments && work.segments.length) ? work.segments.length : work.segCount) + ' 段' : '外部字幕') + (work.date ? ' · ' + work.date : '');
    const urlMeta = document.createElement('span');
    urlMeta.className = 'archive-card-url';
    urlMeta.textContent = String(work.url || '').replace(/^https?:\/\//, '') + ' ↗';
    metaRow.append(leftMeta, urlMeta);

    btn.append(titleRow, metaRow);
    btn.addEventListener('click', async (e) => {
      if (e.altKey && work.imported) {
        if (!window.confirm('刪除歷史作品「' + work.title + '」？')) return;
        await HustleOrangeDB.deleteWork(work.id);
        ARCHIVE_WORKS = ARCHIVE_WORKS.filter((w) => w.id !== work.id);
        if (activeWorkId === work.id && ARCHIVE_WORKS[0]) await loadArchiveWork(ARCHIVE_WORKS[0].id, false);
        renderArchiveShelf();
        showSwitchToast('已刪除：' + work.title);
        return;
      }
      loadArchiveWork(work.id, true);
      triggerEcho(btn);
    });
    if (work.imported) btn.title += '（Alt+點按刪除）';
    li.appendChild(btn);
    nodeRef.archiveList.appendChild(li);
  });
}

async function loadArchiveWork(workId, userTriggered = false) {
  const work = ARCHIVE_WORKS.find((w) => w.id === workId) || ARCHIVE_WORKS[0];
  if (!work) return;
  /* 歷史庫對接：library.json 的作品點卡切換到對應播放頁（目前這支不跳） */
  if (userTriggered && work.path) {
    const here = decodeURIComponent(location.pathname.split('/').pop() || '');
    if (work.path !== here) { location.href = work.path; return; }
  }
  activeWorkId = work.id;
  activeVideoId = work.videoId || extractYouTubeId(work.url) || 'VIDEO_ID';

  let loadedSegs = Array.isArray(work.segments) ? work.segments : [];
  if (work.subUrl) {
    try {
      const resp = await fetch(work.subUrl);
      if (resp.ok) {
        const parsed = parseSubtitleText(await resp.text());
        if (parsed.length) {
          loadedSegs = parsed;
          work.segments = parsed;
        }
      }
    } catch (e) {}
  }
  activeSegments = loadedSegs.slice();
  nodeRef.pageTitle.textContent = work.title;
  nodeRef.origLink.href = work.url || ('https://youtu.be/' + activeVideoId);

  if (state.isDemoPlaying) toggleDemoPlay();
  state.fakeTime = 0;
  state.demoBaseTime = 0;
  rebuildTranscript();
  renderAt(0);
  renderArchiveShelf();

  if (state.player && state.player.loadVideoById && activeVideoId !== 'VIDEO_ID') {
    try { state.player.loadVideoById(activeVideoId); } catch (e) {}
  }
  try {
    const nextUrl = new URL(location.href);
    nextUrl.searchParams.set('work', work.id);
    history.replaceState(null, '', nextUrl.toString());
  } catch (e) {}
  if (userTriggered) {
    showSwitchToast('已切換作品：' + work.title);
  }
}

rebuildTranscript();
renderArchiveShelf();

/* 歷史庫對接 library.json（播放頁同目錄，cli player 自動登記）：
   讀到就以真歷史取代範例列；不存在/壞掉保留範例不崩；
   file:// 讀不到顯示引導卡（YouTube 錯誤 153 防護）。 */
(async function loadLibraryHistory() {
  const guide = document.getElementById('localGuide');
  if (location.protocol === 'file:' && guide) guide.hidden = false;
  /* 真值分工：library.json = CLI 產出作品（檔案庫）；IndexedDB works =
     瀏覽器匯入作品。顯示合併、匯入在前；同 id 去重，不打架。 */
  const imported = (await HustleOrangeDB.loadWorks())
    .map((w) => Object.assign({}, w, { imported: true }));
  let fileWorks = ARCHIVE_WORKS;
  if (location.protocol !== 'file:') {
    try {
      const r = await fetch('library.json', { cache: 'no-store' });
      if (r.ok) {
        const data = await r.json();
        const items = (Array.isArray(data) ? data : data.items || [])
          .filter((it) => it && it.video_id && it.path);
        if (items.length) {
          const here = decodeURIComponent(location.pathname.split('/').pop() || '');
          fileWorks = items.map((it) => ({
            id: it.path, title: it.title || it.video_id, date: it.date || '',
            videoId: it.video_id, url: 'https://youtu.be/' + it.video_id,
            subUrl: '', path: it.path, segCount: it.segments,
            segments: (it.path === here || it.video_id === VIDEO_ID) ? SEGMENTS : null,
          }));
        }
      }
    } catch (e) { /* library.json 不存在/壞掉：保留注入列，不崩 */ }
  }
  const seen = new Set();
  ARCHIVE_WORKS = imported.concat(fileWorks).filter((w) => {
    if (seen.has(w.id)) return false; seen.add(w.id); return true;
  });
  const here = decodeURIComponent(location.pathname.split('/').pop() || '');
  const cur = ARCHIVE_WORKS.find((w) => w.path === here) || ARCHIVE_WORKS[0];
  if (cur && !imported.some((w) => w.id === activeWorkId)) activeWorkId = cur.id;
  renderArchiveShelf();
})();

function syncTranscript(t) {
  const idx = t === null ? -1 : activeSegments.findIndex((s) => t >= s.start && t < s.end);
  if (idx === state.nowIdx) return;
  state.nowIdx = idx;
  nodeRef.transcriptList.classList.toggle('has-active', idx >= 0);
  transcriptItems.forEach((li, i) => {
    const isNow = i === idx;
    const isNear = idx >= 0 && Math.abs(i - idx) === 1;
    li.classList.toggle('now', isNow);
    li.classList.toggle('near', isNear);
    if (isNow) li.setAttribute('aria-current', 'true');
    else li.removeAttribute('aria-current');
  });
}

function renderAt(t) {
  const text = t !== null ? subtitleAt(t) : '';
  if (text !== state.lastText) {
    state.lastText = text;
    nodeRef.subtitleText.textContent = text;
    /* 防抖：只在主段落真的切換時播一次；重疊段落進出造成文字變化、
       邊界來回跳、800ms 內連續切換都不重播（文字照常即時更新）。 */
    const primary = t !== null ? activeSegmentsAt(t)[0] : null;
    const key = primary ? (primary.start + '|' + primary.end + '|' + primary.kind) : '';
    const now = performance.now();
    if (text && state.motionOn && key && key !== state.lastCaptionKey &&
        now - state.lastCaptionAnimAt >= 800) {
      state.lastCaptionAnimAt = now;
      nodeRef.subtitleText.classList.remove('sub-enter');
      void nodeRef.subtitleText.offsetWidth;
      nodeRef.subtitleText.classList.add('sub-enter');
    }
    state.lastCaptionKey = key;
  }
  if (t !== null) nodeRef.demoClock.textContent = formatClock(t);
  syncTranscript(t);
}

function stopLoop() {
  if (state.rafId !== null) {
    cancelAnimationFrame(state.rafId);
    state.rafId = null;
  }
}

function tick() {
  let t = state.fakeTime;
  if (state.isDemoPlaying) {
    const maxT = activeSegments.length ? activeSegments[activeSegments.length - 1].end : 14.5;
    t = (state.demoBaseTime + (performance.now() - state.demoStartPerf) / 1000) % maxT;
    state.fakeTime = t;
  } else if (t === null && state.player && state.player.getCurrentTime) {
    try { t = state.player.getCurrentTime(); } catch (e) { t = null; }
  }
  renderAt(t);
  if (state.isPlaying || state.isDemoPlaying) {
    state.rafId = requestAnimationFrame(tick);
  } else {
    state.rafId = null;
  }
}

function startLoop() {
  if (state.rafId === null) state.rafId = requestAnimationFrame(tick);
}

window.__setFakeTime = (t) => { state.fakeTime = t; renderAt(t); };
/* 字幕進場播完就移除 class，不留 fill 狀態、不被重排重觸發 */
nodeRef.subtitleText.addEventListener('animationend', () => {
  nodeRef.subtitleText.classList.remove('sub-enter');
});

function setDemoPlayVisual(playing) {
  if (nodeRef.demoPlayIcon) {
    nodeRef.demoPlayIcon.innerHTML = playing
      ? '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>'
      : '<path d="M8 5.14v14l11-7-11-7z"/>';
  }
  if (nodeRef.demoPlayLabel) {
    nodeRef.demoPlayLabel.textContent = playing ? '暫停預覽' : '預覽播放';
  }
}

function toggleDemoPlay() {
  if (state.isDemoPlaying) {
    state.isDemoPlaying = false;
    stopLoop();
    exitCinemaIdle();
    setDemoPlayVisual(false);
  } else {
    state.isDemoPlaying = true;
    state.demoBaseTime = state.fakeTime !== null ? state.fakeTime : 0;
    state.demoStartPerf = performance.now();
    setDemoPlayVisual(true);
    startLoop();
    if (state.magneticSnap) centerPlayerSmoothly();
    scheduleCinemaIdle();
  }
}

/* ==========================================================================
   12. 事件綁定（100% 經由 nodeRef）
   ========================================================================== */
[nodeRef.modeLightBtn, nodeRef.modeAutoBtn, nodeRef.modeDarkBtn].forEach((btn) => {
  btn.addEventListener('click', () => {
    const val = btn.dataset.modeVal;
    applyMode(val, true);
    savePref('theme', val);
    savePref('subtheme', document.documentElement.dataset.subtheme);
  });
});
if (darkQuery.addEventListener) {
  darkQuery.addEventListener('change', () => {
    if (state.theme === 'auto') applyMode('auto', true);
  });
}

nodeRef.bgThemeToggle.addEventListener('click', () => {
  const curIdx = BG_THEMES.findIndex((b) => b.id === state.bgtheme);
  const next = BG_THEMES[(curIdx + 1) % BG_THEMES.length];
  applyBgTheme(next.id);
  savePref('bgtheme', next.id);
  triggerEcho(nodeRef.bgThemeToggle);
  showSwitchToast('背景主題：' + next.label);
});

nodeRef.paletteToggle.addEventListener('click', () => {
  const curIdx = PALETTES.findIndex((p) => p.id === state.palette);
  const next = PALETTES[(curIdx + 1) % PALETTES.length];
  applyPalette(next.id);
  savePref('palette', next.id);
  triggerEcho(nodeRef.paletteToggle);
  showSwitchToast('主題色：' + next.label);
});

nodeRef.fontToggle.addEventListener('click', () => {
  const curIdx = SUBFONTS.findIndex((f) => f.id === state.subfont);
  const next = SUBFONTS[(curIdx + 1) % SUBFONTS.length];
  applySubfont(next.id);
  savePref('subfont', next.id);
  triggerEcho(nodeRef.fontToggle);
});

nodeRef.subThemeToggle.addEventListener('click', () => {
  const next = state.subtheme === 'dark' ? 'light' : 'dark';
  applySubTheme(next);
  savePref('subtheme', next);
  triggerEcho(nodeRef.subThemeToggle);
});

nodeRef.motionToggle.addEventListener('click', () => {
  const next = state.motionOn ? 'off' : 'on';
  applyMotion(next);
  savePref('motion', next); /* 手動選擇存 IndexedDB，覆寫平台預設 */
  showSwitchToast(state.motionOn ? '動效已開啟' : '動效已關閉');
});

nodeRef.smallerBtn.addEventListener('click', () => {
  state.scale = Math.max(SCALE_MIN, +(state.scale - SCALE_STEP).toFixed(2));
  fitSubtitleSize();
  savePref('scale', state.scale);
  triggerEcho(nodeRef.scaleReadout);
});
nodeRef.biggerBtn.addEventListener('click', () => {
  state.scale = Math.min(SCALE_MAX, +(state.scale + SCALE_STEP).toFixed(2));
  fitSubtitleSize();
  savePref('scale', state.scale);
  triggerEcho(nodeRef.scaleReadout);
});
nodeRef.scaleReadout.addEventListener('click', () => {
  state.scale = 1;
  fitSubtitleSize();
  savePref('scale', 1);
  triggerEcho(nodeRef.scaleReadout);
});

nodeRef.demoPlayBtn.addEventListener('click', toggleDemoPlay);

if (nodeRef.archiveList) {
  const scrollStep = () => Math.max(240, Math.round(nodeRef.archiveList.clientWidth * 0.72));
  if (nodeRef.archivePrevBtn) {
    nodeRef.archivePrevBtn.addEventListener('click', () => {
      nodeRef.archiveList.scrollBy({ left: -scrollStep(), behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  }
  if (nodeRef.archiveNextBtn) {
    nodeRef.archiveNextBtn.addEventListener('click', () => {
      nodeRef.archiveList.scrollBy({ left: scrollStep(), behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  }
  nodeRef.archiveList.addEventListener('wheel', (e) => {
    if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && nodeRef.archiveList.scrollWidth > nodeRef.archiveList.clientWidth) {
      e.preventDefault();
      nodeRef.archiveList.scrollLeft += e.deltaY;
    }
  }, { passive: false });
}

if (nodeRef.archiveImportBtn && nodeRef.archiveFileInput && nodeRef.archiveImportBar) {
  nodeRef.archiveImportBtn.addEventListener('click', () => {
    const isOpen = nodeRef.archiveImportBar.classList.toggle('is-open');
    nodeRef.archiveImportBtn.setAttribute('aria-expanded', String(isOpen));
    if (isOpen && nodeRef.archiveUrlInput) nodeRef.archiveUrlInput.focus();
  });
  if (nodeRef.archivePickFileBtn) {
    nodeRef.archivePickFileBtn.addEventListener('click', () => nodeRef.archiveFileInput.click());
  }
  nodeRef.archiveFileInput.addEventListener('change', async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const raw = await file.text();
    /* 匯入 library.json：合併進瀏覽器歷史庫 */
    try {
      const data = JSON.parse(raw);
      const items = Array.isArray(data) ? data : data.items;
      if (Array.isArray(items) && items.length && items[0].video_id) {
        let added = 0;
        for (const it of items) {
          if (!it || !it.video_id) continue;
          const work = {
            id: 'lib-' + (it.path || it.video_id), title: it.title || it.video_id,
            date: it.date || '', videoId: it.video_id,
            url: 'https://youtu.be/' + it.video_id, subUrl: '',
            segCount: it.segments, segments: [], imported: true,
          };
          if (!ARCHIVE_WORKS.some((w) => w.id === work.id)) {
            ARCHIVE_WORKS.push(work); added += 1;
          }
          await HustleOrangeDB.saveWork(work);
        }
        renderArchiveShelf();
        showSwitchToast('已匯入歷史 ' + added + ' 部');
        e.target.value = '';
        return;
      }
    } catch (err) {}
    const parsed = parseSubtitleText(raw);
    if (!parsed.length) {
      showSwitchToast('無法解析字幕檔，請確認為 .srt / .vtt / .json');
      e.target.value = '';
      return;
    }
    const baseName = file.name.replace(/\.[^.]+$/, '');
    const typedUrl = nodeRef.archiveUrlInput ? nodeRef.archiveUrlInput.value.trim() : '';
    const targetUrl = typedUrl || 'https://youtu.be/VIDEO_ID';
    const newId = 'import-' + Date.now();
    const newWork = {
      id: newId,
      title: baseName,
      date: new Date().toISOString().slice(0, 10),
      videoId: extractYouTubeId(targetUrl),
      url: targetUrl,
      subUrl: '',
      segments: parsed,
      imported: true,
    };
    ARCHIVE_WORKS.unshift(newWork);
    await HustleOrangeDB.saveWork(newWork);
    nodeRef.archiveImportBar.classList.remove('is-open');
    nodeRef.archiveImportBtn.setAttribute('aria-expanded', 'false');
    if (nodeRef.archiveUrlInput) nodeRef.archiveUrlInput.value = '';
    await loadArchiveWork(newId, true);
    e.target.value = '';
  });
}

if (nodeRef.archiveExportBtn) {
  nodeRef.archiveExportBtn.addEventListener('click', () => {
    const items = ARCHIVE_WORKS.map((w) => ({
      video_id: w.videoId || extractYouTubeId(w.url), title: w.title,
      date: w.date || '', segments: (w.segments && w.segments.length) ? w.segments.length : (w.segCount || 0),
      path: w.path || '',
    }));
    const blob = new Blob([JSON.stringify({ items }, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'library.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    showSwitchToast('已匯出歷史 library.json');
  });
}

nodeRef.cinemaPill.addEventListener('click', () => {
  if (state.manualFocus) exitCinemaIdle(true);
  else enterCinemaIdle(true);
  triggerEcho(nodeRef.cinemaPill);
});

nodeRef.cinemaBackdrop.addEventListener('click', () => {
  if (state.manualFocus) exitCinemaIdle(true);
});

window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && state.isCinemaIdle) exitCinemaIdle(true);
});

nodeRef.accTrigger.addEventListener('click', () => {
  const next = !state.accOpen;
  applyAccordionState(next);
  savePref('accOpen', next);
});

nodeRef.resetDbBtn.addEventListener('click', async () => {
  await HustleOrangeDB.clearAll();
  applyMode(DEFAULT_PREFS.theme, true);
  applyBgTheme(DEFAULT_PREFS.bgtheme);
  applyPalette(DEFAULT_PREFS.palette);
  applySubfont(DEFAULT_PREFS.subfont);
  applySubTheme(DEFAULT_PREFS.subtheme, true);
  applyMotion(DEFAULT_PREFS.motion); /* 回平台預設：Windows 關、其他開 */
  state.scale = DEFAULT_PREFS.scale;
  fitSubtitleSize();
  applyAccordionState(DEFAULT_PREFS.accOpen);
  nodeRef.dbStatusText.textContent = '已恢復預設';
  triggerEcho(nodeRef.resetDbBtn);
});

if (canHover && !reducedMotion) {
  let hoverActive = false;
  let tTx = 0, tTy = 0, tRx = 0, tRy = 0;
  let cTx = 0, cTy = 0, cRx = 0, cRy = 0;
  let hoverRaf = 0;

  function stepPlayerHover() {
    const k = hoverActive ? 0.16 : 0.14;
    cTx += (tTx - cTx) * k;
    cTy += (tTy - cTy) * k;
    cRx += (tRx - cRx) * k;
    cRy += (tRy - cRy) * k;

    const settled =
      Math.abs(tTx - cTx) < 0.04 &&
      Math.abs(tTy - cTy) < 0.04 &&
      Math.abs(tRx - cRx) < 0.02 &&
      Math.abs(tRy - cRy) < 0.02;

    if (settled) {
      cTx = tTx; cTy = tTy; cRx = tRx; cRy = tRy;
      hoverRaf = 0;
      if (!hoverActive) {
        nodeRef.playerFrame.style.transform = '';
        return;
      }
    } else {
      hoverRaf = requestAnimationFrame(stepPlayerHover);
    }

    nodeRef.playerFrame.style.transform =
      `perspective(1100px) translate3d(${cTx.toFixed(2)}px, ${cTy.toFixed(2)}px, 0) rotateY(${cRy.toFixed(2)}deg) rotateX(${cRx.toFixed(2)}deg)`;
  }

  function kickPlayerHover() {
    if (!hoverRaf) hoverRaf = requestAnimationFrame(stepPlayerHover);
  }

  nodeRef.playerFrame.addEventListener('pointerenter', () => {
    if (state.manualFocus || !state.motionOn) return;
    hoverActive = true;
    tTy = -5;
    nodeRef.playerFrame.classList.add('is-hovered');
    kickPlayerHover();
  });

  nodeRef.playerFrame.addEventListener('pointermove', (e) => {
    if (state.manualFocus || !state.motionOn) return;
    const r = nodeRef.playerFrame.getBoundingClientRect();
    const nx = Math.max(-0.5, Math.min(0.5, (e.clientX - r.left) / r.width - 0.5));
    const ny = Math.max(-0.5, Math.min(0.5, (e.clientY - r.top) / r.height - 0.5));
    /* 防抖：目標量化＋死區，框移動回饋滑鼠座標不再追著抖 */
    const nTx = Math.round(nx * 8 * 2) / 2;
    const nTy = Math.round((-5 + ny * 5) * 2) / 2;
    const nRy = Math.round(nx * 3.2 * 4) / 4;
    const nRx = Math.round(-ny * 2.2 * 4) / 4;
    if (Math.abs(nTx - tTx) < 0.5 && Math.abs(nTy - tTy) < 0.5 &&
        Math.abs(nRy - tRy) < 0.25 && Math.abs(nRx - tRx) < 0.25) return;
    hoverActive = true;
    tTx = nTx; tTy = nTy; tRy = nRy; tRx = nRx;
    kickPlayerHover();
  });

  nodeRef.playerFrame.addEventListener('pointerleave', () => {
    hoverActive = false;
    tTx = 0; tTy = 0; tRx = 0; tRy = 0;
    nodeRef.playerFrame.classList.remove('is-hovered');
    kickPlayerHover();
  });
}

let scrollDirty = false;
let lastProgress = -1;
function updateScrollProgress() {
  scrollDirty = false;
  const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
  if (maxScroll <= 16) {
    if (lastProgress !== -2) {
      lastProgress = -2;
      nodeRef.scrollProgress.classList.remove('visible');
      nodeRef.scrollProgress.style.transform = 'scaleX(0)';
    }
    return;
  }
  const p = Math.min(1, Math.max(0, window.scrollY / maxScroll));
  if (Math.abs(p - lastProgress) > 0.001) {
    lastProgress = p;
    nodeRef.scrollProgress.classList.add('visible');
    nodeRef.scrollProgress.style.transform = 'scaleX(' + p.toFixed(4) + ')';
  }
}

window.addEventListener('scroll', () => {
  if (!scrollDirty) {
    scrollDirty = true;
    requestAnimationFrame(updateScrollProgress);
  }
  /* 自己置中捲動觸發的 scroll 不算使用者活動，不再排磁吸（防迴圈抖） */
  if (state.isAutoScrolling) return;
  onUserActivity();
  clearTimeout(state.scrollSnapTimer);
  state.scrollSnapTimer = setTimeout(() => {
    if (state.isCinemaIdle) centerPlayerSmoothly();
    else checkMagneticSnapOnScrollStop();
  }, 220);
}, { passive: true });

window.addEventListener('resize', () => {
  if (!scrollDirty) {
    scrollDirty = true;
    requestAnimationFrame(updateScrollProgress);
  }
  fitSubtitleSize();
  syncVerticalCenterPadding();
  if (state.isCinemaIdle) centerPlayerSmoothly(true);
}, { passive: true });

['pointermove', 'pointerdown', 'keydown', 'touchstart'].forEach((evt) => {
  window.addEventListener(evt, onUserActivity, { passive: true });
});

new ResizeObserver(() => {
  fitSubtitleSize();
  syncVerticalCenterPadding();
}).observe(nodeRef.stage);

/* ==========================================================================
   13. YouTube IFrame API
   ========================================================================== */
const urlParams = new URLSearchParams(location.search);
const startAt = parseFloat(urlParams.get('t')) || 0;

if (VIDEO_ID !== 'VIDEO_ID') {
  nodeRef.demoOverlay.classList.add('is-hidden');
  window.onYouTubeIframeAPIReady = function () {
    state.player = new YT.Player('yt', {
      videoId: VIDEO_ID,
      playerVars: { rel: 0, playsinline: 1, cc_load_policy: 0, start: Math.floor(startAt) },
      events: {
        onReady: (e) => {
          if (startAt) e.target.seekTo(startAt, true);
          if (state.fakeTime !== null) renderAt(state.fakeTime);
        },
        onStateChange: (e) => {
          if (window.YT && e.data === YT.PlayerState.PLAYING) {
            state.fakeTime = null;
            state.isPlaying = true;
            startLoop();
            if (state.magneticSnap) centerPlayerSmoothly();
            scheduleCinemaIdle();
          } else {
            state.isPlaying = false;
            stopLoop();
            exitCinemaIdle();
            if (state.player && state.player.getCurrentTime) {
              try {
                const ct = state.player.getCurrentTime();
                renderAt(ct);
                savePref('lastTime', ct);
              } catch (err) {}
            }
          }
        },
      },
    });
  };
  const ytScript = document.createElement('script');
  ytScript.src = 'https://www.youtube.com/iframe_api';
  document.head.appendChild(ytScript);
}

/* ==========================================================================
   14. 啟動：M31 門禁驗證 ＋ VERI 節點掛載 ＋ DB 還原設定
   ========================================================================== */
(async function boot() {
  M31Runtime.hydrate();
  const report = M31Runtime.validateProject(M31_PROJECT, nodeRef);

  const { prefs, backend } = await HustleOrangeDB.loadAll();
  const qTheme = urlParams.get('theme');
  const qSub = urlParams.get('subtheme');
  const qPalette = urlParams.get('palette');
  const qBg = urlParams.get('bgtheme');
  const qWork = urlParams.get('work');
  if (qWork && ARCHIVE_WORKS.some((w) => w.id === qWork)) {
    await loadArchiveWork(qWork, false);
  }

  applyMode(qTheme || prefs.theme);
  applyBgTheme(qBg || prefs.bgtheme);
  applyPalette(qPalette || prefs.palette);
  applySubfont(prefs.subfont);
  const resolvedSubInit = qSub || prefs.subtheme;
  applySubTheme(resolvedSubInit, resolvedSubInit === 'auto');
  state.scale = typeof prefs.scale === 'number' ? prefs.scale : 1;
  fitSubtitleSize();
  applyAccordionState(prefs.accOpen);
  applyMotion(urlParams.get('motion') || prefs.motion);
  if (prefs.manualFocus) enterCinemaIdle(true);

  const initialTime = urlParams.has('fake')
    ? (parseFloat(urlParams.get('fake')) || 0)
    : (prefs.lastTime > 0 ? prefs.lastTime : 0);
  state.fakeTime = initialTime;
  renderAt(initialTime);
  syncVerticalCenterPadding();
  updateScrollProgress();

  const gateTag = report.ok
    ? 'VERI × M31 門禁通過（' + report.nodes + ' 節點／' + report.seams + ' 縫）'
    : 'VERI × M31 門禁警告（' + report.errors.length + '）';
  nodeRef.dbStatusText.textContent = gateTag + ' · 本機 ' + backend + ' 記憶中';

  window.__VERI_NODES = VERI_NODES;
  window.__VERI_SEAMS = VERI_SEAMS;
  window.__M31_PROJECT = M31_PROJECT;
  window.__M31_REPORT = report;
  window.__THETA_DECISIONS = THETA_DECISIONS;
  window.__nodeRefKeys = Object.keys(nodeRef);
})();

/* 字幕總覽三行模式（2026-12-28）：點開全表浮層，選段後自動收 */
(function () {
  var sec = document.querySelector('.transcript-section');
  if (!sec || sec.dataset.threeLine) return;
  sec.dataset.threeLine = '1';
  sec.title = '點開看全部字幕';
  sec.addEventListener('click', function (e) {
    if (!sec.classList.contains('is-expanded')) {
      e.preventDefault();
      e.stopPropagation();
      sec.classList.add('is-expanded');
      var now = sec.querySelector('li.now');
      if (now) now.scrollIntoView({ block: 'center' });
    } else {
      setTimeout(function () { sec.classList.remove('is-expanded'); }, 0);
    }
  }, true);
  document.addEventListener('click', function (e) {
    if (sec.classList.contains('is-expanded') && !sec.contains(e.target)) {
      sec.classList.remove('is-expanded');
    }
  });
})();

/* 字幕總覽拖曳捲動（2026-12-28）：滑鼠拖動捲動，拖過不誤觸點開/跳段 */
(function () {
  var list = document.querySelector('.transcript');
  if (!list || list.dataset.dragScroll) return;
  list.dataset.dragScroll = '1';
  var down = false, startY = 0, startTop = 0, moved = 0;
  list.addEventListener('pointerdown', function (e) {
    down = true; moved = 0;
    startY = e.clientY; startTop = list.scrollTop;
  });
  window.addEventListener('pointermove', function (e) {
    if (!down) return;
    var dy = e.clientY - startY;
    if (Math.abs(dy) > 4) {
      moved = Math.abs(dy);
      list.classList.add('is-dragging');
      list.scrollTop = startTop - dy;
    }
  });
  window.addEventListener('pointerup', function () {
    down = false;
    list.classList.remove('is-dragging');
  });
  list.addEventListener('click', function (e) {
    if (moved > 6) {
      e.preventDefault();
      e.stopPropagation();
      moved = 0;
    }
  }, true);
})();
