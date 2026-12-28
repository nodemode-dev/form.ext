import { emit } from '../../shell/events';
import { now, utf8 } from './bytes';
import { bad, HttpError, notFound } from './errors';
import { filesOf, ID_RE, PLAIN, VERSION_RE } from './kit';
import type { Json } from './kit';
import { keys } from './keys';
import { DEFAULT_URL, packages } from './package';
import { appName, send as portalSend } from './portal';
import { settings } from './settings';
import { registryShelf } from './library';
import { schemaErrors, validateFolder } from './validate';
import * as fs from './vfs';
import { dataDir, folderAt, readJson, workspace, writeJson } from './workspace';
import { crc32, readInfos, writeZip } from './zip';
import packageSchema from '../../../../contract/schema/package.schema.json';
import extensionsSchema from '../../../../contract/schema/extensions.schema.json';

const SITE = 'https://formai.tools/extensions/';
const EXT_PREFIX = 'package.schema.json#/$defs/';

function indexSchema(): Json {
  const index: Json = JSON.parse(JSON.stringify(extensionsSchema));
  index.$defs = index.$defs ?? {};
  for (const [k, v] of Object.entries((packageSchema as Json).$defs ?? {})) index.$defs[`pkg-${k}`] = v;
  const local = (node: unknown): unknown => {
    if (Array.isArray(node)) return node.map(local);
    if (node && typeof node === 'object') {
      let n = node as Json;
      if (typeof n.$ref === 'string' && n.$ref.startsWith(EXT_PREFIX)) n = { ...n, $ref: `#/$defs/pkg-${n.$ref.slice(EXT_PREFIX.length)}` };
      return Object.fromEntries(Object.entries(n).map(([k, v]) => [k, local(v)]));
    }
    return node;
  };
  return local(index);
}

function indexProblems(index: Json): string[] {
  const schema = indexSchema();
  const found = schemaErrors(schema, schema, index).map(([, m]) => (m.startsWith('manifest') ? m.replace('manifest', 'index') : m));
  (index.packages ?? []).forEach((e: Json, i: number) => {
    if (e?.native === true && !('signature' in e)) found.push(`packages[${i}].signature is required for a native package`);
    const sig = e?.signature;
    if (sig && !(index.publishers ?? []).some((p: Json) => p?.id === sig.publisher)) found.push(`packages[${i}] is signed by ${sig.publisher}, which publishers does not list`);
  });
  return found;
}

const submissionsDir = () => dataDir('submissions');

async function pickKey(kid: string): Promise<Json> {
  const listed = await keys.list();
  if (kid) return listed.find((k) => k.id === kid) ?? (await keys.get(kid));
  const preferred = String(settings.value('publisher') || '');
  return listed.find((k) => k.id === preferred) ?? listed[listed.length - 1] ?? null;
}

function readme(e: Json, publishers: Json[], pkg: string): string {
  const perms: string[] = e.permissions ?? [];
  const sig = e.signature;
  const pub = sig ? publishers.find((p) => p.id === sig.publisher) ?? {} : {};
  return [
    `# ${e.name} ${e.version}`,
    '',
    e.description || '',
    '',
    'A Form extension submitted to formai.tools, made with form.ext.',
    '',
    '| Field | Value |',
    '|---|---|',
    `| Id | \`${e.id}\` |`,
    `| App | ${appName(e.product)} (\`${e.product}\`) |`,
    `| Kind | \`${e.kind}\` |`,
    `| Version | ${e.version} |`,
    `| Author | ${e.author} |`,
    `| Licence | ${e.licence} |`,
    `| Extension API | ${e.api ?? 'not stated'} |`,
    `| Minimum app version | ${e.minimum_app ?? 'any'} |`,
    `| Package | \`${pkg}\` |`,
    `| Size | ${e.bytes} bytes |`,
    `| SHA-256 | \`${e.sha256}\` |`,
    `| Address in the index | ${e.url} |`,
    '',
    '## What it may do',
    '',
    ...(perms.length ? perms.map((p) => `- \`${p}\`: ${PLAIN[p] ?? p}`) : ['- Nothing beyond its own panel: it asks for no permission.']),
    '',
    '## Signature',
    '',
    ...(sig
      ? [`Signed with Ed25519 by \`${sig.publisher}\` (${pub.name ?? sig.publisher}). The signature is over the package file's exact bytes.`, '', `Public key (base64): \`${pub.public_key ?? ''}\``]
      : ["Not signed. FormPortal installs it as a script extension; a publisher key in form.ext's Package pane signs the next submission."]),
    '',
    '## Files in this folder',
    '',
    `- \`${pkg}\`: the deterministic package; the same source always gives the same SHA-256.`,
    "- `entry.json`: the package's entry for the `packages` list of `extensions.json`.",
    '- `extensions.json`: a one-package index (with its publisher when signed) that passes `extensions.schema.json`, for trying the entry with FormPortal or a local copy of the site.',
    '- `README.md`: this file.',
    "- `submission.json`: form.ext's own record of the submission (project, build, when it was prepared); the site does not need it.",
    '',
    '## Submitting',
    '',
    `Send the folder to formai.tools (${SITE}). The site serves the package at the address above and adds \`entry.json\` to its extension index; FormPortal then lists it for ${appName(e.product)} and checks the SHA-256${sig ? ' and the signature' : ''} before it installs it.`,
    '',
  ].join('\n');
}

