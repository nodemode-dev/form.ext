import { api, errorMessage } from './api';
import { notify } from './toast';

export type FormFactor = 'desktop' | 'tablet' | 'phone';
interface Platform { os?: string; form?: string; keyboard?: boolean }
interface Bridge {
  save(token: string, path: string, name: string, mime: string): void;
  share(token: string, path: string, name: string, product: string): void;
  apps(): string;
  openApp(token: string, product: string): void;
  termuxState(): string;
  termuxAllow(token: string): void;
  termuxCheck(token: string): void;
  termuxRun(token: string, id: string): void;
}
export interface TermuxState { installed: boolean; permitted: boolean; answered: boolean; agents: { id: string; program: string; label: string }[]; steps: string[]; note: string }

const FORMS: readonly FormFactor[] = ['desktop', 'tablet', 'phone'];
const waiting = new Map<string, (label: string) => void>();
let serial = 0;

const bridge = (): Bridge | null => (window as unknown as { FormextAndroid?: Bridge }).FormextAndroid ?? null;
const platform = (): Platform => (window as unknown as { __FORM_PLATFORM__?: Platform }).__FORM_PLATFORM__ ?? {};

export const onAndroid = (): boolean => platform().os === 'android' && bridge() !== null;

export function formFactor(): FormFactor | null {
  const form = platform().form as FormFactor;
  return FORMS.includes(form) ? form : null;
}

function ask(call: (b: Bridge, token: string) => void): Promise<string> {
  const b = bridge();
  if (!b) return Promise.resolve('');
  const token = `t${++serial}`;
  return new Promise((done) => {
    waiting.set(token, done);
    call(b, token);
  });
}

export const openApp = (product: string): Promise<boolean> => ask((b, t) => b.openApp(t, product)).then((said) => said === 'ok');
export const sendPackage = (path: string, product: string): Promise<string> => ask((b, t) => b.share(t, path, path.split('/').pop() || 'extension.formpkg', product));
export const savePackage = (path: string): Promise<string> => ask((b, t) => b.save(t, path, path.split('/').pop() || 'extension.formpkg', 'application/vnd.formai.formpkg'));
export const termuxAllow = (): Promise<string> => ask((b, t) => b.termuxAllow(t));
export const termuxRun = (id: string): Promise<boolean> => ask((b, t) => b.termuxRun(t, id)).then((said) => said === 'ok');

export async function termuxCheck(): Promise<TermuxState> {
  const said = await ask((b, t) => b.termuxCheck(t));
  try {
    return JSON.parse(said) as TermuxState;
  } catch {
    return { installed: false, permitted: false, answered: false, agents: [], steps: [], note: 'Termux did not answer.' };
  }
}

export function refreshApps(): void {
  bridge()?.apps();
}

function apply(): void {
  const root = document.documentElement;
  const now = formFactor();
  for (const f of FORMS) {
    const want = f === now;
    if (root.classList.contains(`fx-form-${f}`) !== want) root.classList.toggle(`fx-form-${f}`, want);
  }
  const keys = !!platform().keyboard;
  if (root.classList.contains('fx-form-keyboard') !== keys) root.classList.toggle('fx-form-keyboard', keys);
}

async function bringIn(paths: string[]): Promise<void> {
  for (const path of paths) {
    try {
      await api.post('/api/library/import', { path });
      notify(`Imported ${path.split('/').pop()} as a new project.`, 'success');
    } catch (err) {
      notify(errorMessage(err), 'error');
    }
  }
}

export function startAndroid(): void {
  apply();
  window.addEventListener('form-platform', apply);
  const w = window as unknown as { __formextAndroidDone?: (token: string, label: string) => void; __formextOpen?: (paths: string[]) => void };
  w.__formextAndroidDone = (token, label) => {
    const done = waiting.get(token);
    waiting.delete(token);
    done?.(label);
  };
  w.__formextOpen = (paths) => void bringIn(paths);
}
