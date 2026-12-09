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
// share/<spot>, mode/<mode> and clovelly-depth. It skips localhost, and does nothing if it's blocked
export const track = (path: string, title?: string) => {
  try {
    (window as unknown as { goatcounter?: { count?: (o: object) => void } }).goatcounter?.count?.({ path, title, event: true });
  } catch {
    // blocked or not loaded: not counted
  }
};
