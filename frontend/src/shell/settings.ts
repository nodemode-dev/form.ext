import { api, errorMessage } from './api';
import { esc } from './dom';
import { desktopEntry, setDesktopEntry } from './desktop-entry';
import { emit } from './events';
import { icon } from './icons';
import { HOSTS } from './products';
import { ProvidersGroup } from './providers';
import { showDockTourAgain } from '../dock-tour';
import { titlebar, useDesktopTitlebar } from './titlebar';
import { storage } from './storage';
import { ACCENTS, theme } from './theme';
import { THEMES } from './themes';
import { readScale, setScale, UI_SCALE_EVENT, UI_SCALE_PRESETS } from './ui-scale';
import { VERSION } from './version';
import { notify } from './toast';

type Json = Record<string, any>;

interface KeyRow {
  id: string;
  name: string;
}

type Row =
  | { kind: 'text'; label: string; path: string; ph?: string; ro?: boolean; stack?: boolean }
  | { kind: 'select'; label: string; path: string; options: () => [string, string][] }
  | { kind: 'toggle'; label: string; path: string }
  | { kind: 'slider'; label: string; path: string; min: number; max: number }
  | { kind: 'themes' }
  | { kind: 'scale' }
  | { kind: 'note'; html: string; when?: string }
  | { kind: 'notices' }
  | { kind: 'tour' }
  | { kind: 'providers' };

interface Group {
  label: string;
  rows: Row[];
  when?: string;
}

interface Section {
  id: string;
  icon: string;
  groups: Group[];
}

const SPOT_KEY = 'formext.prefs.spot';
const RAIL_KEY = 'formext.prefs.rail';
const FOLD_KEY = 'formext.prefs.folded';

let keyRows: KeyRow[] = [];
let providers: ProvidersGroup | null = null;

