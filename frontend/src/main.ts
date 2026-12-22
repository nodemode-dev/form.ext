import './styles/tokens.css';
import './styles/themes.css';
import './styles/base.css';
import './styles/scrollbars.css';
import './styles/components.css';
import './styles/shell.css';
import './styles/settings.css';
import './styles/seam.css';
import './styles/dropdown.css';
import { bootScale } from './shell/ui-scale';
import { boot } from './shell/shell';
import { loadWindowKey } from './shell/window-key';
import { demoMode, leaveDemo, pageDemo } from './demo/mode';

bootScale();

if (demoMode()) {
  import('./demo/inapp').then(
    (m) => {
      m.install();
      boot();
    },
    () => leaveDemo(),
  );
} else {
  if (!pageDemo()) void loadWindowKey();
  boot();
}
