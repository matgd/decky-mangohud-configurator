import { describe, expect, it } from "vitest";
import {
  applyChange,
  removePresetItem,
  selectTemplate,
  setPresetItemValue,
  togglePreset,
  type MangoHudConfig,
  type ParamKind,
  type PluginState,
  type PresetItem,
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

const paramKinds: Record<string, ParamKind> = {
  fps: "bool",
  font_size: "float",
  position: "position",
  fps_limit: "str",
  width: "int",
};

const item = (key: string, kind: ParamKind, value: PresetItem["value"]): PresetItem => ({
  key,
  kind,
  value,
});

const preset = (enabled: boolean, template: string | null = null, items: PresetItem[] = []): PresetState => ({
  enabled,
  template,
  items,
});

const base: PluginState = {
  config: null,
  templates: ["Top-right 24h clock"],
  param_kinds: paramKinds,
  presets: [
    preset(false),
    preset(true, "None", [item("fps", "bool", true), item("font_size", "float", 24)]),
    preset(false),
    preset(false),
    preset(true),
  ],
};

describe("togglePreset", () => {
  it("disables the targeted preset and clears its template and items", () => {
    expect(togglePreset(base, 2, false).presets[1]).toEqual(preset(false));
  });

  it("enables the targeted preset as an empty None preset", () => {
    expect(togglePreset(base, 3, true).presets[2]).toEqual(preset(true, "None", []));
  });

  it("leaves the other presets untouched", () => {
    const next = togglePreset(base, 1, true);
    expect(next.presets[1]).toEqual(base.presets[1]);
    expect(next.presets[4]).toEqual(base.presets[4]);
  });

  it("keeps templates, param_kinds and config untouched", () => {
    const withConfig: PluginState = { ...base, config: sampleConfig };
    const next = togglePreset(withConfig, 1, true);
    expect(next.config).toEqual(sampleConfig);
    expect(next.templates).toEqual(base.templates);
    expect(next.param_kinds).toEqual(base.param_kinds);
  });

  it("does not mutate the input state", () => {
    togglePreset(base, 2, true);
    expect(base.presets[1]).toEqual(preset(true, "None", [item("fps", "bool", true), item("font_size", "float", 24)]));
  });

  it("rejects out-of-range and non-integer preset numbers", () => {
    for (const bad of [0, -1, 6, 1.5]) {
      expect(() => togglePreset(base, bad, true)).toThrow(RangeError);
    }
  });
});

describe("selectTemplate", () => {
  it("sets the template of only the targeted preset", () => {
    const next = selectTemplate(base, 1, "Top-right 24h clock");
    expect(next.presets[0].template).toBe("Top-right 24h clock");
    expect(next.presets[1].template).toBe("None");
  });

  it("clears the items when selecting None", () => {
    const next = selectTemplate(base, 2, "None");
    expect(next.presets[1]).toEqual(preset(true, "None", []));
  });

  it("keeps the items when selecting a named template", () => {
    const next = selectTemplate(base, 2, "Top-right 24h clock");
    expect(next.presets[1].template).toBe("Top-right 24h clock");
    expect(next.presets[1].items).toEqual(base.presets[1].items);
  });

  it("does not mutate the input state", () => {
    selectTemplate(base, 2, "Top-right 24h clock");
    expect(base.presets[1].template).toBe("None");
  });

  it("rejects out-of-range and non-integer preset numbers", () => {
    for (const bad of [0, -1, 6, 1.5]) {
      expect(() => selectTemplate(base, bad, "None")).toThrow(RangeError);
    }
  });
});

describe("setPresetItemValue", () => {
  it("updates the value of the matching item only", () => {
    const next = setPresetItemValue(base, 2, "font_size", 32);
    expect(next.presets[1].items).toEqual([
      item("fps", "bool", true),
      item("font_size", "float", 32),
    ]);
  });

  it("keeps other presets untouched", () => {
    const next = setPresetItemValue(base, 2, "font_size", 32);
    expect(next.presets[4]).toEqual(base.presets[4]);
  });

  it("does not mutate the input state", () => {
    setPresetItemValue(base, 2, "font_size", 32);
    expect(base.presets[1].items[1]).toEqual(item("font_size", "float", 24));
  });

  it("rejects out-of-range preset numbers", () => {
    for (const bad of [0, -1, 6, 1.5]) {
      expect(() => setPresetItemValue(base, bad, "fps", false)).toThrow(RangeError);
    }
  });
});

describe("removePresetItem", () => {
  it("removes the matching item only", () => {
    const next = removePresetItem(base, 2, "fps");
    expect(next.presets[1].items).toEqual([item("font_size", "float", 24)]);
  });

  it("keeps other presets untouched", () => {
    const next = removePresetItem(base, 2, "fps");
    expect(next.presets[4]).toEqual(base.presets[4]);
  });

  it("does not mutate the input state", () => {
    removePresetItem(base, 2, "fps");
    expect(base.presets[1].items).toHaveLength(2);
  });

  it("rejects out-of-range preset numbers", () => {
    for (const bad of [0, -1, 6, 1.5]) {
      expect(() => removePresetItem(base, bad, "fps")).toThrow(RangeError);
    }
  });
});

describe("applyChange", () => {
  const previous: PluginState = {
    config: sampleConfig,
    templates: base.templates,
    param_kinds: base.param_kinds,
    presets: [preset(true), preset(false), preset(false), preset(false), preset(false)],
  };
  const reloaded: PluginState = {
    config: null,
    templates: base.templates,
    param_kinds: base.param_kinds,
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