const SECTIONS: Section[] = [
  {
    id: 'General',
    icon: 'sliders',
    groups: [
      {
        label: 'New extensions',
        rows: [
          { kind: 'text', label: 'Author', path: 'author' },
          { kind: 'text', label: 'Licence', path: 'licence' },
          { kind: 'select', label: 'App for New', path: 'default_product', options: () => HOSTS.map((h) => [h.id, h.name]) },
          { kind: 'note', html: 'Author and Licence are written into the manifest of every new project and every starter copy. Licence is an SPDX id such as Apache-2.0 or MIT. App for New is the host the New flow starts on.' },
        ],
      },
      {
        label: 'Settings storage',
        rows: [
          { kind: 'text', label: 'Data folder', path: 'home', ro: true, stack: true },
          { kind: 'note', html: 'Projects, builds and publisher keys live in this folder, with settings.json. <code>FORMEXT_HOME</code> sets another folder. The window&#39;s own choices (theme, open tabs, the manifest inspector) stay in the web view&#39;s storage.' },
        ],
      },
    ],
  },
  {
    id: 'Interface',
    icon: 'window',
    groups: [
      {
        label: 'Theme',
        rows: [
          { kind: 'themes' },
          { kind: 'note', html: '26 themes for the whole window, six of them light; FORM-DARK and AMOLED Black are true black for OLED screens. The accent colours buttons, switches and selections, and text on it turns black or white so it stays readable. The command Toggle Light and Dark Theme has the shortcut <code>Mod+Shift+L</code>. The simulated app in Preview has its own theme.' },
        ],
      },
      {
        label: 'Interface size',
        rows: [
          { kind: 'scale' },
          { kind: 'note', html: 'The size of the whole window: text, controls and panels. Choose a size or type one from 50 to 200 %. Zoom In, Zoom Out and Actual Size in the View menu do the same, with <code>Mod+=</code>, <code>Mod+-</code> and <code>Mod+0</code>.' },
        ],
      },
      {
        label: 'Desktop app',
        when: '__appimage',
        rows: [
          { kind: 'toggle', label: 'Add to the applications menu (AppImage)', path: '__desktop' },
        ],
      },
      {
        label: 'Window',
        when: '__titlebarSetting',
        rows: [
          { kind: 'toggle', label: "Use the desktop's titlebar", path: '__titlebar' },
          { kind: 'note', html: "On, the desktop draws the window's titlebar and form.ext's menus sit in a row of their own under it. Off, form.ext draws one titlebar with its menus, the window's title and the window buttons." },
        ],
      },
    ],
  },
  {
    id: 'Editor',
    icon: 'code',
    groups: [
      {
        label: 'Code editor',
        rows: [
          { kind: 'slider', label: 'Font size', path: 'editor.font_size', min: 10, max: 24 },
          { kind: 'slider', label: 'Tab size', path: 'editor.tab_size', min: 1, max: 8 },
          { kind: 'toggle', label: 'Wrap long lines', path: 'editor.wrap' },
          { kind: 'note', html: 'Used by the code editor for every file in the project: manifest.json, the entry page, scripts and styles. Tab size and wrapping apply to files opened afterwards.' },
        ],
      },
    ],
  },
  {
    id: 'Preview',
    icon: 'preview',
    groups: [
      {
        label: 'Simulated app',
        rows: [
          { kind: 'select', label: 'Theme', path: 'preview.theme', options: () => [['dark', 'Dark'], ['light', 'Light']] },
          { kind: 'select', label: 'Consent', path: 'preview.consent', options: () => [['ask', 'Ask'], ['grant', 'Grant'], ['deny', 'Deny']] },
          { kind: 'note', html: 'Theme is what the simulated host app tells the extension through <code>ext.theme</code>. Consent decides how the simulated host handles permissions: with Ask it shows its consent dialog once per version, before the extension&#39;s frame is created.' },
        ],
      },
    ],
  },
  {
    id: 'Publishing',
    icon: 'upload',
    groups: [
      {
        label: 'Signing',
        rows: [
          { kind: 'select', label: 'Publisher key', path: 'publisher', options: () => [['', 'None chosen'], ...keyRows.map((k): [string, string] => [k.id, `${k.name} (${k.id})`])] },
          { kind: 'note', html: 'The key that signs builds and submissions unless the Package pane is given another. New keys are made in the Package pane; this only picks the default.' },
        ],
      },
    ],
  },
  {
    id: 'Registry',
    icon: 'library',
    groups: [
      {
        label: 'Registry',
        rows: [
          { kind: 'text', label: 'Index address', path: 'registry.url', stack: true },
          { kind: 'text', label: 'Registry checkout', path: 'registry.checkout', ph: '/path/to/form.ext-registry', stack: true },
          { kind: 'note', html: 'The index address is the signed list form.ext downloads for the Library shelf; its signature is checked with the key compiled into this build. The checkout is a local clone of form.ext-registry so Submit to Registry can run the registry&#39;s own checks before a pull request.' },
        ],
      },
    ],
  },
  {
    id: 'FormPortal',
    icon: 'rocket',
    groups: [
      {
        label: 'Run in App',
        rows: [
          { kind: 'text', label: 'FormPortal folder', path: 'formportal_root', ph: 'default', stack: true },
          { kind: 'text', label: 'FormPortal command line', path: 'formportal_cli', ph: 'default', stack: true },
          { kind: 'note', html: 'The folder is where dev.json is written. Empty uses FormPortal&#39;s own folder; <code>FORMPORTAL_ROOT</code> overrides this setting. The command line is used by Install with FormPortal; empty finds <code>formportal-cli</code> on PATH or in an installed FormPortal, and <code>FORMPORTAL_CLI</code> overrides it.' },
        ],
      },
    ],
  },
  {
    id: 'Providers',
    icon: 'sparkles',
    groups: [
      {
        label: 'Language model provider',
        rows: [
          { kind: 'providers' },
          { kind: 'note', html: 'OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or your own OpenAI-compatible address with Add Custom. List Models asks the provider for its models. Ollama and LM Studio run on your computer or network; their address can be changed.' },
        ],
      },
    ],
  },
  {
    id: 'Developer',
    icon: 'terminal',
    groups: [
      {
        label: 'Developer',
        rows: [
          { kind: 'toggle', label: 'Developer mode', path: 'registry.developer' },
          { kind: 'note', html: 'Off unless you ask for it. When on and this build trusts no registry key yet, form.ext reads the registry index without checking its signature.' },
        ],
      },
      {
        label: 'Agent dock',
        rows: [{ kind: 'tour' }],
      },
      {
        label: 'Outside agents',
        rows: [
          { kind: 'text', label: 'MCP server', path: '__mcp', ro: true, stack: true },
          { kind: 'select', label: 'Outside agents', path: 'agent_access', options: () => [['', 'Ask'], ['allowed', 'Allowed'], ['blocked', 'Blocked']] },
          { kind: 'note', html: 'The saved agent permission was changed outside form.ext, so it is back to Ask.', when: 'agentAccessReset' },
          { kind: 'note', html: 'Claude Code, Codex, OpenCode, Grok Build, Cursor and Antigravity use the same engine through the command line and the MCP server, so a change an agent makes appears in the open window at once. With Ask, form.ext asks you in this window before an agent or the command line changes anything; reading always works, and without an open window the change is refused. Allowed lets them change projects without asking; Blocked refuses every change. The Studio\'s own Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity and Chat tabs are not outside agents and are not asked, but Blocked stops their changes too.' },
        ],
      },
    ],
  },
  {
    id: 'About',
    icon: 'info',
    groups: [
      {
        label: 'Licences and notices',
        rows: [
          { kind: 'note', html: `form.ext ${esc(VERSION)} by nodemode.ai.` },
          { kind: 'note', html: 'form.ext is licensed under the GPL-3.0-only. The Form Extension Contract kit, the SDK and the starters are Apache-2.0, so the extensions you make are yours to license. NOTICE.md lists every component that ships and why; the full licence text of each is below and in THIRD-PARTY-NOTICES.txt beside the app.' },
          { kind: 'notices' },
        ],
      },
    ],
  },
];

