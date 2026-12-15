import { api, errorMessage } from './api';
import { list, run } from './commands';
import { esc, qs, setText } from './dom';
import { notify } from './toast';

export interface Provider { id: string; kind: 'preset' | 'custom'; name: string; base_url: string; model: string; key_ref: string }
interface KeyView { id: string; present: boolean; last4: string | null; kept: string | null }
interface Preset { id: string; name: string; base_url: string; local: boolean }
interface View { providers: { active: string; list: Provider[] }; assistant: { enabled: boolean }; keys: KeyView[]; presets: Preset[] }
interface Step { session: string; text: string; calls: Array<{ id: string; name: string }>; provider: string; model: string }

const STEPS = 12;
const LEFT_OUT = new Set(['assistant.toggle', 'demo.studio', 'demo.leave']);
let last: View | null = null;
const listeners = new Set<() => void>();

const setValue = (el: HTMLInputElement | HTMLSelectElement, v: string): void => {
  if (el.value !== v && document.activeElement !== el) el.value = v;
};

export async function readProviders(): Promise<View> {
  last = await api.get<View>('/api/providers');
  for (const fn of listeners) fn();
  return last;
}

async function save(body: Record<string, unknown>): Promise<View> {
  last = await api.put<View>('/api/providers', body);
  for (const fn of listeners) fn();
  return last;
}

export const assistantOn = (): boolean => !!last?.assistant.enabled;

export class ProvidersGroup {
  readonly el: HTMLElement;
  private readonly active: HTMLSelectElement;
  private readonly base: HTMLInputElement;
  private readonly model: HTMLInputElement;
  private readonly models: HTMLDataListElement;
  private readonly name: HTMLInputElement;
  private readonly nameRow: HTMLElement;
  private readonly key: HTMLInputElement;
  private readonly keyNote: HTMLElement;
  private readonly assistant: HTMLInputElement;
  private readonly remove: HTMLButtonElement;
  private view: View | null = null;

  constructor(host: HTMLElement) {
    this.el = host;
    host.innerHTML = `<label class="pf-row pf-tg"><span>Assistant</span><input type="checkbox" data-pv="assistant" /><span class="pf-sw"><i></i></span></label>
      <p class="pf-note">The assistant answers in its own panel (View, Assistant) and acts only through form.ext's own commands, the ones in the menus. It is off until you turn it on here.</p>
      <div class="pf-row"><label for="pv-active">Provider</label><span class="pf-pv-ctl"><select class="pf-in" id="pv-active" data-pv="active"></select><button class="btn sm" type="button" data-act="add">Add Custom</button></span></div>
      <div class="pf-row" data-row="name"><label for="pv-name">Name</label><input class="pf-in" id="pv-name" type="text" spellcheck="false" autocomplete="off" data-pv="name" /></div>
      <div class="pf-row"><label for="pv-base">Address</label><input class="pf-in" id="pv-base" type="text" spellcheck="false" autocomplete="off" data-pv="base" /></div>
      <div class="pf-row"><label for="pv-model">Model</label><span class="pf-pv-ctl"><input class="pf-in" id="pv-model" type="text" spellcheck="false" autocomplete="off" list="pv-models" data-pv="model" /><datalist id="pv-models"></datalist><button class="btn sm" type="button" data-act="models">List Models</button></span></div>
      <div class="pf-row"><label for="pv-key">Key</label><span class="pf-pv-ctl"><input class="pf-in" id="pv-key" type="password" spellcheck="false" autocomplete="off" data-pv="key" /><button class="btn sm" type="button" data-act="key">Save Key</button><button class="btn sm" type="button" data-act="clear">Clear</button></span></div>
      <p class="pf-note" data-note="key">&nbsp;</p>
      <div class="pf-row"><span></span><button class="btn sm" type="button" data-act="remove">Remove This Provider</button></div>`;
    this.active = qs<HTMLSelectElement>(host, '[data-pv="active"]');
    this.base = qs<HTMLInputElement>(host, '[data-pv="base"]');
    this.model = qs<HTMLInputElement>(host, '[data-pv="model"]');
    this.models = qs<HTMLDataListElement>(host, 'datalist');
    this.name = qs<HTMLInputElement>(host, '[data-pv="name"]');
    this.nameRow = qs(host, '[data-row="name"]');
    this.key = qs<HTMLInputElement>(host, '[data-pv="key"]');
    this.keyNote = qs(host, '[data-note="key"]');
    this.assistant = qs<HTMLInputElement>(host, '[data-pv="assistant"]');
    this.remove = qs<HTMLButtonElement>(host, '[data-act="remove"]');
    this.active.addEventListener('change', () => void this.change({ active: this.active.value }));
    this.base.addEventListener('change', () => void this.edit({ base_url: this.base.value.trim() }));
    this.model.addEventListener('change', () => void this.edit({ model: this.model.value.trim() }));
    this.name.addEventListener('change', () => void this.edit({ name: this.name.value.trim() }));
    this.assistant.addEventListener('change', () => void this.run(() => save({ assistant: { enabled: this.assistant.checked } })));
    host.addEventListener('click', (ev) => {
      const b = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
      if (!b) return;
      const act = b.dataset.act;
      if (act === 'add') void this.add();
      if (act === 'models') void this.listModels();
      if (act === 'key') void this.setKey(this.key.value);
      if (act === 'clear') void this.setKey('');
      if (act === 'remove') void this.drop();
    });
  }

