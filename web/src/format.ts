// Pure helpers for the page: escaping, hour labels and calendar days. No state, so they're tested on their own
// (format.test.ts)

export const esc = (s: unknown) =>
  String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] as string);

// "2pm" -> 14
export const hourOfLabel = (t: string) => (parseInt(t, 10) % 12) + (t.endsWith("pm") ? 12 : 0);

// "2pm", "4pm" -> "2–4pm"; "11am", "1pm" -> "11am–1pm"
export const span = (a: string, b: string) => (a.slice(-2) === b.slice(-2) ? `${a.slice(0, -2)}–${b}` : `${a}–${b}`);

// ---------------------------------------------------------------- calendar days (from the session dates)
export const DAY = 86_400_000;
export const ymd = (d: Date) => d.toISOString().slice(0, 10);
export const parse = (iso: string) => new Date(`${iso}T00:00:00Z`); // kept in UTC so day maths is exact
export const monday = (d: Date) => new Date(d.getTime() - ((d.getUTCDay() + 6) % 7) * DAY);
export const dayName = (d: Date, style: "short" | "long" = "short") =>
  d.toLocaleDateString("en-AU", { weekday: style, timeZone: "UTC" });
/** Which week a date is in, counting this week (the one `today` is in, Monday to Sunday) as 0 */
export const weekNumber = (date: string, today: Date) =>
  Math.floor((parse(date).getTime() - monday(today).getTime()) / (7 * DAY));

// Every day has three sessions: sunrise-11am, 11am-2pm and 2pm-sunset. The key ends with the slot code
export type SlotCode = "am" | "md" | "pm";
export const SLOTS: Record<SlotCode, { short: string; name: string }> = {
  am: { short: "AM", name: "Morning" },
  md: { short: "MID", name: "Midday" },
  pm: { short: "PM", name: "Evening" },
};
export const slotOfKey = (key: string) => key.slice(-2) as SlotCode;

// Spearfishing visibility as a word, not metres. The bot's metres are a guess from swell, rain and season, fitted
// to scuba survey divers' calm-day readings: everyone judges vis differently, and a spearo looking down from the
// surface sees less than a diver looking across the reef. So the site says how this spot compares with the clearest
// the model gives (a calm, dry open-coast day is about 7-8, a calm harbour day about 5) rather than a number.
// What rain and cloud cost a swim, as the bot scores them (R-WX1, R-WX2): rain nothing at a 20% chance up to 20 at
// 60%; cloud up to 8 for a grey sky on Kasten and Czeplak's curve, half on a day heading past 28°
export const rainCost = (pct: number) => 20 * Math.min(1, Math.max(0, (pct - 20) / 40));
export const cloudCost = (pct: number, air: number) =>
  8 * Math.pow(Math.min(1, pct / 100), 3.4) * (1 - 0.5 * Math.min(1, Math.max(0, (air - 24) / 4)));
// A chip's colour from the points it costs: 10 less half of them, so a grey sky (8) is amber and a wet one (20) red
export const chipRating = (cost: number) => 10 - cost / 2;

// The sky in a word, from its cover as the sun sees it (the bot's R-WX2: high thin cloud counts for little). A label
// only: the score itself slides with the cover
export const skyWord = (pct: number) =>
  pct < 15 ? "Sunny" : pct < 40 ? "Mostly sunny" : pct < 70 ? "Partly cloudy" : pct < 90 ? "Mostly cloudy" : "Overcast";

export const visBand = (m: number) => (m < 4 ? "murky" : m < 5.5 ? "fair" : m < 7 ? "good" : "clear");

// The headline's word for a rating out of 10. Below the bar isn't "not worth it": a 6 is a good swim, just not a
// perfect one. 8+ glorious, 5-7 pretty good, 3-4 if you're desperate, 1-2 miserable
export const ratingWord = (r: number, bar = 8) => (r >= bar ? "Glorious" : r >= 5 ? "Pretty good" : r >= 3 ? "If you're desperate" : "Miserable");
