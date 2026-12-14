import { describe, expect, it } from "vitest";
import {
  applyChange,
  selectTemplate,
  toggleConfig,
  togglePreset,
  type MangoHudConfig,
  type PluginState,
  type PresetState,
} from "./state";

const sampleConfig: MangoHudConfig = {
  fps: true,
  frametime: false,
  cpu_temp: false,
  gpu_temp: true,
  ram: false,
  position: "top-right",
  extra: ["# custom", "font_size=24"],
};

const preset = (enabled: boolean, template: string | null = null): PresetState => ({
  enabled,
  template,
});

const base: PluginState = {
  config_exists: false,
  config: null,
  templates: ["Top-right 24h clock"],
  presets: [preset(false), preset(true, "None"), preset(false), preset(false), preset(true)],
};

describe("toggleConfig", () => {
  it("flips config_exists and keeps presets and config", () => {
    expect(toggleConfig(base, true)).toEqual({
      config_exists: true,
      config: null,
      templates: base.templates,
      presets: base.presets,
    });
  });

  it("keeps the parsed config untouched", () => {
    const withConfig: PluginState = { ...base, config: sampleConfig };
    expect(toggleConfig(withConfig, true).config).toEqual(sampleConfig);
  });

  it("does not mutate the input state", () => {
    toggleConfig(base, true);
    expect(base.config_exists).toBe(false);
  });
});

describe("togglePreset", () => {
  it("disables only the targeted preset, using 1-based numbers", () => {
    expect(togglePreset(base, 2, false).presets).toEqual(
      base.presets.map((current, index) => (index === 1 ? preset(false) : current)),
    );
  });

  it("enables only the targeted preset with the None template, using 1-based numbers", () => {
    expect(togglePreset(base, 3, true).presets).toEqual(
      base.presets.map((current, index) => (index === 2 ? preset(true, "None") : current)),
    );
  });

  it("clears the template when a preset is disabled", () => {
    expect(togglePreset(base, 2, false).presets[1]).toEqual(preset(false, null));
  });

  it("keeps config_exists and config untouched", () => {
    const withConfig: PluginState = { ...base, config_exists: true, config: sampleConfig };
    const next = togglePreset(withConfig, 1, true);
    expect(next.config_exists).toBe(true);
    expect(next.config).toEqual(sampleConfig);
  });

  it("does not mutate the input state", () => {
    togglePreset(base, 1, true);
    expect(base.presets[0]).toEqual(preset(false));
  });

  it("rejects out-of-range and non-integer preset numbers", () => {
    for (const bad of [0, -1, 6, 1.5]) {
      expect(() => togglePreset(base, bad, true)).toThrow(RangeError);
    }
  });
});

describe("selectTemplate", () => {
  it("sets the template of only the targeted preset", () => {
    expect(selectTemplate(base, 1, "Top-right 24h clock").presets).toEqual(
      base.presets.map((current, index) =>
        index === 0 ? preset(false, "Top-right 24h clock") : current,
      ),
    );
  });

  it("supports clearing back to None", () => {
    const withTemplate: PluginState = {
      ...base,
      presets: [preset(true, "Top-right 24h clock"), ...base.presets.slice(1)],
    };
    expect(selectTemplate(withTemplate, 1, "None").presets[0]).toEqual(preset(true, "None"));
  });

  it("does not mutate the input state", () => {
    selectTemplate(base, 2, "Top-right 24h clock");
    expect(base.presets[1]).toEqual(preset(true, "None"));
  });

  it("rejects out-of-range and non-integer preset numbers", () => {
    for (const bad of [0, -1, 6, 1.5]) {
      expect(() => selectTemplate(base, bad, "None")).toThrow(RangeError);
    }
  });
});

describe("applyChange", () => {
  const previous: PluginState = {
    config_exists: true,
    config: sampleConfig,
    templates: base.templates,
    presets: [preset(true), preset(false), preset(false), preset(false), preset(false)],
  };
  const reloaded: PluginState = {
    config_exists: false,
    config: null,
    templates: base.templates,
    presets: [preset(false), preset(false), preset(false), preset(false), preset(false)],
  };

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
