import { get, run } from './commands';
import { esc, isMac, keyLabel } from './dom';
import { APP_MENU, MENUS, SEP, SYSTEM_ITEMS } from './menus';

const MENU_SHARE = 0.75, MENU_PAD = 4;
const menuCap = (top: number): number => Math.max(0, Math.min(Math.floor(window.innerHeight * MENU_SHARE), Math.floor(window.innerHeight - top - MENU_PAD)));

export function mountMenubar(bar: HTMLElement, blocked: () => boolean): void {
  const all = [APP_MENU, ...MENUS];
  bar.innerHTML = all.map((m) => `<button type="button" aria-haspopup="menu" aria-expanded="false" data-menu="${esc(m.label)}">${esc(m.label)}</button>`).join('');
  const pop = document.createElement('div');
  pop.className = 'fx-menu';
  pop.setAttribute('role', 'menu');
  pop.hidden = true;
  pop.innerHTML = '<div class="fx-menu-list" role="none"></div><div class="fx-menu-more" aria-hidden="true"><svg viewBox="0 0 12 8"><path d="M1.5 1.5 6 6l4.5-4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>';
  const list = pop.firstElementChild as HTMLElement;
  const more = pop.lastElementChild as HTMLElement;
  document.body.append(pop);
  let openBtn: HTMLElement | null = null;
  let returnTo: HTMLElement | null = null;
  let altLone = false;
  let typed = '';
  let typedAt = 0;

  function close(): void {
    pop.hidden = true;
    openBtn?.setAttribute('aria-expanded', 'false');
    openBtn = null;
  }

  function showMore(instant = false): void {
    const rest = !pop.hidden && list.scrollHeight - list.clientHeight - list.scrollTop > 1;
    if (instant) pop.classList.add('no-fade');
    pop.classList.toggle('has-more', rest);
    if (instant) {
      void getComputedStyle(more).opacity;
      pop.classList.remove('no-fade');
    }
  }

  function entry(id: string): string {
    if (id === SEP) return '<div class="fx-menu-sep" role="separator"></div>';
    const sys = SYSTEM_ITEMS[id];
    const cmd = get(id);
    const label = sys ? sys.label : cmd?.title;
    if (!label) return '';
    const keys = sys ? sys.keys : cmd?.keys;
    return `<button type="button" role="menuitem" data-id="${esc(id)}"><span>${esc(label)}</span>${keys ? `<kbd>${esc(keyLabel(keys).join(isMac ? '' : '+'))}</kbd>` : ''}</button>`;
  }

  function open(btn: HTMLElement): void {
    const def = all.find((m) => m.label === btn.dataset.menu);
    if (!def) return;
    close();
    list.innerHTML = def.items.map(entry).join('');
    const r = btn.getBoundingClientRect();
    const top = r.bottom + MENU_PAD;
    pop.style.visibility = 'hidden';
    pop.style.left = `${r.left}px`;
    pop.style.top = `${top}px`;
    pop.style.maxHeight = `${menuCap(top)}px`;
    pop.hidden = false;
    list.scrollTop = 0;
    pop.style.left = `${Math.round(Math.max(MENU_PAD, Math.min(r.left, window.innerWidth - pop.offsetWidth - MENU_PAD)))}px`;
    showMore(true);
    pop.style.visibility = '';
    btn.setAttribute('aria-expanded', 'true');
    openBtn = btn;
  }

  bar.addEventListener('pointerdown', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLElement>('button[data-menu]');
    if (!btn || ev.button !== 0) return;
    ev.preventDefault();
    if (openBtn === btn) close();
    else open(btn);
  });
  bar.addEventListener('mousedown', (ev) => ev.preventDefault());
  bar.addEventListener('pointerover', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLElement>('button[data-menu]');
    if (btn && openBtn && openBtn !== btn) open(btn);
  });
  pop.addEventListener('click', (ev) => {
    const item = (ev.target as HTMLElement).closest<HTMLElement>('button[data-id]');
    if (!item) return;
    const id = item.dataset.id!;
    close();
    const sys = SYSTEM_ITEMS[id];
    if (sys) document.execCommand(sys.exec);
    else void run(id);
  });
  pop.addEventListener('mousedown', (ev) => ev.preventDefault());
  list.addEventListener('scroll', () => showMore(), { passive: true });
  document.addEventListener('pointerdown', (ev) => {
    if (!openBtn) return;
    const t = ev.target as HTMLElement;
    if (!pop.contains(t) && !bar.contains(t)) close();
  });
  document.addEventListener('keydown', key, true);
  document.addEventListener('keyup', altUp, true);
  document.addEventListener('pointerdown', () => { altLone = false; }, true);
  window.addEventListener('blur', () => {
    altLone = false;
    mnemonics(false);
    close();
  });
  window.addEventListener('resize', close);

  function buttons(): HTMLElement[] {
    return Array.from(bar.querySelectorAll<HTMLElement>('button[data-menu]'));
  }

  function mnemonics(on: boolean): void {
    document.documentElement.classList.toggle('is-menu-mnemonics', on);
  }

  function openByKey(btn: HTMLElement): void {
    const from = document.activeElement;
    if (!openBtn && from instanceof HTMLElement && !bar.contains(from)) returnTo = from;
    open(btn);
    list.querySelector<HTMLElement>('button[data-id]')?.focus();
  }

  function leave(): void {
    const back = returnTo;
    returnTo = null;
    if (back?.isConnected && back !== document.body) back.focus();
    else (document.activeElement as HTMLElement | null)?.blur();
  }

  function altUp(ev: KeyboardEvent): void {
    if (ev.key !== 'Alt') return;
    mnemonics(false);
    if (!altLone) return;
    altLone = false;
    if (openBtn || blocked() || bar.offsetParent === null) return;
    ev.preventDefault();
    const from = document.activeElement;
    if (from instanceof HTMLElement && !bar.contains(from)) returnTo = from;
    buttons()[0]?.focus();
  }

  function key(ev: KeyboardEvent): void {
    if (isMac || bar.offsetParent === null || (!openBtn && (blocked() || (ev.target as HTMLElement).closest?.('.xterm')))) return;
    const stop = (): void => {
      ev.preventDefault();
      ev.stopPropagation();
    };
    if (ev.key === 'Alt') {
      if (!ev.repeat && !openBtn && !ev.ctrlKey && !ev.metaKey && !ev.shiftKey) {
        altLone = true;
        mnemonics(true);
      }
      return;
    }
    altLone = false;
    if (ev.ctrlKey || ev.metaKey) return;
    const all = buttons();
    const first = (letter: string) => all.find((b) => (b.textContent ?? '').trim().charAt(0).toLowerCase() === letter.toLowerCase());
    if (!openBtn) {
      const at = all.indexOf(document.activeElement as HTMLElement);
      if (at >= 0 && !ev.altKey && !ev.shiftKey) {
        const to = ev.key === 'ArrowRight' ? at + 1 : ev.key === 'ArrowLeft' ? at - 1 : ev.key === 'Home' ? 0 : ev.key === 'End' ? all.length - 1 : null;
        if (to !== null) {
          stop();
          all[(to + all.length) % all.length].focus();
        } else if (['ArrowDown', 'ArrowUp', 'Enter', ' '].includes(ev.key)) {
          stop();
          openByKey(all[at]);
        } else if (ev.key === 'Escape') {
          stop();
          leave();
        } else if (/^\S$/.test(ev.key)) {
          const hit = first(ev.key);
          if (hit) {
            stop();
            openByKey(hit);
          }
        }
        return;
      }
      if (ev.key === 'F10' && !ev.altKey && !ev.shiftKey) {
        stop();
        openByKey(all[0]);
        return;
      }
      if (!ev.altKey || ev.shiftKey || !/^Key[A-Z]$/.test(ev.code)) return;
      const hit = first(ev.code.slice(3));
      if (!hit) return;
      stop();
      openByKey(hit);
      return;
    }
    if (ev.altKey) return;
    const rows = Array.from(list.querySelectorAll<HTMLElement>('button[data-id]'));
    const at = rows.indexOf(document.activeElement as HTMLElement);
    const here = all.indexOf(openBtn);
    const go = (i: number): void => rows[(i + rows.length) % rows.length]?.focus();
    stop();
    if (ev.key === 'ArrowDown') go(at + 1);
    else if (ev.key === 'ArrowUp') go(at < 0 ? -1 : at - 1);
    else if (ev.key === 'Home') go(0);
    else if (ev.key === 'End') go(-1);
    else if (ev.key === 'ArrowRight') openByKey(all[(here + 1) % all.length]);
    else if (ev.key === 'ArrowLeft') openByKey(all[(here + all.length - 1) % all.length]);
    else if ((ev.key === 'Enter' || ev.key === ' ') && at >= 0) {
      const row = rows[at];
      leave();
      row.click();
    } else if (ev.key === 'Escape' || ev.key === 'Tab') {
      close();
      leave();
    } else if (/^\S$/.test(ev.key)) {
      const now = performance.now();
      typed = now - typedAt < 700 ? typed + ev.key.toLowerCase() : ev.key.toLowerCase();
      typedAt = now;
      const from = typed.length === 1 ? at + 1 : Math.max(0, at);
      for (let k = 0; k < rows.length; k++) {
        const row = rows[(from + k) % rows.length];
        if ((row.querySelector('span')?.textContent ?? '').toLowerCase().startsWith(typed)) {
          row.focus();
          break;
        }
      }
    }
  }
}