let state: Json = { editor: {}, preview: {}, registry: {} };
let loaded = false;

function getPath(path: string): any {
  if (path === '__mcp') return './formext run mcp';
  if (path === '__desktop') return desktopEntry.enabled;
  if (path === '__appimage') return desktopEntry.appimage;
  if (path === '__titlebar') return titlebar.desktop;
  if (path === '__titlebarSetting') return titlebar.setting;
  return path.split('.').reduce<any>((o, k) => (o == null ? undefined : o[k]), state);
}

function patchOf(path: string, value: unknown): Json {
  const keys = path.split('.');
  const out: Json = {};
  let cur = out;
  keys.forEach((k, i) => {
    if (i === keys.length - 1) cur[k] = value;
    else cur = cur[k] = {};
  });
  return out;
}

function merge(into: Json, from: Json): Json {
  for (const [k, v] of Object.entries(from)) {
    if (v && typeof v === 'object' && !Array.isArray(v) && into[k] && typeof into[k] === 'object') merge(into[k], v);
    else into[k] = v;
  }
  return into;
}

function apply(s: Json): void {
  document.documentElement.style.setProperty('--edit-font', `${Number(s.editor?.font_size) || 13}px`);
  emit('settings.changed', s);
}

export async function loadSettings(): Promise<void> {
  try {
    state = await api.get<Json>('/api/settings');
    loaded = true;
    apply(state);
  } catch {
    loaded = false;
  }
}

let pending: Json = {};
let timer = 0;

function queue(patch: Json): void {
  merge(pending, patch);
  merge(state, patch);
  window.clearTimeout(timer);
  timer = window.setTimeout(async () => {
    const body = pending;
    pending = {};
    try {
      state = await api.put<Json>('/api/settings', body);
      apply(state);
    } catch (err) {
      notify(errorMessage(err), 'error');
    }
  }, 300);
}

let built = false;
let scrim: HTMLElement;
let dlg: HTMLElement;
let pages: HTMLElement;
let rail: HTMLElement;
let wire: SVGSVGElement;
let port: HTMLElement;
let current = 'General';
let wireD = '';
let portY = NaN;
let spyQueued = false;
let spyMuted = 0;
let wireQueued = false;
let offset = { x: 0, y: 0 };
let returnFocus: Element | null = null;
const folded = new Set<string>(((): string[] => {
  try {
    return JSON.parse(storage.get(FOLD_KEY) || '[]');
  } catch {
    return [];
  }
})());

export async function loadNotices(box: HTMLDetailsElement): Promise<void> {
  const text = box.querySelector('.pf-notices-text');
  if (!box.open || !text || box.dataset.loaded) return;
  box.dataset.loaded = '1';
  try {
    const body = await api.get<unknown>('/api/notices');
    if (typeof body !== 'string') throw new Error('not text');
    text.textContent = body;
  } catch {
    delete box.dataset.loaded;
    text.textContent = 'The notices could not be loaded. THIRD-PARTY-NOTICES.txt beside the app holds the same text.';
  }
}

