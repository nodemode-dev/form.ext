export interface TitlebarState { own: boolean; desktop: boolean; setting: boolean }

const MAXIMIZE = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><rect x="3.5" y="3.5" width="9" height="9" rx="0.5"/></svg>';
const RESTORE = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><rect x="3.5" y="5.5" width="7" height="7" rx="0.5"/><path d="M5.5 5.5v-2h7v7h-2"/></svg>';
type Edge = 'North' | 'South' | 'East' | 'West' | 'NorthEast' | 'NorthWest' | 'SouthEast' | 'SouthWest';

export const titlebar: TitlebarState = { own: false, desktop: false, setting: false };
const inDesktop = (): boolean => '__TAURI_INTERNALS__' in window && !/Mac/.test(navigator.platform);
let maxed = false;

async function invoke<T>(cmd: string, args?: Record<string, unknown>): Promise<T | null> {
  if (!inDesktop()) return null;
  try {
    const core = await import('@tauri-apps/api/core');
    return await core.invoke<T>(cmd, args);
  } catch {
    return null;
  }
}

async function win() {
  const { getCurrentWindow } = await import('@tauri-apps/api/window');
  return getCurrentWindow();
}

function apply(): void {
  const root = document.documentElement;
  root.classList.toggle('has-own-titlebar', titlebar.own);
  root.classList.toggle('has-resize-edges', titlebar.own && /Linux/.test(navigator.platform));
}

async function syncMax(): Promise<void> {
  const on = !!(await (await win()).isMaximized().catch(() => false));
  if (on === maxed) return;
  maxed = on;
  const b = document.querySelector<HTMLButtonElement>('.fx-winctl [data-w="max"]');
  if (!b) return;
  b.innerHTML = on ? RESTORE : MAXIMIZE;
  b.title = on ? 'Restore' : 'Maximize';
  b.setAttribute('aria-label', b.title);
}

export async function mountTitlebar(): Promise<void> {
  if (!inDesktop()) return;
  for (const b of document.querySelectorAll<HTMLButtonElement>('.fx-winctl [data-w]')) {
    b.addEventListener('click', async () => {
      const w = await win();
      if (b.dataset.w === 'min') await w.minimize();
      if (b.dataset.w === 'max') await w.toggleMaximize();
      if (b.dataset.w === 'close') await w.close();
    });
  }
  for (const edge of document.querySelectorAll<HTMLElement>('.fx-resize[data-dir]')) {
    edge.addEventListener('mousedown', (e) => {
      if (e.button !== 0) return;
      e.preventDefault();
      void win().then((w) => w.startResizeDragging(edge.dataset.dir as Edge));
    });
  }
  const got = await invoke<TitlebarState>('titlebar_get');
  if (got) Object.assign(titlebar, got);
  apply();
  await (await win()).onResized(() => void syncMax());
  await syncMax();
}

export async function useDesktopTitlebar(on: boolean): Promise<void> {
  const next = await invoke<TitlebarState>('titlebar_set', { desktop: on });
  if (!next) return;
  Object.assign(titlebar, next);
  apply();
}
