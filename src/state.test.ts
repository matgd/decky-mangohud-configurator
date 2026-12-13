import { describe, expect, it } from "vitest";
import { applyChange, toggleConfig, togglePreset, type PluginState } from "./state";

const base: PluginState = {
  configExists: false,
  presets: [false, true, false, false, true],
};

describe("toggleConfig", () => {
  it("flips configExists and keeps presets", () => {
    expect(toggleConfig(base, true)).toEqual({
      configExists: true,
      presets: base.presets,
    });
  });

  it("does not mutate the input state", () => {
    toggleConfig(base, true);
    expect(base.configExists).toBe(false);
  });
});

describe("togglePreset", () => {
  it("disables only the targeted preset, using 1-based numbers", () => {
    expect(togglePreset(base, 2, false).presets).toEqual([false, false, false, false, true]);
  });

  it("enables only the targeted preset, using 1-based numbers", () => {
    expect(togglePreset(base, 3, true).presets).toEqual([false, true, true, false, true]);
  });

  it("keeps configExists untouched", () => {
    expect(togglePreset(base, 1, true).configExists).toBe(false);
  });

  it("does not mutate the input state", () => {
    togglePreset(base, 1, true);
    expect(base.presets).toEqual([false, true, false, false, true]);
  });

  it("rejects out-of-range and non-integer preset numbers", () => {
    for (const preset of [0, -1, 6, 1.5]) {
      expect(() => togglePreset(base, preset, true)).toThrow(RangeError);
    }
  });
});

describe("applyChange", () => {
  const previous: PluginState = { configExists: true, presets: [true, false, false, false, false] };
  const reloaded: PluginState = { configExists: false, presets: [false, false, false, false, false] };

  it("returns the reloaded state after a successful change", async () => {
    let invoked = false;
    const outcome = await applyChange(
      previous,
      async () => {
        invoked = true;
      },
      async () => reloaded,
    );
    expect(outcome).toEqual({ ok: true, state: reloaded });
    expect(invoked).toBe(true);
  });

  it("reverts to the previous state and reports the error when the change fails", async () => {
    let reloadRan = false;
    const outcome = await applyChange(
      previous,
      async () => {
        throw new Error("rpc failed");
      },
      async () => {
        reloadRan = true;
        return reloaded;
      },
    );
    expect(outcome.ok).toBe(false);
    if (!outcome.ok) {
      expect(outcome.error).toBeInstanceOf(Error);
    }
    expect(outcome.state).toEqual(previous);
    expect(reloadRan).toBe(false);
  });

  it("reverts and reports the error when the reload after a successful change fails", async () => {
    let invoked = false;
    const outcome = await applyChange(
      previous,
      async () => {
        invoked = true;
      },
      async () => {
        throw new Error("reload failed");
      },
    );
    expect(invoked).toBe(true);
    expect(outcome.ok).toBe(false);
    expect(outcome.state).toEqual(previous);
  });
});
