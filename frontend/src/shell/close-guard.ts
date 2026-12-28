import { errorMessage } from './api';
import { notify } from './toast';
import { settleClose, unsaved } from './unsaved';

let listening = false;
let held = false;
let asking = false;

async function tell(action: 'ready' | 'off' | 'ask' | 'close'): Promise<void> {
  const { invoke } = await import('@tauri-apps/api/core');
  await invoke('close_guard', { action });
}

export function holdClose(on: boolean): void {
  if (!listening || on === held) return;
  held = on;
  void tell(on ? 'ready' : 'off').catch(() => undefined);
}

async function answer(): Promise<void> {
  if (asking) return tell('ask').catch(() => undefined);
  asking = true;
  try {
    await tell('ask');
    if (await settleClose()) await tell('close');
  } catch (err) {
    notify(errorMessage(err), 'error');
  } finally {
    asking = false;
  }
}

export async function mountCloseGuard(): Promise<void> {
  if (!('__TAURI_INTERNALS__' in window)) return;
  const { listen } = await import('@tauri-apps/api/event');
  await listen('formext-close-requested', () => void answer());
  listening = true;
  holdClose(unsaved().length > 0);
}
