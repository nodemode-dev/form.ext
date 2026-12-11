import { notify } from './toast';

export interface DesktopEntryStatus {
  outcome: string;
  appimage: boolean;
  enabled: boolean;
  path: string;
}

const NOTICE = 'form.ext was added to your applications menu. You can remove it now or turn this off at any time in Settings.';

export const desktopEntry: DesktopEntryStatus = { outcome: 'none', appimage: false, enabled: false, path: '' };

const tauri = (): boolean => '__TAURI_INTERNALS__' in window;

async function call<T>(cmd: string, args?: Record<string, unknown>): Promise<T> {
  const core = await import('@tauri-apps/api/core');
  return core.invoke<T>(cmd, args);
}

export async function setDesktopEntry(on: boolean): Promise<void> {
  if (!tauri()) return;
  try {
    await call('desktop_entry_set', { on });
    Object.assign(desktopEntry, await call<DesktopEntryStatus>('desktop_entry_status'));
  } catch {
    return;
  }
}

export async function checkDesktopEntry(): Promise<void> {
  if (!tauri()) return;
  try {
    Object.assign(desktopEntry, await call<DesktopEntryStatus>('desktop_entry_status'));
  } catch {
    return;
  }
  if (desktopEntry.outcome === 'added') notify(NOTICE, 'info', { label: 'Remove', run: () => void setDesktopEntry(false) });
}