function rowHtml(row: Row, idx: string): string {
  if (row.kind === 'note') return `<p class="pf-note"${row.when ? ` data-when="${esc(row.when)}" hidden` : ''}>${row.html}</p>`;
  if (row.kind === 'providers') return '<div class="pf-providers"></div>';
  if (row.kind === 'tour') return '<div class="pf-row"><span>Agent dock tour</span><button class="btn sm" type="button" data-tour-again>Show agent dock tour again</button></div><p class="pf-note" data-tour-note aria-live="polite">A short tour of the Terminal tab in the Studio. It shows by itself once.</p>';
  if (row.kind === 'notices') return `<details class="pf-notices"><summary>Third-party notices</summary><pre class="pf-notices-text" tabindex="0">Loading the notices...</pre></details>`;
  if (row.kind === 'themes') {
    const swatches = THEMES.map((t) => `<button type="button" class="pf-swatch" data-theme="${t.id}" title="${esc(t.label)}" aria-label="${esc(t.label)}" style="background: linear-gradient(135deg, ${t.swatch[0]} 55%, ${t.swatch[1]} 55%); box-shadow: inset 0 0 0 1px color-mix(in srgb, ${t.swatch[2]} 22%, transparent)"><i></i></button>`).join('');
    const accents = ACCENTS.map(([hex, name]) => `<button type="button" class="pf-swatch pf-accent" data-accent="${hex}" title="${esc(name)}" aria-label="${esc(name)}" style="background: ${hex}"></button>`).join('');
    return `<div class="pf-row pf-themes stack"><span>Theme <em class="pf-theme-now"></em></span><div class="pf-grid">${swatches}</div></div><div class="pf-row pf-themes stack"><span>Accent</span><div class="pf-grid">${accents}</div></div>`;
  }
  const id = `pf-${idx}`;
  if (row.kind === 'scale') {
    const presets = UI_SCALE_PRESETS.map((p) => `<option value="${p}">${Math.round(p * 100)} %</option>`).join('');
    return `<div class="pf-row"><label for="${id}">Interface size</label><span class="pf-scale"><span class="pf-selwrap"><select class="pf-in" id="${id}" data-scale="preset">${presets}<option value="custom">Custom</option></select>${icon('chevron-down', 12)}</span><input class="pf-in pf-scale-pct" type="number" min="50" max="200" step="5" data-scale="custom" aria-label="Custom interface size in percent" /></span></div>`;
  }
  if (row.kind === 'text') {
    return `<div class="pf-row${row.stack ? ' stack' : ''}"><label for="${id}">${esc(row.label)}</label><input class="pf-in${row.ro ? ' ro' : ''}" id="${id}" type="text" data-path="${esc(row.path)}" ${row.ro ? 'readonly' : ''} placeholder="${esc(row.ph ?? '')}" autocomplete="off" spellcheck="false" /></div>`;
  }
  if (row.kind === 'select') {
    return `<div class="pf-row"><label for="${id}">${esc(row.label)}</label><span class="pf-selwrap"><select class="pf-in" id="${id}" data-path="${esc(row.path)}"></select>${icon('chevron-down', 12)}</span></div>`;
  }
  if (row.kind === 'toggle') {
    return `<label class="pf-row pf-tg"><span>${esc(row.label)}</span><input type="checkbox" data-path="${esc(row.path)}" /><span class="pf-sw"><i></i></span></label>`;
  }
  return `<div class="pf-row pf-slider"><label for="${id}">${esc(row.label)}</label><div class="pf-sctl"><input type="range" id="${id}" data-path="${esc(row.path)}" min="${row.min}" max="${row.max}" step="1" /><output class="pf-in pf-num"></output></div></div>`;
}

