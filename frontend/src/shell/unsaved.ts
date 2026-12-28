import { dialog } from './dialog';
import { esc } from './dom';

export interface UnsavedFiles {
  list(project?: string): string[];
  save(project?: string): Promise<boolean>;
}

const SHOWN = 6;
let files: UnsavedFiles | null = null;

export function provideUnsaved(source: UnsavedFiles | null): void {
  files = source;
}

export function unsaved(project?: string): string[] {
  return files?.list(project) ?? [];
}

export function saveUnsaved(project?: string): Promise<boolean> {
  return files ? files.save(project) : Promise.resolve(true);
}

function said(names: string[]): string {
  if (names.length === 1) return `${names[0]} has changes that are not saved.`;
  const more = names.length - SHOWN;
  return `${names.length} files have changes that are not saved: ${names.slice(0, SHOWN).join(', ')}${more > 0 ? ` and ${more} more` : ''}.`;
}

async function choose(title: string, text: string, save: string, other: string, ok: string): Promise<'save' | 'other' | null> {
  const data = await dialog.form(title, `<p class="edit-dialog-text">${esc(text)}</p><div class="edit-dialog-choices"><label class="check"><input type="radio" name="choice" value="save" checked /><span>${esc(save)}</span></label><label class="check"><input type="radio" name="choice" value="other" /><span>${esc(other)}</span></label></div><span data-ok="${esc(ok)}" hidden></span>`);
  return data ? (data.get('choice') === 'other' ? 'other' : 'save') : null;
}

export async function settleUnsaved(project: string, uses: string): Promise<boolean> {
  const names = unsaved(project);
  if (!names.length) return true;
  const pick = await choose('Save your changes first?', `${said(names)} ${uses}`, 'Save all files, then continue', 'Use the files as they were last saved', 'Continue');
  return pick === 'save' ? saveUnsaved(project) : pick === 'other';
}

export async function settleClose(): Promise<boolean> {
  const names = unsaved();
  if (!names.length) return true;
  const pick = await choose('Close form.ext?', said(names), 'Save all files, then close', 'Discard the changes', 'Close form.ext');
  return pick === 'save' ? saveUnsaved() : pick === 'other';
}