const isId = (value: unknown): value is string => typeof value === 'string' && ID_RE.test(value);
const isVersion = (value: unknown): value is string => typeof value === 'string' && VERSION_RE.test(value);

const isOf = (pid: string, record: Json) => record?.project === pid && Number(record.prepared_at ?? 0) >= Number(workspace.get(pid).created ?? 0);

function folders(pid: string, m: Json): string[] {
  const shared = `${submissionsDir()}/${m.id}-${m.version}`;
  return [shared, `${shared}-${pid}`];
}

function folderFor(pid: string, m: Json): string {
  const [shared, own] = folders(pid, m);
  return [undefined, pid].includes(readJson(`${shared}/submission.json`)?.project) ? shared : own;
}

function sourceChanged(pid: string, data: Json): boolean {
  const sent = fs.read(`${data.folder}/${data.package}`);
  if (!sent) return true;
  const folder = workspace.folder(pid);
  const now = filesOf(folder)[0];
  const infos = new Map(readInfos(sent).map((i) => [i.filename, i]));
  return infos.size !== now.length || now.some((rel) => infos.get(rel)?.file_size !== folder.get(rel)!.length || infos.get(rel)?.crc !== crc32(folder.get(rel)!));
}

function latest(pid: string): Json {
  const m = workspace.manifest(pid);
  if (!isId(m.id) || !isVersion(m.version)) return null;
  const folder = folders(pid, m).find((f) => isOf(pid, readJson(`${f}/submission.json`)));
  if (!folder) return null;
  const data = readJson(`${folder}/submission.json`);
  data.folder = folder;
  data.files = fs.children(folder).filter((n) => !n.startsWith('.') && fs.isFile(`${folder}/${n}`)).sort();
  data.stale = sourceChanged(pid, data);
  return data;
}

export async function status(pid: string): Promise<Json> {
  const project = workspace.get(pid);
  const m = project.manifest;
  const pick: Json = {};
  for (const k of ['id', 'name', 'product', 'version', 'kind', 'author', 'licence', 'permissions', 'description', 'minimum_app', 'api', 'native', 'homepage', 'support']) pick[k] = m[k] ?? null;
  const registry = { submission: registrySubmission(pid), folder: `${registryRoot()}/extensions/${m.id ?? 'id'}`, checkout: String(settings.value('registry.checkout') || ''), managed: true, repo: REGISTRY_REPO };
  return { project: pid, manifest: pick, default_url: DEFAULT_URL(m.id ?? 'id', m.version ?? '0.0.0'), keys: await keys.list(), publisher: settings.value('publisher') || '', submission: latest(pid), submissions_dir: submissionsDir(), registry };
}