  async load(): Promise<void> {
    await this.run(() => readProviders());
  }

  private current(): Provider | undefined {
    return this.view?.providers.list.find((p) => p.id === this.view?.providers.active);
  }

  private paint(v: View): void {
    this.view = v;
    const ids = v.providers.list.map((p) => `${p.id}=${p.name}`).join('|');
    if (this.active.dataset.ids !== ids) {
      this.active.dataset.ids = ids;
      this.active.innerHTML = v.providers.list.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
    }
    setValue(this.active, v.providers.active);
    if (this.assistant.checked !== v.assistant.enabled) this.assistant.checked = v.assistant.enabled;
    const p = this.current();
    if (!p) return;
    const local = p.kind === 'custom' || !!v.presets.find((x) => x.id === p.id)?.local;
    setValue(this.base, p.base_url);
    this.base.readOnly = !local;
    this.base.classList.toggle('ro', !local);
    setValue(this.model, p.model);
    setValue(this.name, p.name);
    this.nameRow.hidden = p.kind !== 'custom';
    this.remove.hidden = p.kind !== 'custom';
    const k = v.keys.find((x) => x.id === p.id);
    setText(this.keyNote, k?.present ? `A key is stored${k.last4 ? `, ending ${k.last4}` : ''}${k.kept === 'file' ? " in form.ext's encrypted keys file: this device has no keychain" : ' in the system keychain'}. It is sent only to ${p.base_url || 'this provider'}.` : local ? 'A server on your own computer or network usually needs no key.' : "No key stored. It is kept in the system keychain, or in form.ext's encrypted keys file where there is none, never in a project file.");
  }

  private async run(step: () => Promise<View>): Promise<void> {
    try {
      this.paint(await step());
    } catch (e) {
      notify(errorMessage(e), 'error');
      if (last) this.paint(last);
    }
  }

  private async change(patch: Record<string, unknown>): Promise<void> {
    const v = this.view;
    if (!v) return;
    await this.run(() => save({ providers: { ...v.providers, ...patch } }));
  }

  private async edit(patch: Partial<Provider>): Promise<void> {
    const v = this.view;
    const p = this.current();
    if (!v || !p) return;
    await this.change({ list: v.providers.list.map((x) => (x.id === p.id ? { ...x, ...patch } : x)) });
  }

  private async add(): Promise<void> {
    const v = this.view;
    if (!v) return;
    let n = 1;
    while (v.providers.list.some((p) => p.id === `custom-${n}`)) n += 1;
    const id = `custom-${n}`;
    await this.change({ active: id, list: [...v.providers.list, { id, kind: 'custom', name: `My provider ${n}`, base_url: '', model: '', key_ref: `provider:${id}` }] });
  }

  private async drop(): Promise<void> {
    const v = this.view;
    const p = this.current();
    if (!v || !p || p.kind !== 'custom') return;
    await api.post('/api/providers/key', { id: p.id, key: '' }).catch(() => undefined);
    await this.change({ active: 'opencode-zen', list: v.providers.list.filter((x) => x.id !== p.id) });
  }

  private async setKey(key: string): Promise<void> {
    const p = this.current();
    if (!p) return;
    await this.run(async () => {
      last = await api.post<View>('/api/providers/key', { id: p.id, key });
      return last;
    });
    this.key.value = '';
  }