function build(): void {
  built = true;
  scrim = document.createElement('div');
  scrim.className = 'pf-scrim';
  scrim.hidden = true;
  let n = 0;
  const sections = SECTIONS.map(
    (s) =>
      `<section class="pf-sec" data-section="${s.id}" role="tabpanel"><button class="pf-sechead" type="button" aria-expanded="true"><span class="pf-secicon">${icon(s.icon, 16)}</span><span class="pf-seclabel">${s.id}</span><span class="pf-chev">${icon('chevron-down', 16)}</span></button><div class="pf-secbody">${s.groups
        .map((g) => `<section class="pf-group"${g.when ? ` data-when="${esc(g.when)}" hidden` : ''}><h3 class="pf-label">${esc(g.label)}</h3>${g.rows.map((r) => rowHtml(r, String(n++))).join('')}</section>`)
        .join('')}</div></section>`,
  ).join('');
  const tabs = SECTIONS.map((s) => `<button class="pf-tab" type="button" role="tab" data-section="${s.id}" title="${s.id}"><span class="pf-tabicon">${icon(s.icon, 18)}</span><span class="pf-tablabel">${s.id}</span></button>`).join('');
  scrim.innerHTML = `<div class="pf-dlg" role="dialog" aria-modal="true" aria-label="Preferences">
    <div class="pf-head"><span class="pf-headicon">${icon('settings', 16)}</span><span class="pf-title">Preferences</span><button class="pf-x" type="button" aria-label="Close">${icon('close', 16)}</button></div>
    <div class="pf-body"><div class="pf-pages">${sections}</div></div>
    <div class="pf-foot"><button class="btn primary pf-done" type="button">Done</button></div>
    <div class="pf-rail"><div class="pf-nav" role="tablist">${tabs}</div><button class="pf-fold" type="button" aria-label="Collapse tabs" aria-expanded="true">${icon('chevron-left', 16)}</button></div>
    <svg class="pf-wire" aria-hidden="true"><path class="pf-shade"></path><path class="pf-line"></path></svg><span class="pf-port"></span>
  </div>`;
  document.body.append(scrim);
  dlg = scrim.querySelector('.pf-dlg')!;
  pages = scrim.querySelector('.pf-pages')!;
  rail = scrim.querySelector('.pf-rail')!;
  wire = scrim.querySelector('.pf-wire')!;
  port = scrim.querySelector('.pf-port')!;
  dlg.classList.toggle('is-rail-collapsed', storage.get(RAIL_KEY) === '1');
  for (const name of folded) foldSection(name, true);

  scrim.querySelector('.pf-x')!.addEventListener('click', close);
  scrim.querySelector('.pf-done')!.addEventListener('click', close);
  scrim.addEventListener('pointerdown', (ev) => {
    if (ev.target === scrim) close();
  });
  scrim.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape') {
      ev.preventDefault();
      ev.stopPropagation();
      close();
    } else if (ev.key === 'Tab') keepTab(ev);
  });
  const nav = rail.querySelector<HTMLElement>('.pf-nav')!;
  nav.addEventListener('click', (ev) => {
    const tab = (ev.target as HTMLElement).closest<HTMLElement>('.pf-tab');
    if (tab) showSection(tab.dataset.section!, 'smooth');
  });
  nav.addEventListener('keydown', (ev) => {
    const list = Array.from(nav.querySelectorAll<HTMLElement>('.pf-tab'));
    const at = list.findIndex((t) => t.dataset.section === current);
    const to = ev.key === 'ArrowDown' ? (at + 1) % list.length : ev.key === 'ArrowUp' ? (at + list.length - 1) % list.length : ev.key === 'Home' ? 0 : ev.key === 'End' ? list.length - 1 : -1;
    if (to < 0) return;
    ev.preventDefault();
    showSection(list[to].dataset.section!, 'smooth');
    list[to].focus({ preventScroll: true });
  });
  nav.addEventListener('scroll', queueWire, { passive: true });
  bindMove(dlg.querySelector<HTMLElement>('.pf-head')!);
  new ResizeObserver(queueWire).observe(dlg);
  scrim.querySelector('[data-tour-again]')!.addEventListener('click', () => {
    const said = showDockTourAgain(close);
    scrim.querySelector('[data-tour-note]')!.textContent = said;
  });
  const fold = rail.querySelector<HTMLElement>('.pf-fold')!;
  fold.addEventListener('click', () => {
    const on = !dlg.classList.contains('is-rail-collapsed');
    dlg.classList.toggle('is-rail-collapsed', on);
    fold.setAttribute('aria-expanded', String(!on));
    fold.setAttribute('aria-label', on ? 'Expand tabs' : 'Collapse tabs');
    storage.set(RAIL_KEY, on ? '1' : '0');
    queueWire();
  });
  pages.addEventListener('click', (ev) => {
    const head = (ev.target as HTMLElement).closest<HTMLElement>('.pf-sechead');
    if (head) foldSection(head.parentElement!.dataset.section!);
  });
  const providerBox = scrim.querySelector<HTMLElement>('.pf-providers');
  if (providerBox) providers = new ProvidersGroup(providerBox);
  const notices = scrim.querySelector<HTMLDetailsElement>('.pf-notices');
  if (notices) notices.addEventListener('toggle', () => void loadNotices(notices));
  pages.addEventListener('scroll', queueSpy, { passive: true });
  window.addEventListener('resize', queueWire);

  pages.addEventListener('input', (ev) => onInput(ev.target as HTMLInputElement));
  pages.addEventListener('change', (ev) => onInput(ev.target as HTMLInputElement));
  pages.addEventListener('change', (ev) => {
    const t = ev.target as HTMLInputElement;
    if (t.dataset?.scale) onScale(t, true);
  });
  document.addEventListener(UI_SCALE_EVENT, (ev) => paintScale((ev as CustomEvent<{ scale: number }>).detail.scale));
  pages.addEventListener('click', (ev) => {
    const sw = (ev.target as HTMLElement).closest<HTMLElement>('.pf-swatch');
    if (sw?.dataset.accent) {
      theme.setAccent(sw.dataset.accent);
      paintThemes();
    } else if (sw?.dataset.theme) {
      theme.set(sw.dataset.theme);
      queue({ theme: theme.mode() });
      paintThemes();
    }
  });
}