export async function prepare(pid: string, url = '', publisher = '', passphrase = '', sign = true, anyway = false): Promise<Json> {
  const build = await packages.build(pid, anyway);
  const sha = build.sha256;
  let signedBy = '';
  const key = sign ? await pickKey(publisher) : null;
  if (key) {
    if (!(build.signatures ?? []).some((s: Json) => s.publisher === key.id)) await packages.sign(pid, sha, key.id, passphrase);
    signedBy = key.id;
  }
  const made = await packages.entry(pid, sha, url, signedBy);
  const e = made.entry;
  let publishers = made.publishers;
  if (!signedBy) {
    delete e.signature;
    publishers = [];
  }
  const manifest = packages.get(pid, sha).manifest;
  const index = { format: 'formai-extensions', format_version: 1, name: `${e.name} (submission)`, description: `One package submitted from form.ext for ${appName(e.product)}.`, publishers, packages: [e] };
  const problems = indexProblems(index);
  if (problems.length) throw bad(`the index entry would not pass extensions.schema.json: ${problems.join('; ')}`);
  const source = packages.file(pid, sha);
  const folder = folderFor(pid, manifest);
  const record = { format: 'formext-submission', format_version: 1, project: pid, id: e.id, version: e.version, product: e.product, sha256: sha, bytes: e.bytes, package: source.name, url: e.url, url_default: made.url_default, signed_by: signedBy || null, prepared_at: now(), entry: e, publishers };
  fs.batch(() => {
    fs.remove(folder);
    fs.write(`${folder}/${source.name}`, source.data);
    writeJson(`${folder}/entry.json`, e);
    writeJson(`${folder}/extensions.json`, index);
    fs.write(`${folder}/README.md`, utf8(readme(e, publishers, source.name)));
    writeJson(`${folder}/submission.json`, record);
  });
  emit('publish.ready', { id: pid, sha256: sha, folder, signed_by: signedBy || null });
  const out = latest(pid) ?? { ...record, folder };
  out.warnings = build.warnings ?? [];
  out.fresh = build.fresh ?? false;
  return out;
}

function submission(pid: string): Json {
  const sub = latest(pid);
  if (!sub) throw notFound('prepare a submission first');
  return sub;
}

export function send(pid: string): Promise<Json> {
  const sub = submission(pid);
  const path = `${sub.folder}/${sub.package}`;
  return portalSend(path, fs.read(path)!);
}

const REGISTRY_REPO = 'nodemode-dev/form.ext-registry';
const SCREENSHOT_NAMES = ['docs/screenshot.png', 'docs/screenshot.jpg', 'docs/screenshot.webp', 'screenshot.png', 'screenshot.jpg', 'screenshot.webp'];
const TEXTS: Record<string, string[]> = { 'README.md': ['readme.md'], LICENSE: ['license', 'license.md', 'license.txt', 'licence'], 'CHANGELOG.md': ['changelog.md'] };
const SEND_DIRS = new Set(['src', 'docs', 'tools', 'vendor']);
const SEND_FILES = new Set(['licence.md', 'licence.txt', 'notice', 'notice.md', 'notice.txt', 'credits.md', 'claude.md', 'hashout_log.md', 'package.json', 'package-lock.json', 'npm-shrinkwrap.json', ...Object.values(TEXTS).flat(), ...SCREENSHOT_NAMES.filter((n) => !n.includes('/'))]);
const SEND_BUILD = /^(?:tsconfig(?:\.[\w-]+)*\.json|build\.(?:[cm]?[jt]s|sh|py)|(?:babel|esbuild|postcss|rolldown|rollup|svelte|tailwind|tsup|vite|webpack)\.config\.[cm]?[jt]s)$/i;
const KEY_FILE = /\.(?:key|pem|p12|pfx|seed)$/i;
const REGISTRY_SKIPS = new Set(['dist', 'node_modules']);
const registryRoot = () => `${submissionsDir()}/registry`;

function quote(s: string): string {
  return /^[A-Za-z0-9_\/.,:@%+=-]+$/.test(s) ? s : `'${s.replace(/'/g, "'\"'\"'")}'`;
}

