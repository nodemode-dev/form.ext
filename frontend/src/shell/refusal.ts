import { ApiError } from './api';

interface Refusal { can_go_on?: boolean; check?: { problems?: { severity: string; message: string; file: string; line: number }[] } }

export function codeErrors(err: unknown): string {
  const body = err instanceof ApiError && err.status === 422 ? (err.detail as Refusal | null) : null;
  if (!body?.can_go_on) return '';
  const errors = (body.check?.problems ?? []).filter((p) => p.severity === 'error');
  const shown = errors.slice(0, 3).map((p) => `${p.file}${p.line ? `:${p.line}` : ''}: ${p.message}`);
  if (errors.length > shown.length) shown.push(`and ${errors.length - shown.length} more, listed in Check`);
  return `Check found ${errors.length} code error${errors.length === 1 ? '' : 's'}, so parts of the extension may not run:\n\n${shown.join('\n')}`;
}
