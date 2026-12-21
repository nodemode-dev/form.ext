import { qs as q, setText } from './dom';
import { icon as ui } from './icons';

const MENU_PAD = 4;
const SEARCH_FROM = 15;
const SIZED_BY = /^(pf-in|select|ft-dock-.+)$/;
const ELIGIBLE = 'select:not(.fx-dd-native):not([multiple]):not([size]):not([data-native])';

function el<T extends HTMLElement = HTMLElement>(html: string): T {
  const t = document.createElement('template');
  t.innerHTML = html;
  return t.content.firstElementChild as T;
}

class SelectList {
  private readonly pop = el('<div class="fx-dd-pop" role="listbox" hidden><input class="fx-dd-search" type="search" placeholder="Search" aria-label="Search" spellcheck="false" autocomplete="off"><div class="fx-dd-list" role="none"></div></div>');
  private readonly list = q(this.pop, '.fx-dd-list');
  private readonly search = q<HTMLInputElement>(this.pop, '.fx-dd-search');
  private select: HTMLSelectElement | null = null;
  private btn: HTMLButtonElement | null = null;
  private picked = 0;

  constructor() {
    document.body.append(this.pop);
    this.search.addEventListener('input', () => this.fill());
    this.pop.addEventListener('keydown', (e) => this.key(e));
    document.addEventListener('pointerdown', (e) => { if (this.btn && !this.pop.contains(e.target as Node) && !this.btn.contains(e.target as Node)) this.close(); }, true);
    window.addEventListener('resize', () => this.close());
  }

  toggle(select: HTMLSelectElement, btn: HTMLButtonElement): void {
    const same = this.select === select;
    this.close();
    if (!same) this.open(select, btn);
  }

  close(refocus = false): void {
    const btn = this.btn;
    if (!btn) return;
    this.select = this.btn = null;
    this.pop.hidden = true;
    btn.setAttribute('aria-expanded', 'false');
    if (refocus && btn.isConnected) btn.focus();
  }

  private open(select: HTMLSelectElement, btn: HTMLButtonElement): void {
    this.select = select;
    this.btn = btn;
    this.search.value = '';
    this.search.hidden = select.options.length < SEARCH_FROM;
    this.pop.style.visibility = 'hidden';
    this.fill();
    this.pop.hidden = false;
    const r = btn.getBoundingClientRect(), room = window.innerHeight - MENU_PAD;
    this.pop.style.minWidth = `${Math.round(r.width)}px`;
    const h = this.pop.offsetHeight, below = r.bottom + MENU_PAD, above = r.top - MENU_PAD - h;
    this.pop.style.left = `${Math.round(Math.max(MENU_PAD, Math.min(r.left, window.innerWidth - this.pop.offsetWidth - MENU_PAD)))}px`;
    this.pop.style.top = `${Math.round(below + h <= room ? below : above >= MENU_PAD ? above : Math.max(MENU_PAD, room - h))}px`;
    this.pop.style.visibility = '';
    btn.setAttribute('aria-expanded', 'true');
    const chosen = this.rows()[this.picked];
    (this.search.hidden ? chosen ?? btn : this.search).focus({ preventScroll: true });
    chosen?.scrollIntoView({ block: 'nearest' });
  }

  private rows(): HTMLButtonElement[] { return Array.from(this.list.querySelectorAll<HTMLButtonElement>('.fx-dd-item:not(:disabled)')); }

  private mark(at: number): void {
    this.picked = at;
    this.rows().forEach((n, i) => n.classList.toggle('is-picked', i === at));
  }

