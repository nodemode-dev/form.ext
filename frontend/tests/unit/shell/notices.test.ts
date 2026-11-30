import { describe, it, expect, vi, afterEach } from 'vitest';
import { loadNotices } from '../../../src/shell/settings';

const TEXT = 'form.ext third-party notices\n\nnpm: crelt 1.0.7\nLicence: MIT\n';

function box(open: boolean): HTMLDetailsElement {
  const el = document.createElement('details');
  el.className = 'pf-notices';
  el.innerHTML = '<summary>Third-party notices</summary><pre class="pf-notices-text">Loading the notices...</pre>';
  el.open = open;
  document.body.append(el);
  return el;
}

function engine(answer: () => Response) {
  const calls: string[] = [];
  vi.stubGlobal('fetch', vi.fn(async (url: string) => {
    calls.push(String(url));
    if (String(url) === '/api/window/key') return new Response(JSON.stringify({ key: 'k' }), { headers: { 'content-type': 'application/json' } });
    return answer();
  }));
  return calls;
}

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = '';
});

describe('the third-party notices in Preferences', () => {
  it('shows the engine text once the section is opened and does not ask again', async () => {
    const calls = engine(() => new Response(TEXT, { headers: { 'content-type': 'text/plain; charset=utf-8' } }));
    const el = box(true);
    await loadNotices(el);
    await loadNotices(el);
    expect(el.querySelector('pre')!.textContent).toBe(TEXT);
    expect(calls.filter((u) => u === '/api/notices')).toHaveLength(1);
  });

  it('asks nothing while the section is closed', async () => {
    const calls = engine(() => new Response(TEXT, { headers: { 'content-type': 'text/plain' } }));
    const el = box(false);
    await loadNotices(el);
    expect(calls).not.toContain('/api/notices');
    expect(el.querySelector('pre')!.textContent).toBe('Loading the notices...');
  });

  it('names the file beside the app when the build has no notices, and tries again on the next open', async () => {
    let status = 404;
    engine(() => (status === 404 ? new Response(JSON.stringify({ detail: 'The third-party notices are not in this build' }), { status, headers: { 'content-type': 'application/json' } }) : new Response(TEXT, { headers: { 'content-type': 'text/plain' } })));
    const el = box(true);
    await loadNotices(el);
    expect(el.querySelector('pre')!.textContent).toContain('THIRD-PARTY-NOTICES.txt beside the app');
    status = 200;
    await loadNotices(el);
    expect(el.querySelector('pre')!.textContent).toBe(TEXT);
  });
});
