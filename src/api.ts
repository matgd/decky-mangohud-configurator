import { callable } from "@decky/api";
import type { PluginState } from "./state";

export const getState = callable<[], PluginState>("get_state");
export const setPreset = callable<[preset: number, enabled: boolean], void>("set_preset");
export const setPresetTemplate = callable<
  [preset: number, template: string],
  void
>("set_preset_template");