  private fill(): void {
    const select = this.select;
    if (!select) return;
    const word = this.search.value.trim().toLowerCase();
    this.list.replaceChildren();
    for (const node of Array.from(select.children)) {
      const group = node instanceof HTMLOptGroupElement ? node : null;
      const shown = (group ? Array.from(group.children) : [node]).filter((o): o is HTMLOptionElement => o instanceof HTMLOptionElement && !o.hidden && (!word || (o.textContent ?? '').toLowerCase().includes(word)));
      if (shown.length && group && !word) {
        const head = el('<div class="fx-dd-head"></div>');
        setText(head, group.label);
        this.list.appendChild(head);
      }
      for (const o of shown) {
        const row = el<HTMLButtonElement>(`<button class="fx-dd-item" type="button" role="option"><span></span>${ui('check', 14)}</button>`);
        setText(q(row, 'span'), o.textContent ?? '');
        row.disabled = o.disabled;
        row.classList.toggle('is-chosen', o.selected);
        row.setAttribute('aria-selected', String(o.selected));
        row.addEventListener('click', () => {
          this.close(true);
          if (select.value === o.value) return;
          select.value = o.value;
          select.dispatchEvent(new Event('change', { bubbles: true }));
        });
        row.addEventListener('pointerenter', () => this.mark(this.rows().indexOf(row)));
        this.list.appendChild(row);
      }
    }
    this.mark(word ? 0 : Math.max(0, this.rows().findIndex((n) => n.classList.contains('is-chosen'))));
  }

  private key(e: KeyboardEvent): void {
    const rows = this.rows(), step = e.key === 'ArrowDown' ? 1 : e.key === 'ArrowUp' ? -1 : 0;
    e.stopPropagation();
    if (e.key === 'Escape' || e.key === 'Tab') { e.preventDefault(); this.close(true); return; }
    if (e.key === 'Enter') { e.preventDefault(); rows[this.picked]?.click(); return; }
    if (!step || !rows.length) return;
    e.preventDefault();
    this.mark((this.picked + step + rows.length) % rows.length);
    if (this.search.hidden) rows[this.picked].focus({ preventScroll: true });
    rows[this.picked].scrollIntoView({ block: 'nearest' });
  }
}

let shared: SelectList | null = null;

function enhanceSelect(select: HTMLSelectElement): void {
  const btn = el<HTMLButtonElement>(`<button class="fx-dd-btn" type="button" aria-haspopup="listbox" aria-expanded="false"><span class="fx-dd-label"></span>${ui('chevron-down', 14)}</button>`);
  const text = q(btn, '.fx-dd-label');
  const name = select.getAttribute('aria-label') ?? (select.labels?.[0]?.htmlFor ? select.labels[0].textContent : select.labels?.[0]?.querySelector('span')?.textContent) ?? '';
  const label = (): void => {
    const chosen = select.selectedOptions[0]?.textContent ?? '';
    setText(text, chosen);
    btn.setAttribute('aria-label', name ? `${name}: ${chosen}` : chosen);
    if (btn.disabled !== select.disabled) btn.disabled = select.disabled;
    if (btn.hidden !== select.hidden) btn.hidden = select.hidden;
  };
  for (const c of Array.from(select.classList)) if (SIZED_BY.test(c)) btn.classList.add(c);
  btn.title = select.title;
  select.classList.add('fx-dd-native');
  select.tabIndex = -1;
  select.after(btn);
  for (const prop of ['value', 'selectedIndex'] as const) {
    const own = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, prop) as PropertyDescriptor;
    Object.defineProperty(select, prop, { configurable: true, get: () => own.get?.call(select), set: (v) => { own.set?.call(select, v); label(); } });
  }
  new MutationObserver(label).observe(select, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['disabled', 'hidden', 'selected'] });
  select.addEventListener('change', label);
  select.addEventListener('focus', () => btn.focus());
  btn.addEventListener('click', () => shared?.toggle(select, btn));
  btn.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); btn.click(); } });
  label();
}

export function enhanceAllSelects(root: HTMLElement = document.body): void {
  shared ??= new SelectList();
  const pick = (n: ParentNode): void => n.querySelectorAll<HTMLSelectElement>(ELIGIBLE).forEach(enhanceSelect);
  pick(root);
  new MutationObserver((records) => {
    for (const r of records) for (const node of Array.from(r.addedNodes)) {
      if (!(node instanceof HTMLElement)) continue;
      if (node.matches(ELIGIBLE)) enhanceSelect(node as HTMLSelectElement);
      else pick(node);
    }
  }).observe(root, { childList: true, subtree: true });
}
