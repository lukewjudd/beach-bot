import { expect, test } from "vitest";
import { isReturn } from "./prefs";

const MIN = 60_000;

test("coming back to an open tab after half an hour counts as a visit, a quick tab switch doesn't", () => {
  expect(isReturn(0, 30 * MIN)).toBe(true);
  expect(isReturn(0, 29 * MIN)).toBe(false);
  expect(isReturn(null, 60 * MIN)).toBe(false); // never hidden: the page load already counted
});
