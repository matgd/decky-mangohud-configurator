export type PluginState = {
  configExists: boolean;
  presets: boolean[];
};

export function toggleConfig(state: PluginState, enabled: boolean): PluginState {
  return { ...state, configExists: enabled };
}

export function togglePreset(state: PluginState, preset: number, enabled: boolean): PluginState {
  if (!Number.isInteger(preset) || preset < 1 || preset > state.presets.length) {
    throw new RangeError(`preset must be between 1 and ${state.presets.length}`);
  }
  const presets = state.presets.map((current, index) => (index === preset - 1 ? enabled : current));
  return { ...state, presets };
}

export type ChangeOutcome =
  | { ok: true; state: PluginState }
  | { ok: false; state: PluginState; error: unknown };

export async function applyChange(
  previous: PluginState,
  invoke: () => Promise<void>,
  reload: () => Promise<PluginState>,
): Promise<ChangeOutcome> {
  try {
    await invoke();
    return { ok: true, state: await reload() };
  } catch (error) {
    return { ok: false, state: previous, error };
  }
}
