import './publish.css';
import { icon, esc, setText, appIcon, productName, storage, chooseProject, codeErrors, errorMessage, ApiError, settleUnsaved } from '../../shell';
import type { PaneDef, ShellContext, ProjectRef } from '../../shell';

interface Key { id: string; name: string; fingerprint: string; encrypted: boolean; public_key: string }
interface Submission {
  folder: string;
  files: string[];
  sha256: string;
  bytes: number;
  package: string;
  url: string;
  url_default: boolean;
  signed_by: string | null;
  prepared_at: number;
  entry: Record<string, unknown>;
  publishers: { id: string; name: string; public_key: string }[];
  stale: boolean;
  warnings?: { message: string }[];
}
interface RegistrySubmission {
  project: string;
  id: string;
  version: string;
  folder: string;
  files: string[];
  left_out?: string[];
  can_add?: string[];
  include?: string[];
  made: string[];
  in_project?: boolean;
  in_trash?: string | null;
  screenshot: string | null;
  screenshot_slot: string;
  checks: { by: 'registry' | 'formext'; tool: string; ok: boolean; report: string; note: string };
  update: boolean;
  published_version: string | null;
  commands: { say: string; run: string }[];
  prepared_at: number;
}
interface Status {
  registry: { submission: RegistrySubmission | null; linked?: boolean; missing?: string[]; folder: string; checkout: string; managed?: boolean; repo: string };
  project: string;
  manifest: Record<string, unknown>;
  default_url: string;
  keys: Key[];
  publisher: string;
  submission: Submission | null;
  submissions_dir: string;
}
interface Need { what: string; say: string; how: string }
interface Readiness { ready: boolean; git: boolean; gh: boolean; signed_in: boolean; login: string | null; needs: Need[]; repo: string }
interface PullRequest { ok: boolean; state: string; url?: string; branch?: string; title?: string; message?: string; next?: string }
interface PrView { kind: 'info' | 'success' | 'warning' | 'error'; text: string; needs: Need[]; url: string }
interface Sent { method: string; opened?: string; note?: string | null; cli_error?: string | null; installed?: { name?: string; version?: string } | null }

const NO_SIGN = '';
const HAS_CHECKOUT = 'A local clone of nodemode-dev/form.ext-registry. With one, Submit runs its tools/check.py, the checks CI runs; without one, form.ext\'s own Check.';
const MANAGED_CHECKOUT = 'form.ext keeps its own copy of nodemode-dev/form.ext-registry and fetches it at each submit, so this can stay empty. Fill it in only to use your own clone; Submit then runs that clone\'s tools/check.py.';
const NO_ENGINE: Readiness = { ready: false, git: false, gh: false, signed_in: false, login: null, needs: [{ what: 'engine', say: 'Opening a pull request needs the form.ext engine on this computer.', how: '' }], repo: 'nodemode-dev/form.ext-registry' };
const PLAIN: Record<string, string> = {
  document: 'read and change the open document',
  apps: 'open, quit and control other Form apps',
  'files-read': 'open files you choose',
  'files-write': 'save files where you choose',
  network: 'reach the internet',
  models: 'use local models',
  'native-code': 'run native code',
  'fcite.addon': 'use the Form apps it names on this computer',
};

