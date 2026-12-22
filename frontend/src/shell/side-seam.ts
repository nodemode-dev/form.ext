import { icon } from './icons';
import { qs } from './dom';
import { storage } from './storage';

const RAIL_KEY = 'formext.rail';
const WIDTH_KEY = 'formext.sideWidth';
const MIN = 180;
const MAX = 420;
const DEFAULT = 232;
const COLLAPSE = 120;

export function mountSeam(root: HTMLElement): void {
  root.innerHTML = `<div class="fx-seam-bar" role="separator" aria-orientation="vertical" aria-label="Resize the side panel" tabindex="0" aria-valuemin="${MIN}" aria-valuemax="${MAX}" title="Drag to resize, double-click to reset"></div><button class="fx-seam-tab" type="button">${icon('chevron-left', 14)}</button>`;
  const doc = document.documentElement;
  const bar = qs(root, '.fx-seam-bar');
  const tab = qs(root, '.fx-seam-tab');
  let width = DEFAULT;

  const paint = (to: number): void => {
    width = Math.round(Math.max(MIN, Math.min(MAX, to)));
    const px = `${width}px`;
    if (doc.style.getPropertyValue('--sidebar-w') !== px) doc.style.setProperty('--sidebar-w', px);
    bar.setAttribute('aria-valuenow', String(width));
  };
  const save = (): void => storage.set(WIDTH_KEY, String(width));
  const label = (): void => {
    const folded = doc.dataset.rail === '1';
    tab.title = folded ? 'Show the side panel' : 'Fold the side panel to icons';
    tab.setAttribute('aria-label', tab.title);
    tab.setAttribute('aria-expanded', String(!folded));
  };
  const fold = (on: boolean): void => {
    if (on) doc.dataset.rail = '1';
    else doc.removeAttribute('data-rail');
    storage.set(RAIL_KEY, on ? '1' : '0');
    label();
  };

  paint(parseFloat(storage.get(WIDTH_KEY) ?? '') || DEFAULT);
  label();
  tab.addEventListener('click', () => fold(doc.dataset.rail !== '1'));
  bar.addEventListener('dblclick', () => {
    paint(DEFAULT);
    save();
  });
  bar.addEventListener('keydown', (ev) => {
    const step = ev.shiftKey ? 32 : 8;
    const to = ev.key === 'ArrowRight' ? width + step : ev.key === 'ArrowLeft' ? width - step : ev.key === 'Home' ? MIN : ev.key === 'End' ? MAX : ev.key === 'Enter' ? DEFAULT : NaN;
    if (Number.isNaN(to)) return;
    ev.preventDefault();
    paint(to);
    save();
  });
  bar.addEventListener('pointerdown', (ev) => {
    if (ev.button !== 0) return;
    ev.preventDefault();
    bar.setPointerCapture(ev.pointerId);
    const x0 = ev.clientX;
    const start = width;
    doc.classList.add('is-seam-drag');
    const end = (): void => {
      doc.classList.remove('is-seam-drag');
      bar.removeEventListener('pointermove', move);
      bar.removeEventListener('pointerup', end);
      bar.removeEventListener('pointercancel', end);
      save();
    };
    const move = (e: PointerEvent): void => {
      const raw = start + e.clientX - x0;
      if (raw < COLLAPSE) {
        paint(start);
        end();
        fold(true);
        return;
      }
      paint(raw);
    };
    bar.addEventListener('pointermove', move);
    bar.addEventListener('pointerup', end);
    bar.addEventListener('pointercancel', end);
  });
}
