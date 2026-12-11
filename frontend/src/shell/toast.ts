import { esc } from './dom';
import { icon } from './icons';
import { write } from './output';
import type { Level } from './types';

let host: HTMLElement | null = null;
const MAX = 4;

export function mountToasts(el: HTMLElement): void {
  host = el;
}

export interface ToastAction {
  label: string;
  run: () => void;
}

export function notify(message: string, level: Level = 'info', action?: ToastAction): void {
  write('form.ext', message, level);
  if (!host) {
    console.log(`[${level}] ${message}`);
    return;
  }
  const el = document.createElement('div');
  el.className = `fx-toast ${level}`;
  el.setAttribute('role', level === 'error' ? 'alert' : 'status');
  el.innerHTML = `${icon(level)}<div class="msg">${esc(message)}</div><button class="btn ghost icon sm close" type="button" aria-label="Dismiss">${icon('close', 14)}</button>`;
  const dismiss = () => {
    if (el.classList.contains('leaving')) return;
    el.classList.add('leaving');
    window.setTimeout(() => el.remove(), 240);
  };
  if (action) {
    const act = document.createElement('button');
    act.type = 'button';
    act.className = 'btn sm act';
    act.textContent = action.label;
    act.addEventListener('click', () => action.run());
    el.querySelector('.msg')!.after(act);
  }
  el.addEventListener('click', dismiss);
  host.prepend(el);
  while (host.children.length > MAX) host.lastElementChild!.remove();
  const ttl = action ? 15000 : level === 'error' ? 8000 : level === 'warning' ? 6000 : 3800;
  let timer = window.setTimeout(dismiss, ttl);
  el.addEventListener('mouseenter', () => clearTimeout(timer));
  el.addEventListener('mouseleave', () => {
    timer = window.setTimeout(dismiss, 2000);
  });
}