function registryReadme(m: Json): string {
  const perms: string[] = (m.permissions ?? []).filter((p: unknown) => typeof p === 'string');
  const app = appName(String(m.product || ''));
  const name = m.name || m.id;
  return [
    `# ${name}`,
    '',
    m.description || name,
    '',
    `![${name} in ${app}](docs/screenshot.png)`,
    '',
    `${name} is an extension for ${app}, made with form.ext. It runs in ${app}'s sandboxed extension panel under the Form Extension Contract (API 1), and FormPortal installs it from the Form Extension Registry once the owners merge it.`,
    '',
    '## Permissions',
    '',
    ...(perms.length ? perms.map((p) => `- \`${p}\`: ${PLAIN[p] ?? p}. Why: say here what the extension does with it.`) : ['- None: it asks for no permission.']),
    '',
    '## Using it',
    '',
    `Open ${app}, then the Extensions panel, and choose ${name}.`,
    '',
  ].join('\n');
}

function registryLicence(m: Json): string {
  const year = new Date().getFullYear();
  return `SPDX-License-Identifier: ${m.licence || 'NOASSERTION'}\n\nCopyright ${year} ${m.author || 'the author'}\n\nReplace this file with the full text of the ${m.licence || 'chosen'} licence before the pull request.\n`;
}

function registryChangelog(m: Json): string {
  return `# Changelog\n\n## ${m.version}\n\n- ${m.description || 'First version.'}\n`;
}

function commands(m: Json, folder: string, update: boolean): Json[] {
  const name = m.name || m.id;
  const branch = `${update ? 'update' : 'add'}-${m.id}-${m.version}`;
  const title = `${update ? 'Update' : 'Add'} ${name} ${m.version}`;
  const body = `${title}: ${String(m.description || name).replace(/\.+$/, '')}. For ${appName(String(m.product || ''))}. Made and checked with form.ext.`;
  return [
    { say: 'Fork the registry and clone your fork (once).', run: `gh repo fork ${REGISTRY_REPO} --clone --remote` },
    { say: "Go into the clone and start a branch from the registry's main.", run: `cd form.ext-registry && git fetch upstream && git switch -c ${quote(branch)} upstream/main` },
    { say: 'Copy the extension folder in.', run: `rm -rf extensions/${m.id} && mkdir -p extensions && cp -R ${quote(folder)} extensions/${m.id}` },
    { say: "Run the registry's checks, as CI will.", run: `python3 tools/check.py extensions/${m.id}` },
    { say: 'Commit it.', run: `git add extensions/${m.id} && git commit -m ${quote(`feat(${m.id}): ${update ? `version ${m.version}` : `add ${name} ${m.version}`}`)}` },
    { say: 'Push the branch to your fork.', run: `git push -u origin ${quote(branch)}` },
    { say: 'Open the pull request; @nodemode-ai and @gbarnai review it.', run: `gh pr create --repo ${REGISTRY_REPO} --base main --title ${quote(title)} --body ${quote(body)}` },
  ];
}

