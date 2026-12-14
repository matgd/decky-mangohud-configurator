import { describe, expect, it } from "vitest";
import type { MangoHudConfig } from "./state";
import { MangoHudConfigHelperTexts } from "./helperTexts";

describe("MangoHudConfigHelperTexts", () => {
  it("describes every config field with a non-empty text", () => {
    const keys = Object.keys(MangoHudConfigHelperTexts) as (keyof MangoHudConfig)[];
    expect(keys).toHaveLength(189);
    for (const key of keys) {
      expect(MangoHudConfigHelperTexts[key].length, key).toBeGreaterThan(0);
    }
  });
});