function sizeText(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1048576).toFixed(1)} MB`;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  el.innerHTML = `
    <div class="pane-fill publish-pane">
      <header class="pane-head">
        <span class="publish-mark">${icon('publish', 18)}</span>
        <div class="publish-title">
          <h1>Publish</h1>
          <div class="sub publish-sub">&nbsp;</div>
        </div>
        <div class="actions">
          <button class="btn primary publish-prepare" type="button" disabled>${icon('package')}<span>Prepare Submission</span></button>
        </div>
      </header>
      <div class="pane-body publish-body">
        <div class="empty publish-none hidden">${icon('folder')}<h3>No project open</h3><p>Open a project to make its entry for the extension index and a submission folder for formai.tools.</p><div class="btn-group"><button class="btn publish-choose" type="button">${icon('folder-open')}<span>Open Project</span></button></div></div>
        <div class="publish-main">
          <div class="notice publish-status info" role="status"><span class="publish-status-icon">${icon('info')}</span><span class="publish-status-text">&nbsp;</span></div>
          <section class="section">
            <div class="section-title">Index entry</div>
            <div class="publish-form">
              <div class="field publish-url-field">
                <label for="publish-url">Package address</label>
                <input id="publish-url" class="input code publish-url" type="url" spellcheck="false" autocomplete="off" placeholder="https://" />
                <span class="hint">Where formai.tools will serve the package. It must start with https://; leave it empty for the site's usual address.</span>
              </div>
              <div class="field publish-key-field">
                <label for="publish-key">Sign with</label>
                <select id="publish-key" class="select publish-key"><option value="">Do not sign</option></select>
                <span class="hint publish-key-hint">&nbsp;</span>
              </div>
            </div>
          </section>
          <section class="section">
            <div class="section-title">Submission folder</div>
            <div class="card publish-card">
              <div class="publish-head-row">
                <span class="publish-app-icon">${appIcon('formportal', true)}</span>
                <div class="publish-app-text"><div class="publish-name">&nbsp;</div><div class="publish-meta">&nbsp;</div></div>
              </div>
              <dl class="publish-facts">
                <dt>Signature</dt><dd><span class="chip publish-sign-chip">&nbsp;</span></dd>
                <dt>Folder</dt><dd><code class="publish-folder">&nbsp;</code></dd>
                <dt>Files</dt><dd class="publish-files">&nbsp;</dd>
                <dt>SHA-256</dt><dd><code class="publish-sha">&nbsp;</code></dd>
                <dt>Address</dt><dd><code class="publish-addr">&nbsp;</code></dd>
                <dt>May</dt><dd class="publish-perms">&nbsp;</dd>
              </dl>
              <div class="btn-group publish-actions">
                <button class="btn publish-reveal" type="button" disabled>${icon('folder-open')}<span>Open Folder</span></button>
                <button class="btn publish-copy" type="button" disabled>${icon('copy')}<span>Copy Entry</span></button>
                <button class="btn publish-send" type="button" disabled title="Install this package with FormPortal">${icon('hub')}<span>Send to FormPortal</span></button>
              </div>
            </div>
          </section>
          <section class="section">
            <div class="section-title">entry.json</div>
            <pre class="code-block publish-json">&nbsp;</pre>
          </section>
          <section class="section publish-reg">
            <div class="section-title">Submit to Registry</div>
            <p class="publish-reg-lead">Official Form extensions live in form.ext-registry, one folder per extension. Submit writes this project into that layout, and runs the registry's checks on it. Open pull request then sends it for review, or you run the commands yourself; the owners review it, and once merged the registry signs and publishes it.</p>
            <div class="publish-form">
              <div class="field publish-checkout-field">
                <label for="publish-checkout">Registry checkout</label>
                <input id="publish-checkout" class="input code publish-checkout" spellcheck="false" autocomplete="off" placeholder="/path/to/form.ext-registry" />
                <span class="hint publish-checkout-hint">${HAS_CHECKOUT}</span>
              </div>
              <div class="publish-reg-go"><button class="btn primary publish-submit" type="button" disabled>${icon('upload')}<span>Submit to Registry</span></button></div>
            </div>
            <div class="notice publish-reg-status info" role="status"><span class="publish-reg-icon">${icon('info')}</span><span class="publish-reg-text">&nbsp;</span></div>
            <div class="section-title">Open the pull request</div>
            <div class="publish-reg-pr-row">
              <button class="btn primary publish-reg-pr" type="button" disabled>${icon('upload')}<span>Open pull request</span></button>
              <a class="publish-reg-pr-link" href="https://github.com/nodemode-dev/form.ext-registry/pulls" target="_blank" rel="noreferrer" hidden>&nbsp;</a>
            </div>
            <div class="notice publish-reg-pr-status info" role="status"><span class="publish-reg-pr-icon">${icon('info')}</span><span class="publish-reg-pr-text">&nbsp;</span></div>
            <ul class="publish-reg-pr-needs"></ul>
            <dl class="publish-facts publish-reg-facts">
              <dt>Folder</dt><dd><code class="publish-reg-folder">&nbsp;</code></dd>
              <dt>Files</dt><dd class="publish-reg-files">&nbsp;</dd>
              <dt>Left out</dt><dd class="publish-reg-left">&nbsp;</dd>
              <dt>Screenshot</dt><dd class="publish-reg-shot">&nbsp;</dd>
            </dl>
            <div class="btn-group publish-actions">
              <button class="btn publish-reg-reveal" type="button" disabled>${icon('folder-open')}<span>Open Folder</span></button>
              <button class="btn publish-reg-choose" type="button" disabled title="Add files the submission leaves out">${icon('checklist')}<span>Choose Files</span></button>
              <button class="btn publish-reg-copy" type="button" disabled>${icon('copy')}<span>Copy Commands</span></button>
            </div>
            <div class="section-title">Checks</div>
            <pre class="code-block publish-reg-report">&nbsp;</pre>
            <div class="section-title">Or by hand: the commands for the pull request</div>
            <pre class="code-block publish-reg-commands">&nbsp;</pre>
          </section>
        </div>
      </div>
    </div>`;

  const q = <T extends HTMLElement = HTMLElement>(sel: string) => (el.querySelector<T>(sel) ?? document.querySelector<T>(sel))!;
  const sub = q('.publish-sub');
  const prepareBtn = q<HTMLButtonElement>('.publish-prepare');
  const none = q('.publish-none');
  const main = q('.publish-main');
  const status = q('.publish-status');
  const statusIcon = q('.publish-status-icon');
  const statusText = q('.publish-status-text');
  const urlInput = q<HTMLInputElement>('.publish-url');
  const keySelect = q<HTMLSelectElement>('.publish-key');
  const keyHint = q('.publish-key-hint');
  const appIconEl = q('.publish-app-icon');
  const nameEl = q('.publish-name');
  const metaEl = q('.publish-meta');
  const signChip = q('.publish-sign-chip');
  const folderEl = q('.publish-folder');
  const filesEl = q('.publish-files');
  const shaEl = q('.publish-sha');
  const addrEl = q('.publish-addr');
  const permsEl = q('.publish-perms');
  const revealBtn = q<HTMLButtonElement>('.publish-reveal');
  const copyBtn = q<HTMLButtonElement>('.publish-copy');
  const sendBtn = q<HTMLButtonElement>('.publish-send');
  const jsonEl = q('.publish-json');
  const checkoutInput = q<HTMLInputElement>('.publish-checkout');
  const submitBtn = q<HTMLButtonElement>('.publish-submit');
  const regStatus = q('.publish-reg-status');
  const regFolder = q('.publish-reg-folder');
  const regFiles = q('.publish-reg-files');
  const regLeft = q('.publish-reg-left');
  const regShot = q('.publish-reg-shot');
  const regReveal = q<HTMLButtonElement>('.publish-reg-reveal');
  const regChoose = q<HTMLButtonElement>('.publish-reg-choose');
  const regCopy = q<HTMLButtonElement>('.publish-reg-copy');
  const regReport = q('.publish-reg-report');
  const regCommands = q('.publish-reg-commands');
  const checkoutHint = q('.publish-checkout-hint');
  const prBtn = q<HTMLButtonElement>('.publish-reg-pr');
  const prLink = q<HTMLAnchorElement>('.publish-reg-pr-link');
  const prStatus = q('.publish-reg-pr-status');
  const prNeeds = q('.publish-reg-pr-needs');
  let regLevel = '';
  let prLevel = '';
  let needsSig = '';
  let prBusy = false;
  let prReady: Readiness | null = null;
  let prResult: PrView | null = null;

  let state: Status | null = null;
  let busy = false;
  let level = '';
  let iconProduct = 'formportal';
  let keySig = '';

  function setStatus(kind: 'info' | 'success' | 'warning' | 'error', text: string): void {
    if (level !== kind) {
      status.className = `notice publish-status ${kind}`;
      statusIcon.innerHTML = icon(kind === 'success' ? 'success' : kind);
      level = kind;
    }
    setText(statusText, text);
  }

  function urlKey(id: string): string {
    return `formext.publish.url.${id}`;
  }

  function keyKey(id: string): string {
    return `formext.publish.key.${id}`;
  }

  function renderKeys(s: Status): void {
    const sig = JSON.stringify(s.keys.map((k) => [k.id, k.name, k.encrypted]));
    if (sig !== keySig) {
      keySig = sig;
      keySelect.innerHTML = `<option value="${NO_SIGN}">Do not sign</option>${s.keys.map((k) => `<option value="${esc(k.id)}">${esc(k.name)} (${esc(k.id)})${k.encrypted ? ', protected' : ''}</option>`).join('')}`;
    }
    const remembered = storage.get(keyKey(s.project));
    const wanted = remembered !== null ? remembered : s.keys.find((k) => k.id === s.publisher)?.id ?? s.keys[s.keys.length - 1]?.id ?? NO_SIGN;
    keySelect.value = s.keys.some((k) => k.id === wanted) ? wanted : NO_SIGN;
    keySelect.disabled = busy || !s.keys.length;
    const chosen = s.keys.find((k) => k.id === keySelect.value);
    setText(keyHint, !s.keys.length ? 'No publisher key yet: make one in Package to sign. Unsigned script extensions still install.' : chosen ? `Fingerprint ${chosen.fingerprint}. The entry carries the Ed25519 signature and the folder's extensions.json lists the public key.` : 'The entry goes without a signature.');
  }

  function setRegStatus(kind: 'info' | 'success' | 'warning' | 'error', text: string): void {
    if (regLevel !== kind) {
      regStatus.className = `notice publish-reg-status ${kind}`;
      regStatus.firstElementChild!.innerHTML = icon(kind);
      regLevel = kind;
    }
    setText(regStatus.lastElementChild, text);
  }

  function setPrStatus(kind: PrView['kind'], text: string): void {
    if (prLevel !== kind) {
      prStatus.className = `notice publish-reg-pr-status ${kind}`;
      prStatus.firstElementChild!.innerHTML = icon(kind);
      prLevel = kind;
    }
    setText(prStatus.lastElementChild, text);
  }

  function needItem(n: Need): HTMLElement {
    const li = document.createElement('li');
    li.append(n.say);
    if (n.how) {
      li.append(' ');
      if (/^https?:\/\//.test(n.how)) {
        const a = document.createElement('a');
        a.href = n.how;
        a.target = '_blank';
        a.rel = 'noreferrer';
        a.textContent = n.how;
        li.append(a);
      } else {
        const c = document.createElement('code');
        c.textContent = n.how;
        li.append(c);
      }
    }
    return li;
  }

  function setNeeds(needs: Need[]): void {
    const sig = JSON.stringify(needs.map((n) => [n.say, n.how]));
    if (sig === needsSig) return;
    needsSig = sig;
    prNeeds.replaceChildren(...needs.map(needItem));
  }

  function setPrLink(url: string): void {
    if (prLink.hidden !== !url) prLink.hidden = !url;
    if (!url) return;
    if (prLink.getAttribute('href') !== url) prLink.setAttribute('href', url);
    setText(prLink, url);
  }

  function renderPr(): void {
    const ok = !!state && state.project === ctx.project.current()?.id && !!state.registry.submission?.checks?.ok;
    const disabled = busy || prBusy || !ok || !prReady?.ready;
    if (prBtn.disabled !== disabled) prBtn.disabled = disabled;
    if (prBusy) {
      setPrStatus('info', 'Opening the pull request: checking, pushing to your fork. This can take a minute.');
      setNeeds([]);
    } else if (prResult) {
      setPrStatus(prResult.kind, prResult.text);
      setNeeds(prResult.needs);
      setPrLink(prResult.url);
    } else if (!prReady) {
      setPrStatus('info', 'Checking whether this computer can open the pull request...');
      setNeeds([]);
      setPrLink('');
    } else if (prReady.ready && !ok) {
      setPrStatus('info', `This computer is ready (GitHub account ${prReady.login ?? 'signed in'}). Submit to Registry first: the button opens once the checks pass.`);
      setNeeds([]);
      setPrLink('');
    } else if (prReady.ready) {
      setPrStatus('info', `Ready: form.ext will fork ${prReady.repo || 'nodemode-dev/form.ext-registry'} as ${prReady.login ?? 'you'}, push the branch and open the pull request.`);
      setNeeds([]);
      setPrLink('');
    } else {
      setPrStatus('warning', prReady.needs.length ? 'Not ready yet. form.ext still needs:' : 'Not ready yet.');
      setNeeds(prReady.needs);
      setPrLink('');
    }
  }

  async function loadReady(pid: string): Promise<void> {
    try {
      prReady = await ctx.api.get<Readiness>(`/api/publish/${encodeURIComponent(pid)}/registry/pull-request`);
    } catch {
      prReady = NO_ENGINE;
    }
    renderPr();
  }

  async function settled(project: ProjectRef): Promise<boolean> {
    return (await settleUnsaved(project.id, 'The submission is made from the saved files.')) && !busy && ctx.project.current()?.id === project.id;
  }

  async function openPullRequest(): Promise<void> {
    const project = ctx.project.current();
    if (!project || busy || prBusy) return;
    const sb = state && state.project === project.id ? state.registry.submission : null;
    if (!sb?.checks?.ok) {
      prResult = { kind: 'warning', text: 'Submit to Registry first: the pull request opens only when the checks have passed.', needs: [], url: '' };
      renderPr();
      return;
    }
    if (!(await settled(project)) || prBusy) return;
    await load();
    if (busy || prBusy || ctx.project.current()?.id !== project.id) return;
    const repo = state?.registry.repo || 'nodemode-dev/form.ext-registry';
    const goes = `${state?.manifest.id ?? sb.id} ${state?.manifest.version ?? sb.version}`;
    const left = sb.left_out?.length ? sb.left_out.join(', ') : 'nothing';
    const yes = await ctx.dialog.form('Open a public pull request?', `<p>This posts publicly under your GitHub account. form.ext forks ${esc(repo)} into your account, pushes ${esc(goes)} to your fork and opens a pull request on ${esc(repo)}, where anyone can see it.</p><p>${sb.files.length === 1 ? 'This file becomes' : `These ${sb.files.length} files become`} public:</p><div class="publish-dialog-list publish-dialog-files" tabindex="0">${esc(sb.files.join('\n'))}</div><p>Left out: ${esc(left)}</p><span data-ok="Open Pull Request" data-wide></span>`);
    if (!yes) return;
    prBusy = true;
    prResult = null;
    renderPr();
    try {
      const r = await ctx.api.post<PullRequest>(`/api/publish/${encodeURIComponent(project.id)}/registry/pull-request`, { seen: sb.files });
      if (r.ok) {
        const said = r.state === 'updated' ? 'The pull request is updated.' : r.state === 'unchanged' ? 'The open pull request already holds this, so nothing changed.' : 'The pull request is open.';
        prResult = { kind: 'success', text: r.next ? `${said} ${r.next}` : said, needs: [], url: r.url ?? '' };
      } else {
        prResult = { kind: 'info', text: r.message || 'The registry already holds exactly this.', needs: [], url: '' };
      }
    } catch (err) {
      const found = err instanceof ApiError && err.status === 409 ? (err.detail as { needs?: Need[] } | null)?.needs : undefined;
      if (err instanceof ApiError && err.status === 409) prResult = { kind: 'warning', text: `Not opened: ${err.message.replace(/\.$/, '')}.`, needs: Array.isArray(found) ? found : [], url: '' };
      else prResult = { kind: 'error', text: `Not opened: ${errorMessage(err)}`, needs: [], url: '' };
    } finally {
      prBusy = false;
      renderPr();
    }
    if (ctx.project.current()?.id === project.id) await load();
  }

  function renderRegistry(s: Status): void {
    const r = s.registry;
    const managed = !!r.managed;
    if (document.activeElement !== checkoutInput) checkoutInput.value = managed ? '' : r.checkout;
    setText(checkoutHint, managed ? MANAGED_CHECKOUT : HAS_CHECKOUT);
    checkoutInput.disabled = busy;
    submitBtn.disabled = busy;
    const sb = r.submission;
    regReveal.disabled = busy || !sb;
    regCopy.disabled = busy || !sb;
    regChoose.disabled = busy || !sb || !addable(sb).length;
    if (!sb) {
      setText(regFolder, r.folder);
      setText(regFiles, 'package/, the source, package.json when there is one, README.md, LICENSE, CHANGELOG.md');
      setText(regLeft, 'everything else, and always key files and names that start with a dot, such as .env');
      setText(regShot, 'docs/screenshot.png: the extension in its app');
      setText(regReport, 'Submit to see the checks.');
      setText(regCommands, `The git and gh commands that fork ${r.repo}, add the folder and open the pull request appear here.`);
      if (!busy) setRegStatus('info', `Writes extensions/${String(s.manifest.id ?? 'id')}/ in the registry's layout and checks it. Submit pushes nothing; opening the pull request is a separate step below.`);
      return;
    }
    setText(regFolder, sb.folder);
    const where = sb.in_project === false ? 'the submission folder' : 'your project';
    setText(regFiles, sb.files.join(', ') + (sb.made.length ? ` (form.ext wrote ${sb.made.join(', ')} into ${where}: edit them there)` : ''));
    setText(regLeft, !sb.left_out ? 'submit again to see what stays on this computer' : sb.left_out.length ? sb.left_out.join(', ') : 'nothing');
    setText(regShot, sb.screenshot ? sb.screenshot : `missing: add ${sb.screenshot_slot} to ${where}`);
    setText(regReport, `${sb.checks.note}\n\n${sb.checks.report}`.trim());
    setText(regCommands, sb.commands.map((c) => `# ${c.say}\n${c.run}`).join('\n\n'));
    if (busy) return;
    const by = sb.checks.by === 'registry' ? "the registry's tools/check.py" : "form.ext's own Check (no registry checkout set)";
    const what = sb.update ? `an update of ${sb.published_version ?? 'the listed version'} to ${sb.version}` : `${sb.id} ${sb.version}, new in the registry`;
    const kept = sb.in_trash ? ` Your changes in the old submission folder that no longer fit are kept in ${sb.in_trash}.` : '';
    if (sb.checks.ok) setRegStatus('success', `Ready for a pull request: ${what}. Checked with ${by}, which passed.${kept}`);
    else setRegStatus('error', `Not ready: ${by} found problems (below). Fix them in ${where}, then submit again.${kept}`);
  }

  function addable(sb: RegistrySubmission): string[] {
    return [...(sb.include ?? []), ...(sb.can_add ?? [])];
  }

  async function chooseFiles(): Promise<void> {
    const project = ctx.project.current();
    const sb = state && state.project === project?.id ? state.registry.submission : null;
    if (!sb || busy) return;
    const rows = addable(sb).map((name) => `<label class="check"><input type="checkbox" name="include" value="${esc(name)}"${sb.include?.includes(name) ? ' checked' : ''} /><span>${esc(name)}</span></label>`).join('');
    const data = await ctx.dialog.form('Add files to the submission?', `<p>These are in the project and stay on this computer unless you add them. What you add becomes public with the pull request.</p><div class="publish-dialog-list">${rows}</div><span data-ok="Submit to Registry"></span>`);
    if (data) await submitRegistry(data.getAll('include').map(String));
  }

  async function askWhere(r: Status['registry']): Promise<boolean | null> {
    if (!r.linked || !r.missing?.length || r.submission?.in_project === false) return false;
    const data = await ctx.dialog.form('Where should the missing files go?', `<p>The registry needs ${esc(r.missing.join(', '))}, and this project's folder has no such ${r.missing.length === 1 ? 'file' : 'files'}. form.ext writes a first version for you to finish.</p><label class="check"><input type="radio" name="where" value="project" checked /><span>In the folder you opened, with the project</span></label><label class="check"><input type="radio" name="where" value="submission" /><span>Only in form.ext's submission folder</span></label><span data-ok="Submit to Registry"></span>`);
    return data ? data.get('where') === 'project' : null;
  }

  async function submitRegistry(include?: string[]): Promise<void> {
    const project = ctx.project.current();
    if (!project || busy || !(await settled(project))) return;
    const addFiles = state && state.project === project.id ? await askWhere(state.registry) : false;
    if (addFiles === null || busy || ctx.project.current()?.id !== project.id) return;
    const checkout = checkoutInput.value.trim();
    busy = true;
    prResult = null;
    setRegStatus('info', 'Writing the registry folder and running the checks...');
    render();
    try {
      if (state && checkout !== (state.registry.managed ? '' : state.registry.checkout)) await ctx.api.put('/api/settings', { registry: { checkout } });
      const sb = await ctx.api.post<RegistrySubmission>(`/api/publish/${encodeURIComponent(project.id)}/registry`, { include, add_files: addFiles });
      if (state) state = { ...state, registry: { ...state.registry, submission: sb, checkout } };
      busy = false;
      await load();
    } catch (err) {
      busy = false;
      render();
      setRegStatus('error', `Not submitted: ${errorMessage(err)}`);
    }
  }

  function render(): void {
    const project = ctx.project.current();
    renderPr();
    none.classList.toggle('hidden', !!project);
    main.classList.toggle('hidden', !project);
    prepareBtn.disabled = busy || !project || !state;
    if (!project) {
      setText(sub, 'No project open');
      return;
    }
    setText(sub, `${project.name} · ${productName(project.product) || project.product || 'no app'}`);
    const s = state && state.project === project.id ? state : null;
    if (!s) return;
    renderKeys(s);
    renderRegistry(s);
    urlInput.placeholder = s.default_url;
    urlInput.disabled = busy;
    const m = s.manifest;
    const product = String(m.product || 'formportal');
    if (iconProduct !== product) {
      iconProduct = product;
      appIconEl.innerHTML = appIcon(product, true);
    }
    const sb = s.submission;
    setText(nameEl, `${m.name ?? s.project} ${m.version ?? ''}`.trim());
    setText(metaEl, `${productName(product)} · ${m.kind ?? 'no kind'} · ${m.licence ?? 'no licence'} · by ${m.author ?? 'nobody'}`);
    const perms = (Array.isArray(m.permissions) ? m.permissions : []) as string[];
    setText(permsEl, perms.length ? perms.map((p) => PLAIN[p] ?? p).join('; ') : 'nothing beyond its own panel');
    revealBtn.disabled = busy || !sb;
    copyBtn.disabled = busy || !sb;
    sendBtn.disabled = busy || !sb;
    if (!sb) {
      signChip.className = 'chip publish-sign-chip';
      setText(signChip, 'Not prepared');
      setText(folderEl, `${s.submissions_dir}/${m.id}-${m.version}`);
      setText(filesEl, 'package, entry.json, extensions.json, README.md');
      setText(shaEl, 'made when you prepare');
      setText(addrEl, urlInput.value.trim() || s.default_url);
      setText(jsonEl, 'Prepare the submission to see the entry.');
      if (!busy) setStatus('info', 'Prepare builds the package (the same source always gives the same SHA-256), signs it when you choose a key, writes its index entry and puts both with a README in a folder for formai.tools.');
      return;
    }
    signChip.className = `chip publish-sign-chip ${sb.signed_by ? 'success' : ''}`;
    setText(signChip, sb.signed_by ? `Signed by ${sb.signed_by}` : 'Unsigned');
    setText(folderEl, sb.folder);
    setText(filesEl, sb.files.join(', '));
    setText(shaEl, `${sb.sha256} (${sizeText(sb.bytes)})`);
    setText(addrEl, sb.url);
    setText(jsonEl, JSON.stringify(sb.entry, null, 2));
    if (busy) return;
    if (sb.stale) setStatus('warning', 'The project has changed since this submission. Prepare again so the entry matches the package you mean to publish.');
    else setStatus('success', `Ready for formai.tools, prepared ${new Date(sb.prepared_at * 1000).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}. The entry passes extensions.schema.json${sb.signed_by ? ' and its signature verifies' : ''}.`);
  }

  async function load(): Promise<void> {
    const project = ctx.project.current();
    if (!project) {
      state = null;
      render();
      return;
    }
    try {
      const s = await ctx.api.get<Status>(`/api/publish/${encodeURIComponent(project.id)}`);
      if (ctx.project.current()?.id !== project.id) return;
      if (!state || state.project !== s.project) urlInput.value = storage.get(urlKey(s.project)) ?? '';
      state = s;
      render();
      void loadReady(s.project);
    } catch (err) {
      setStatus('error', `Publish could not read the project: ${errorMessage(err)}`);
    }
  }

  async function askPassphrase(kid: string): Promise<string | null> {
    const data = await ctx.dialog.form(`Unlock ${kid}`, `<div class="field"><label for="publish-pass">Passphrase of the key ${esc(kid)}</label><input id="publish-pass" class="input" name="passphrase" type="password" required minlength="8" autocomplete="off" /></div><span data-ok="Sign"></span>`);
    return data ? String(data.get('passphrase') ?? '') : null;
  }

  async function prepare(anyway = false, unlocked = ''): Promise<void> {
    const project = ctx.project.current();
    if (!project || busy) return;
    const url = urlInput.value.trim();
    if (url && !/^https:\/\//.test(url)) {
      setStatus('error', 'The package address must start with https://.');
      urlInput.setAttribute('aria-invalid', 'true');
      urlInput.focus();
      return;
    }
    urlInput.removeAttribute('aria-invalid');
    if (!anyway && !(await settled(project))) return;
    const kid = keySelect.value;
    const key = state?.keys.find((k) => k.id === kid);
    let passphrase = unlocked;
    if (key?.encrypted && !unlocked) {
      const given = await askPassphrase(kid);
      if (given === null) return;
      passphrase = given;
    }
    busy = true;
    setStatus('info', 'Building, checking and writing the submission...');
    render();
    try {
      const sb = await ctx.api.post<Submission>(`/api/publish/${encodeURIComponent(project.id)}`, { url, publisher: kid, sign: !!kid, passphrase, anyway });
      if (state) state = { ...state, submission: sb };
      ctx.notify(`Submission ready: ${sb.folder}`, 'success');
      busy = false;
      await load();
      if (sb.warnings?.length) setStatus('warning', `Ready, with ${sb.warnings.length} warning${sb.warnings.length === 1 ? '' : 's'} from Check: ${sb.warnings.map((w) => w.message).slice(0, 2).join('; ')}`);
    } catch (err) {
      busy = false;
      render();
      const text = errorMessage(err);
      if (err instanceof ApiError && err.status === 422 && /Check found/.test(text)) setStatus('error', text);
      else setStatus('error', `Not prepared: ${text}`);
      const ask = codeErrors(err);
      if (ask && (await ctx.dialog.confirm('Prepare it anyway?', ask, 'Prepare Anyway')) && ctx.project.current()?.id === project.id) await prepare(true, passphrase);
    }
  }

  async function act(fn: () => Promise<void>): Promise<void> {
    if (busy) return;
    busy = true;
    render();
    try {
      await fn();
    } catch (err) {
      ctx.notify(errorMessage(err), 'error');
    } finally {
      busy = false;
      render();
    }
  }

  prepareBtn.addEventListener('click', () => void prepare());
  urlInput.addEventListener('change', () => {
    const p = ctx.project.current();
    if (p) storage.set(urlKey(p.id), urlInput.value.trim());
    urlInput.removeAttribute('aria-invalid');
    if (state && !state.submission) setText(addrEl, urlInput.value.trim() || state.default_url);
  });
  keySelect.addEventListener('change', () => {
    const p = ctx.project.current();
    if (p) storage.set(keyKey(p.id), keySelect.value);
    if (state) renderKeys(state);
  });
  revealBtn.addEventListener('click', () => void act(async () => {
    await ctx.api.post(`/api/publish/${encodeURIComponent(ctx.project.current()!.id)}/reveal`);
  }));
  copyBtn.addEventListener('click', () => void act(async () => {
    await navigator.clipboard.writeText(JSON.stringify(state?.submission?.entry ?? {}, null, 2));
    ctx.notify('The index entry is on the clipboard.', 'success');
  }));
  sendBtn.addEventListener('click', () => void act(async () => {
    const r = await ctx.api.post<Sent>(`/api/publish/${encodeURIComponent(ctx.project.current()!.id)}/send`);
    if (r.method === 'cli') ctx.notify(`FormPortal installed ${r.installed?.name ?? 'the package'}${r.installed?.version ? ` ${r.installed.version}` : ''}.${r.note ? ` ${r.note}` : ''}`, 'success');
    else ctx.notify(`Opened the package with ${r.opened}; FormPortal asks before it installs it.`, 'info');
  }));
  q('.publish-choose').addEventListener('click', () => void chooseProject());
  submitBtn.addEventListener('click', () => void submitRegistry());
  prBtn.addEventListener('click', () => void openPullRequest());
  regReveal.addEventListener('click', () => void act(async () => {
    await ctx.api.post(`/api/publish/${encodeURIComponent(ctx.project.current()!.id)}/registry/reveal`);
  }));
  regChoose.addEventListener('click', () => void chooseFiles());
  regCopy.addEventListener('click', () => void act(async () => {
    await navigator.clipboard.writeText((state?.registry.submission?.commands ?? []).map((c) => c.run).join('\n'));
    ctx.notify('The commands are on the clipboard.', 'success');
  }));

  ctx.commands.register({ id: 'publish.prepare', title: 'Prepare Submission for formai.tools', run: () => { ctx.openPane('publish'); return prepare(); } });
  ctx.commands.register({ id: 'publish.registry', title: 'Submit to Registry', run: () => { ctx.openPane('publish'); return submitRegistry(); } });
  ctx.commands.register({ id: 'publish.pull-request', title: 'Open Registry Pull Request', run: () => { ctx.openPane('publish'); return openPullRequest(); } });

  const offs = [
    ctx.project.onChange((_p: ProjectRef | null) => {
      state = null;
      prResult = null;
      render();
      void load();
    }),
    ctx.events.on('keys.changed', () => void load()),
    ctx.events.on('package.built', (d: { id?: string }) => {
      if (d?.id === ctx.project.current()?.id && !busy) void load();
    }),
    ctx.events.on('package.signed', (d: { id?: string }) => {
      if (d?.id === ctx.project.current()?.id && !busy) void load();
    }),
    ctx.events.on('pane.open', (d: { id?: string }) => {
      if (d?.id === 'publish' && !busy) void load();
    }),
  ];

  render();
  void load();

  return () => {
    for (const off of offs) off();
  };
}

export const pane: PaneDef = {
  id: 'publish',
  title: 'Publish',
  icon: 'publish',
  order: 30,
  group: 'ship',
  view: 'part',
  mount,
};