async function ownChecks(folder: string, m: Json): Promise<Json> {
  const problems: Json[] = [];
  const check = await validateFolder(folderAt(`${folder}/package`));
  for (const p of check.problems) if (p.severity === 'error') problems.push({ level: 'error', where: `package/${p.file}${p.line ? `:${p.line}` : ''}`, message: p.message });
  if (m.api !== '1') problems.push({ level: 'error', where: 'package/manifest.json', message: 'api must be "1"' });
  if (m.native !== false) problems.push({ level: 'error', where: 'package/manifest.json', message: 'native must be false' });
  for (const name of ['README.md', 'CHANGELOG.md']) if (!fs.isFile(`${folder}/${name}`)) problems.push({ level: 'error', where: name, message: `${name} is missing` });
  if (!['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'LICENCE'].some((n) => fs.isFile(`${folder}/${n}`))) problems.push({ level: 'error', where: 'LICENSE', message: 'LICENSE is missing' });
  if (!SCREENSHOT_NAMES.some((n) => fs.isFile(`${folder}/${n}`))) problems.push({ level: 'error', where: 'docs/screenshot.png', message: 'a screenshot is missing: add docs/screenshot.png (the extension in its app)' });
  const n = problems.length;
  const lines = [`form.ext Check on extensions/${m.id}: ${n ? `${n} problem${n === 1 ? '' : 's'}` : 'passed'}`, ...problems.map((p) => `  ${p.level}: ${p.where}: ${p.message}`)];
  return { by: 'formext', tool: 'form.ext Check', ok: !n, problems, report: lines.join('\n'), note: "The registry's tools/check.py was not run: set registry.checkout to a local clone of nodemode-dev/form.ext-registry to run the same checks CI runs. form.ext ran its own Check, the kit's package rules and the metadata files instead." };
}

export function registrySubmission(pid: string): Json {
  let id: unknown;
  try {
    id = workspace.manifest(pid).id;
  } catch {
    return null;
  }
  if (!isId(id)) return null;
  const data = readJson(`${registryRoot()}/${id}.submission.json`);
  return isOf(pid, data) ? data : null;
}

function dotted(rel: string): string {
  const parts = rel.split('/');
  const at = parts.findIndex((p) => p.startsWith('.'));
  return at < 0 ? '' : parts.slice(0, at + 1).join('/') + (at < parts.length - 1 ? '/' : '');
}

function skippedFolder(rel: string): string {
  const parts = rel.split('/');
  const at = parts.slice(0, -1).findIndex((p) => REGISTRY_SKIPS.has(p));
  return at < 0 ? '' : `${parts.slice(0, at + 1).join('/')}/`;
}

const canAdd = (name: string) => !name.includes('/') && !name.startsWith('.') && !REGISTRY_SKIPS.has(name) && !KEY_FILE.test(name);

function registryTree(pid: string, include: string[]): { files: Map<string, string>; left: string[] } {
  const root = workspace.dir(pid);
  const prefix = workspace.packagePrefix(pid);
  const files = new Map<string, string>();
  const left = new Set<string>();
  for (const row of workspace.listFiles(pid)) {
    const rel: string = row.path;
    const inPackage = !prefix || rel.startsWith(`${prefix}/`);
    const top = rel.split('/')[0];
    const inFolder = rel.includes('/');
    const along = include.includes(top) || (inFolder ? SEND_DIRS.has(top.toLowerCase()) : SEND_FILES.has(top.toLowerCase()) || SEND_BUILD.test(top));
    if (rel === 'import.json' && !inPackage) continue;
    if (!inPackage && !along) left.add(top + (inFolder ? '/' : ''));
    else if (dotted(rel)) left.add(dotted(rel));
    else if (inPackage) files.set(`package/${prefix ? rel.slice(prefix.length + 1) : rel}`, `${root}/${rel}`);
    else if (skippedFolder(rel)) left.add(skippedFolder(rel));
    else if (KEY_FILE.test(rel)) left.add(rel);
    else files.set(rel, `${root}/${rel}`);
  }
  return { files, left: [...left].sort() };
}

function chosen(pid: string, include: string[] | null, before: Json): string[] {
  const names = new Set<string>(workspace.packagePrefix(pid) ? workspace.listFiles(pid).map((row: Json) => String(row.path).split('/')[0]) : []);
  if (!include) return ((before?.include ?? []) as string[]).filter((n) => names.has(n) && canAdd(n));
  const asked = [...new Set(include.map((n) => n.trim().replace(/\/+$/, '')).filter(Boolean))].sort();
  const wrong = asked.filter((n) => !names.has(n) || !canAdd(n));
  if (wrong.length) throw bad(`${wrong.join(', ')} cannot go into a submission: name files or folders beside the package folder that form.ext left out; names that start with a dot, key files, dist and node_modules never go`);
  return asked;
}

function leftOutFolders(files: Iterable<string>): Json[] {
  const found = new Map<string, string>();
  for (const rel of [...files].sort()) {
    const where = skippedFolder(rel).replace(/\/$/, '');
    if (where && !found.has(where)) found.set(where, rel);
  }
  return [...found].map(([where, rel]) => ({ level: 'error', where, message: `the registry leaves out every folder named ${where.split('/').pop()}, so ${rel} would be missing from it: rename the folder, and the paths that lead to it` }));
}

export async function submit(pid: string, include: string[] | null = null): Promise<Json> {
  const m = workspace.manifest(pid);
  if (typeof m.id !== 'string' || typeof m.version !== 'string') throw bad('the manifest needs an id and a version before it goes to the registry');
  if (!isId(m.id)) throw bad("the manifest's id must be 2 to 64 lower-case letters, digits and hyphens, starting with a letter or digit; correct it in manifest.json, then submit again");
  if (!isVersion(m.version)) throw bad("the manifest's version must be three numbers, such as 1.2.3; correct it in manifest.json, then submit again");
  const root = workspace.dir(pid);
  const prefix = workspace.packagePrefix(pid);
  const added = chosen(pid, include, registrySubmission(pid));
  const { files, left } = registryTree(pid, added);
  const here = new Set(prefix ? fs.children(root).map((n) => n.toLowerCase()) : []);
  const made = Object.keys(TEXTS).filter((name) => !TEXTS[name].some((n) => here.has(n)));
  const writers: Record<string, (m: Json) => string> = { 'README.md': registryReadme, LICENSE: registryLicence, 'CHANGELOG.md': registryChangelog };
  const folder = `${registryRoot()}/extensions/${m.id}`;
  if (prefix) for (const name of made) workspace.write(pid, name, utf8(writers[name](m)));
  fs.batch(() => {
    fs.remove(folder);
    for (const [rel, source] of [...files.entries()].sort()) fs.write(`${folder}/${rel}`, fs.read(source)!);
    for (const name of made) fs.write(`${folder}/${name}`, utf8(writers[name](m)));
  });
  const screenshot = SCREENSHOT_NAMES.find((n) => fs.isFile(`${folder}/${n}`)) ?? null;
  const checks = await ownChecks(folder, m);
  checks.note = "The registry's tools/check.py needs a local clone of the registry, which a browser page cannot run, so form.ext ran its own Check, the kit's package rules and the metadata files instead.";
  const skipped = leftOutFolders(files.keys());
  if (skipped.length) {
    checks.ok = false;
    checks.problems = [...checks.problems, ...skipped];
    checks.report = [checks.report, '', 'Folders the registry leaves out:', ...skipped.map((p) => `  error: ${p.where}: ${p.message}`)].join('\n');
  }
  let listed: Json = null;
  try {
    listed = (await registryShelf()).extensions.find((e: Json) => e.id === m.id) ?? null;
  } catch {
    listed = null;
  }
  const record = {
    format: 'formext-registry-submission',
    format_version: 1,
    project: pid,
    id: m.id,
    version: m.version,
    folder,
    root: registryRoot(),
    files: fs.walk(folder).sort(),
    left_out: left,
    can_add: left.filter((n) => canAdd(n.replace(/\/$/, ''))),
    include: added,
    made,
    in_project: !!prefix,
    edit_in: prefix ? root : folder,
    in_trash: null,
    screenshot,
    screenshot_slot: 'docs/screenshot.png',
    checks,
    update: !!listed,
    published_version: listed?.version ?? null,
    commands: commands(m, folder, !!listed),
    prepared_at: now(),
  };
  writeJson(`${registryRoot()}/${m.id}.submission.json`, record);
  emit('publish.registry', { id: pid, folder, ok: checks.ok, by: checks.by });
  return record;
}

export async function revealRegistry(pid: string): Promise<Json> {
  const sub = registrySubmission(pid);
  if (!sub) throw notFound('submit to the registry first');
  return saveZip(sub.folder);
}

const PR_DEMO = 'Opening a pull request needs form.ext on your computer; this page is the demo.';
const prNeeds = () => [{ what: 'engine', say: PR_DEMO, how: '' }];

export function pullRequestReady(): Json {
  return { ready: false, git: false, gh: false, signed_in: false, login: null, needs: prNeeds(), repo: REGISTRY_REPO };
}

export function pullRequest(): Json {
  throw new HttpError(409, PR_DEMO, { needs: prNeeds() });
}

async function saveZip(folder: string): Promise<Json> {
  const name = String(folder).split('/').pop()!;
  const entries = fs.walk(folder).map((rel) => ({ path: `${name}/${rel}`, data: fs.read(`${folder}/${rel}`)! }));
  const zip = await writeZip(entries);
  const url = URL.createObjectURL(new Blob([zip.buffer as ArrayBuffer], { type: 'application/zip' }));
  const a = document.createElement('a');
  a.href = url;
  a.download = `${name}.zip`;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 4000);
  return { opened: folder, demo: 'saved the folder as a zip' };
}

export function reveal(pid: string): Promise<Json> {
  return saveZip(submission(pid).folder);
}