function keepTab(ev: KeyboardEvent): void {
  const items = Array.from(dlg.querySelectorAll<HTMLElement>('button, input, select, textarea, summary, a[href]')).filter((n) => n.tabIndex >= 0 && !n.matches(':disabled') && n.getClientRects().length > 0);
  const first = items[0];
  const last = items[items.length - 1];
  if (!first) return;
  if (ev.shiftKey && document.activeElement === first) {
    ev.preventDefault();
    last.focus();
  } else if (!ev.shiftKey && document.activeElement === last) {
    ev.preventDefault();
    first.focus();
  }
}

function moveFrame(x: number, y: number): void {
  const r = dlg.getBoundingClientRect();
  if (!r.width) return;
  const left = r.left - offset.x;
  const top = r.top - offset.y;
  const nx = Math.round(Math.min(Math.max(x, 48 - r.width - left), window.innerWidth - 48 - left));
  const ny = Math.round(Math.min(Math.max(y, -top), window.innerHeight - 44 - top));
  offset = { x: nx, y: ny };
  const want = nx || ny ? `${nx}px ${ny}px` : '';
  if (dlg.style.translate !== want) dlg.style.translate = want;
}

function bindMove(head: HTMLElement): void {
  head.addEventListener('pointerdown', (ev) => {
    if (ev.button !== 0 || (ev.target as HTMLElement).closest('button')) return;
    const at = { ...offset };
    head.setPointerCapture(ev.pointerId);
    const move = (e: PointerEvent): void => moveFrame(at.x + e.clientX - ev.clientX, at.y + e.clientY - ev.clientY);
    const up = (): void => {
      head.removeEventListener('pointermove', move);
      head.removeEventListener('pointerup', up);
      head.removeEventListener('pointercancel', up);
      storage.set(SPOT_KEY, JSON.stringify(offset));
    };
    head.addEventListener('pointermove', move);
    head.addEventListener('pointerup', up);
    head.addEventListener('pointercancel', up);
  });
}

function paintScale(scale = readScale()): void {
  const sel = scrim.querySelector<HTMLSelectElement>('[data-scale="preset"]');
  const pct = scrim.querySelector<HTMLInputElement>('[data-scale="custom"]');
  if (!sel || !pct) return;
  const preset = UI_SCALE_PRESETS.find((p) => Math.abs(p - scale) < 0.001);
  const want = preset === undefined ? 'custom' : String(preset);
  if (sel.value !== want) sel.value = want;
  if (document.activeElement !== pct && pct.value !== String(Math.round(scale * 100))) pct.value = String(Math.round(scale * 100));
}