  private async listModels(): Promise<void> {
    const p = this.current();
    if (!p) return;
    try {
      const r = await api.get<{ models: Array<{ id: string }> }>(`/api/providers/models?id=${encodeURIComponent(p.id)}`);
      this.models.innerHTML = r.models.map((m) => `<option value="${esc(m.id)}"></option>`).join('');
      notify(r.models.length ? `${p.name} offers ${r.models.length} models; pick one in the Model field` : `${p.name} listed no models`, 'info');
      this.model.focus();
    } catch (e) {
      notify(errorMessage(e), 'error');
    }
  }
}

const toolName = (id: string): string => id.replace(/\./g, '__').replace(/[^A-Za-z0-9_-]/g, '_').slice(0, 64);

function tools(): { names: Map<string, string>; specs: Array<{ name: string; description: string }> } {
  const names = new Map<string, string>();
  const specs: Array<{ name: string; description: string }> = [];
  for (const c of list()) {
    if (LEFT_OUT.has(c.id)) continue;
    const name = toolName(c.id);
    if (names.has(name)) continue;
    names.set(name, c.id);
    specs.push({ name, description: `${c.title} (form.ext command ${c.id})` });
  }
  return { names, specs };
}

export class AssistantPanel {
  private readonly box: HTMLElement;
  private readonly log: HTMLElement;
  private readonly input: HTMLTextAreaElement;
  private readonly ask: HTMLButtonElement;
  private readonly off: HTMLElement;
  private busy = false;

  constructor(box: HTMLElement, openPrefs: () => void) {
    this.box = box;
    this.log = qs(box, '.fx-assist-log');
    this.input = qs<HTMLTextAreaElement>(box, 'textarea');
    this.ask = qs<HTMLButtonElement>(box, '[data-act="ask"]');
    this.off = qs(box, '.fx-assist-off');
    qs(box, '[data-act="prefs"]').addEventListener('click', openPrefs);
    qs(box, '[data-act="close"]').addEventListener('click', () => this.toggle(false));
    this.ask.addEventListener('click', () => void this.send());
    this.input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        void this.send();
      }
    });
    listeners.add(() => this.sync());
  }

  toggle(want = this.box.hidden): void {
    this.box.hidden = !want;
    if (want) {
      this.sync();
      void readProviders().catch(() => undefined);
      this.input.focus();
    }
  }

  private sync(): void {
    const on = assistantOn();
    this.off.hidden = on;
    this.ask.disabled = !on || this.busy;
    this.input.disabled = !on;
  }

  private line(cls: string, text: string): HTMLElement {
    const row = document.createElement('div');
    row.className = `fx-assist-line ${cls}`;
    row.textContent = text;
    this.log.append(row);
    this.log.scrollTop = this.log.scrollHeight;
    return row;
  }

  private async send(): Promise<void> {
    const question = this.input.value.trim();
    if (!question || this.busy || !assistantOn()) return;
    this.busy = true;
    this.sync();
    this.input.value = '';
    this.line('is-you', question);
    const wait = this.line('is-wait', 'Working...');
    const { names, specs } = tools();
    let ran = 0;
    try {
      let step = await api.post<Step>('/api/assistant', { question, tools: specs });
      for (let i = 0; step.calls.length && i < STEPS; i += 1) {
        const results = [];
        for (const call of step.calls) {
          const id = names.get(call.name);
          if (!id) {
            results.push({ id: call.id, text: `There is no command called ${call.name}.` });
            continue;
          }
          await run(id);
          ran += 1;
          results.push({ id: call.id, text: `Ran ${id}.` });
        }
        step = await api.post<Step>('/api/assistant', { session: step.session, results });
      }
      const used = ran ? ` (${ran} ${ran === 1 ? 'command' : 'commands'})` : '';
      setText(wait, `${step.text || (step.calls.length ? 'Stopped after the most steps one question may take; ask again to go on.' : 'Done.')}${used}`);
      wait.className = 'fx-assist-line is-reply';
      wait.title = `${step.provider}, ${step.model}`;
    } catch (e) {
      setText(wait, errorMessage(e));
      wait.className = 'fx-assist-line is-error';
    } finally {
      this.busy = false;
      this.sync();
    }
  }
}
