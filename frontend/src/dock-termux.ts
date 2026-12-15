import type { DockAppTab } from './dock/adapter';
import { esc, setText } from './shell/dom';
import { termuxAllow, termuxCheck, termuxRun } from './shell/android';

const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7 10l3 2-3 2M12 15h5"/></svg>';

export function termuxTab(): DockAppTab {
  return {
    id: 'termux',
    label: 'Termux agents',
    icon: ICON,
    mount(host) {
      host.innerHTML = `<div class="fx-termux"><p class="fx-dock-note" data-t="say" aria-live="polite">Asking Termux which agents it has.</p><ol class="fx-termux-steps" hidden></ol><div class="fx-termux-agents"></div><div class="fx-termux-foot"><button class="btn sm" type="button" data-t="allow" hidden>Allow</button><button class="btn sm" type="button" data-t="check">Check Again</button></div></div>`;
      const say = host.querySelector<HTMLElement>('[data-t="say"]')!;
      const steps = host.querySelector<HTMLOListElement>('.fx-termux-steps')!;
      const agents = host.querySelector<HTMLElement>('.fx-termux-agents')!;
      const allow = host.querySelector<HTMLButtonElement>('[data-t="allow"]')!;
      const check = async (): Promise<void> => {
        setText(say, 'Asking Termux which agents it has.');
        const st = await termuxCheck();
        allow.hidden = !st.installed || st.permitted;
        steps.hidden = !st.steps.length;
        steps.innerHTML = st.steps.map((s) => `<li>${esc(s)}</li>`).join('');
        agents.innerHTML = st.agents.map((a) => `<button class="btn sm" type="button" data-agent="${esc(a.id)}">Start ${esc(a.label)}</button>`).join('');
        if (!st.installed) setText(say, 'Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. Install Termux from F-Droid or GitHub, then check again.');
        else if (!st.answered) setText(say, st.note || 'Termux did not answer. Two steps let form.ext start agents in it:');
        else if (!st.agents.length) setText(say, 'Termux has none of Claude Code, Codex, OpenCode or Grok Build yet. Install one in Termux, then check again.');
        else setText(say, 'Each agent starts in a new Termux session and asks you to sign in the first time.');
      };
      agents.addEventListener('click', (ev) => {
        const b = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-agent]');
        if (b) void termuxRun(b.dataset.agent!).then((ok) => { if (!ok) setText(say, `${b.textContent?.replace('Start ', '')} could not be started in Termux.`); });
      });
      allow.addEventListener('click', () => void termuxAllow().then(() => check()));
      host.querySelector('[data-t="check"]')!.addEventListener('click', () => void check());
      void check();
    },
  };
}
