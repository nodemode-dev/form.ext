import { emit } from './events';
import { storage } from './storage';
import { THEMES } from './themes';

export type ThemeMode = string;
const KEY = 'formext.theme';
const ACCENT_KEY = 'formext.accent';
export const DEFAULT_THEME = 'form-dark';
export const ACCENTS: [string, string][] = [['#4f6bff', 'form.ext blue'], ['#f97316', 'Orange'], ['#c8ee4f', 'Lime'], ['#1fe5c0', 'Teal'], ['#a98bf0', 'Violet'], ['#ff5f6d', 'Coral'], ['#ffae2b', 'Amber'], ['#f3ebe3', 'Ivory']];
const info = (id: string) => THEMES.find((t) => t.id === id);

export function themeMode(): ThemeMode {
  const mode = document.documentElement.dataset.theme ?? '';
  return info(mode) ? mode : DEFAULT_THEME;
}

export function themeLight(): boolean {
  return document.documentElement.dataset.tone === 'light';
}

export function accentInk(hex: string): '#000000' | '#ffffff' {
  const h = hex.replace('#', '');
  const full = h.length === 3 ? h.split('').map((c) => c + c).join('') : h.slice(0, 6);
  const n = parseInt(full, 16);
  if (Number.isNaN(n)) return '#ffffff';
  const lin = (c: number): number => { const s = c / 255; return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; };
  const lum = 0.2126 * lin((n >> 16) & 255) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255);
  return (lum + 0.05) / 0.05 >= 1.05 / (lum + 0.05) ? '#000000' : '#ffffff';
}

export function accentColor(): string {
  return document.documentElement.style.getPropertyValue('--accent-color').trim() || ACCENTS[0][0];
}

export function setAccent(hex: string): void {
  if (!/^#[0-9a-f]{6}$/i.test(hex) || hex.toLowerCase() === accentColor().toLowerCase()) return;
  const root = document.documentElement;
  root.style.setProperty('--accent-color', hex);
  root.style.setProperty('--accent-contrast', accentInk(hex));
  storage.set(ACCENT_KEY, hex);
  emit('shell.theme', { mode: themeMode(), tokens: themeTokens() });
}

export function themeTokens(): Record<string, string> {
  const cs = getComputedStyle(document.documentElement);
  const read = (name: string) => cs.getPropertyValue(name).trim();
  return {
    '--bg': read('--ground'),
    '--panel': read('--pane'),
    '--text': read('--ink'),
    '--muted': read('--ink-soft'),
    '--accent': read('--accent-color'),
    '--border': read('--edge'),
    '--radius': read('--radius'),
    '--float': read('--float'),
    '--input': read('--bg-input'),
    '--danger': read('--fault'),
    '--font': read('--font-ui'),
    '--font-mono': read('--font-code'),
  };
}

export function setTheme(mode: ThemeMode): void {
  const next = info(mode);
  if (!next || mode === themeMode()) return;
  const root = document.documentElement;
  root.dataset.theme = mode;
  root.style.colorScheme = next.light ? 'light' : 'dark';
  if (next.light && root.dataset.tone !== 'light') root.dataset.tone = 'light';
  else if (!next.light && root.hasAttribute('data-tone')) root.removeAttribute('data-tone');
  if (next.oled && !root.hasAttribute('data-oled')) root.setAttribute('data-oled', '');
  else if (!next.oled && root.hasAttribute('data-oled')) root.removeAttribute('data-oled');
  storage.set(KEY, mode);
  emit('shell.theme', { mode, tokens: themeTokens() });
}

export function toggleTheme(): void {
  setTheme(themeLight() ? DEFAULT_THEME : 'light');
}

export const theme = { mode: themeMode, light: themeLight, tokens: themeTokens, set: setTheme, toggle: toggleTheme, accent: accentColor, setAccent };
