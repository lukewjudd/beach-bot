import { describe, expect, test } from "vitest";
import { chipRating, cloudCost, dayName, esc, hourOfLabel, rainCost, span, ratingWord, skyWord, visBand, weekNumber } from "./format";

describe("hour labels", () => {
  test("read back as the hour of the day", () => {
    expect(["6am", "11am", "12pm", "2pm", "12am"].map(hourOfLabel)).toEqual([6, 11, 12, 14, 0]);
  });
  test("a span says am or pm once when both ends share it", () => {
    expect(span("2pm", "4pm")).toBe("2–4pm");
    expect(span("11am", "1pm")).toBe("11am–1pm");
  });
});

describe("weeks", () => {
  const wed = new Date("2026-12-02T00:00:00Z"); // a Wednesday
  test("this week runs Monday to Sunday", () => {
    expect(["2026-11-30", "2026-12-02", "2026-12-06"].map((d) => weekNumber(d, wed))).toEqual([0, 0, 0]);
  });
  test("next Monday starts next week, and last Sunday was last week", () => {
    expect(weekNumber("2026-12-07", wed)).toBe(1);
    expect(weekNumber("2026-11-29", wed)).toBe(-1);
  });
  test("day names don't shift with the browser's time zone", () => {
    expect(dayName(new Date("2026-12-07T00:00:00Z"), "long")).toBe("Monday");
  });
});

test("escaping keeps spot names and notes from being read as markup", () => {
  expect(esc(`McIver's <b>"Ladies"</b> & co`)).toBe("McIver's &lt;b&gt;&quot;Ladies&quot;&lt;/b&gt; &amp; co");
});

test("visibility reads as a band: a calm, dry open coast is clear, a calm harbour fair", () => {
  expect([2, 3, 4, 5, 6, 7, 8, 9].map(visBand)).toEqual(["murky", "murky", "fair", "fair", "good", "clear", "clear", "clear"]);
});

test("a rating reads as a word: under the bar is pretty good or for the desperate, not 'not worth it'", () => {
  expect([1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((r) => ratingWord(r))).toEqual([
    "Miserable", "Miserable", "If you're desperate", "If you're desperate", "Pretty good", "Pretty good", "Pretty good", "Glorious", "Glorious", "Glorious",
  ]);
});

test("the sky in a word", () => {
  expect([0, 20, 50, 80, 95].map(skyWord)).toEqual(["Sunny", "Mostly sunny", "Partly cloudy", "Mostly cloudy", "Overcast"]);
});

test("chip colours follow what rain and cloud cost", () => {
  expect(chipRating(cloudCost(100, 20))).toBe(6); // a grey sky: amber
  expect(chipRating(cloudCost(100, 30))).toBe(8); // halved on a hot day: green
  expect(chipRating(cloudCost(40, 20))).toBeGreaterThan(9.5); // partly cloudy: barely
  expect(chipRating(rainCost(60))).toBe(0); // likely rain: red
  expect(chipRating(rainCost(40))).toBe(5); // a 40% chance: amber
  expect(rainCost(39)).toBeLessThan(rainCost(41)); // no steps
});
