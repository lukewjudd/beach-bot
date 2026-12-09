// What this browser remembers (settings, the last mode and region), and the page's visit counter. Each fails
// quietly when the browser blocks it: the page still works, it just doesn't remember or count

export const save = (k: string, v: string) => {
  try {
    localStorage.setItem(k, v);
  } catch {
    // storage blocked: not remembered, still works for this visit
  }
};

export const load = (k: string) => {
  try {
    return localStorage.getItem(k);
  } catch {
    return null;
  }
};

// GoatCounter events (index.html counts visits under the page alone, so links don't split it): link/<spot>,
// share/<spot>, mode/<mode> and region/<region> (what someone looks at, on arriving or switching) and clovelly-depth. Before its
// script has loaded (it's async), the event waits for it. It skips localhost, and does nothing if it's blocked
const counter = () => (window as unknown as { goatcounter?: { count?: (o: object) => void } }).goatcounter?.count;
export const track = (path: string, title?: string) => {
  const send = () => {
    try {
      counter()?.({ path, title, event: true });
    } catch {
      // blocked: not counted
    }
  };
  if (counter()) return send();
  document.querySelector("script[data-goatcounter]")?.addEventListener("load", send, { once: true });
};
