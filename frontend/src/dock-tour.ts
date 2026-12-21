import { storage } from './shell/storage';

const KEY = 'formext.dockTour';

interface TouredDock {
  isOpen(): boolean;
  guide(): Promise<void> | void;
}

let dock: TouredDock | null = null;

const seen = (): boolean => storage.json<{ seen?: boolean }>(KEY, {}).seen === true;
const mark = (on: boolean): void => (on ? storage.set(KEY, '{"seen":true}') : storage.remove(KEY));

export function offerDockTour(shown: TouredDock, blocked: () => boolean): void {
  dock = shown;
  if (seen() || blocked()) return;
  mark(true);
  void shown.guide();
}

export function showDockTourAgain(closeSettings: () => void): string {
  if (dock?.isOpen()) {
    closeSettings();
    mark(true);
    void dock.guide();
    return 'It starts now.';
  }
  mark(false);
  return 'The tour starts the next time you open the agent dock.';
}
