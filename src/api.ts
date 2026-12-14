import { callable } from "@decky/api";
import type { PluginState } from "./state";

export const getState = callable<[], PluginState>("get_state");
export const setPreset = callable<[preset: number, enabled: boolean], void>("set_preset");
export const setPresetTemplate = callable<
  [preset: number, template: string],
  void
>("set_preset_template");
export const addPresetItem = callable<[preset: number, key: string], void>("add_preset_item");
export const setPresetItem = callable<
  [preset: number, key: string, value: boolean | number | string],
  void
>("set_preset_item");
export const removePresetItem = callable<[preset: number, key: string], void>("remove_preset_item");