function onScale(t: HTMLInputElement | HTMLSelectElement, done: boolean): void {
  if (t.dataset.scale === 'preset') {
    if (t.value !== 'custom') void setScale(Number(t.value));
    return;
  }
  const pct = Number(t.value);
  if (!done || !Number.isFinite(pct) || t.value === '') return;
  void setScale(Math.min(200, Math.max(50, pct)) / 100);
}

function onInput(t: HTMLInputElement): void {
  if (t.dataset?.scale) return;
  const path = t.dataset?.path;
  if (!path) return;
  let value: unknown = t.value;
  if (path === '__desktop') {
    void setDesktopEntry(t.checked);
    return;
  }
  if (path === '__titlebar') {
    void useDesktopTitlebar(t.checked).then(sync);
    return;
  }
  if (t.type === 'checkbox') value = t.checked;
  else if (t.type === 'range') {
    value = Number(t.value);
    paintRange(t);
  } else if (t.tagName === 'INPUT') value = t.value.trim();
  queue(patchOf(path, value));
}

function paintRange(t: HTMLInputElement): void {
  const min = Number(t.min);
  const max = Number(t.max);
  t.style.setProperty('--pct', `${((Number(t.value) - min) / (max - min)) * 100}%`);
  const out = t.parentElement!.querySelector('output');
  if (out) out.textContent = t.value;
}

function paintThemes(): void {
  const accent = theme.accent().toLowerCase();
  for (const b of scrim.querySelectorAll<HTMLElement>('.pf-swatch')) b.classList.toggle('on', b.dataset.accent ? b.dataset.accent === accent : b.dataset.theme === theme.mode());
  const now = scrim.querySelector('.pf-theme-now');
  const label = THEMES.find((t) => t.id === theme.mode())?.label ?? '';
  if (now && now.textContent !== label) now.textContent = label;
}

function sync(): void {
  for (const sel of scrim.querySelectorAll<HTMLSelectElement>('select[data-path]')) {
    const row = SECTIONS.flatMap((s) => s.groups.flatMap((g) => g.rows)).find((r) => r.kind === 'select' && r.path === sel.dataset.path);
    if (row && row.kind === 'select') sel.innerHTML = row.options().map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join('');
  }
  for (const el of scrim.querySelectorAll<HTMLInputElement | HTMLSelectElement>('[data-path]')) {
    const v = getPath(el.dataset.path!);
    if (el instanceof HTMLInputElement && el.type === 'checkbox') el.checked = !!v;
    else if (el instanceof HTMLInputElement && el.type === 'range') {
      el.value = String(v ?? el.min);
      paintRange(el);
    } else el.value = v == null ? '' : String(v);
  }
  for (const el of scrim.querySelectorAll<HTMLElement>('[data-when]')) el.hidden = !getPath(el.dataset.when!);
  paintThemes();
  paintScale();
}

function foldSection(name: string, silent = false): void {
  const sec = pages.querySelector<HTMLElement>(`.pf-sec[data-section="${name}"]`);
  if (!sec) return;
  const on = silent ? true : !sec.classList.contains('is-folded');
  sec.classList.toggle('is-folded', on);
  sec.querySelector('.pf-sechead')!.setAttribute('aria-expanded', String(!on));
  if (!silent) {
    if (on) folded.add(name);
    else folded.delete(name);
    storage.set(FOLD_KEY, JSON.stringify([...folded]));
    queueWire();
  }
}

function markSection(name: string): void {
  current = name;
  for (const s of pages.querySelectorAll<HTMLElement>('.pf-sec')) s.classList.toggle('is-current', s.dataset.section === name);
  for (const t of rail.querySelectorAll<HTMLElement>('.pf-tab')) {
    const on = t.dataset.section === name;
    t.classList.toggle('is-active', on);
    t.setAttribute('aria-selected', String(on));
    t.tabIndex = on ? 0 : -1;
  }
  queueWire();
}

