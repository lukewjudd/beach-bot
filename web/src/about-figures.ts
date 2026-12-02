// The About dialog's figures (drawn by bot/scripts/draw_about_figures.py), as one chunk that main.ts loads the
// first time the dialog opens: most visits never open it, and the drawings were most of the first download
export const figures = import.meta.glob<string>("./about/*.svg", { query: "?raw", import: "default", eager: true });