function showSection(name: string, behavior: ScrollBehavior): void {
  const sec = pages.querySelector<HTMLElement>(`.pf-sec[data-section="${name}"]`);
  if (!sec) return;
  if (sec.classList.contains('is-folded')) foldSection(name);
  markSection(name);
  const tab = rail.querySelector<HTMLElement>('.pf-tab.is-active');
  if (tab) {
    const nav = tab.parentElement!;
    const n = nav.getBoundingClientRect();
    const t = tab.getBoundingClientRect();
    if (t.top < n.top) nav.scrollTop += t.top - n.top - 6;
    else if (t.bottom > n.bottom) nav.scrollTop += t.bottom - n.bottom + 6;
  }
  spyMuted = performance.now() + 700;
  pages.scrollTo({ top: sec.getBoundingClientRect().top - pages.getBoundingClientRect().top + pages.scrollTop - 12, behavior });
}

function queueSpy(): void {
  if (spyQueued) return;
  spyQueued = true;
  requestAnimationFrame(() => {
    spyQueued = false;
    if (performance.now() < spyMuted) return;
    const top = pages.getBoundingClientRect().top + 24;
    const atEnd = pages.scrollHeight > pages.clientHeight + 4 && pages.scrollTop + pages.clientHeight >= pages.scrollHeight - 2;
    let best = current;
    for (const s of pages.querySelectorAll<HTMLElement>('.pf-sec')) {
      if (atEnd || s.getBoundingClientRect().top <= top) best = s.dataset.section!;
    }
    if (best !== current) markSection(best);
  });
}

function queueWire(): void {
  if (wireQueued) return;
  wireQueued = true;
  requestAnimationFrame(() => {
    wireQueued = false;
    drawWire();
  });
}

function drawWire(): void {
  if (scrim.hidden) return;
  const tab = rail.querySelector<HTMLElement>('.pf-tab.is-active');
  if (!tab) return;
  const f = dlg.getBoundingClientRect();
  const t = tab.getBoundingClientRect();
  const h = dlg.querySelector('.pf-head')!.getBoundingClientRect();
  const r = rail.getBoundingClientRect();
  const n = tab.parentElement!.getBoundingClientRect();
  if (!f.width || !r.width) return;
  const sx = Math.round(t.right - f.left);
  const ty = Math.round(Math.min(Math.max(t.top + t.height / 2, n.top), n.bottom) - f.top);
  const trunk = Math.round((r.right - f.left) * 0.55);
  const py = Math.round(h.bottom - f.top);
  const dir = py >= ty ? 1 : -1;
  const rad = Math.min(10, Math.abs(py - ty) / 2);
  const d = `M ${sx} ${ty} H ${trunk - rad} a ${rad} ${rad} 0 0 ${dir === 1 ? 1 : 0} ${rad} ${dir * rad} V ${py - dir * rad} a ${rad} ${rad} 0 0 ${dir === 1 ? 0 : 1} ${rad} ${dir * rad} H -7`;
  if (d !== wireD) {
    wireD = d;
    for (const p of wire.querySelectorAll('path')) p.setAttribute('d', d);
  }
  if (py !== portY) {
    portY = py;
    port.style.transform = `translateY(${py}px)`;
  }
}

async function refresh(): Promise<void> {
  try {
    const r = await api.get<{ keys: KeyRow[] }>('/api/keys');
    keyRows = r.keys;
  } catch {
    keyRows = [];
  }
  if (!scrim.hidden) sync();
}

export function openSettings(section?: string): void {
  if (!built) build();
  returnFocus = document.activeElement;
  sync();
  scrim.hidden = false;
  scrim.classList.add('open');
  expandGears(true);
  const spot = storage.json<{ x?: number; y?: number }>(SPOT_KEY, {});
  if (typeof spot.x === 'number' && typeof spot.y === 'number') moveFrame(spot.x, spot.y);
  showSection(section || current, 'auto');
  drawWire();
  scrim.querySelector<HTMLElement>('.pf-done')!.focus();
  void refresh();
  void providers?.load();
  if (!loaded) void loadSettings().then(sync);
}

function expandGears(on: boolean): void {
  for (const b of document.querySelectorAll('[data-prefs-open]')) b.setAttribute('aria-expanded', String(on));
}

export function closeSettings(): void {
  close();
}

function close(): void {
  if (!built || scrim.hidden) return;
  scrim.hidden = true;
  scrim.classList.remove('open');
  expandGears(false);
  if (returnFocus instanceof HTMLElement) returnFocus.focus();
}

export function settingsOpen(): boolean {
  return built && !scrim.hidden;
}
