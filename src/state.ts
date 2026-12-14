export type MangoHudPosition =
  | "top-left"
  | "top-right"
  | "middle-left"
  | "middle-right"
  | "bottom-left"
  | "bottom-right"
  | "top-center"
  | "bottom-center";

export type MangoHudConfig = {
  fps?: boolean;
  frame_timing?: boolean;
  core_load?: boolean;
  core_bars?: boolean;
  core_type?: boolean;
  cpu_temp?: boolean;
  cpu_custom_temp_sensor?: string;
  cpu_power?: boolean;
  gpu_temp?: boolean;
  gpu_junction_temp?: boolean;
  gpu_mem_temp?: boolean;
  cpu_stats?: boolean;
  gpu_stats?: boolean;
  ram?: boolean;
  ram_temp?: boolean;
  swap?: boolean;
  vram?: boolean;
  proc_vram?: boolean;
  procmem?: boolean;
  procmem_shared?: boolean;
  procmem_virt?: boolean;
  cgroup_mem?: boolean;
  time?: boolean;
  full?: boolean;
  read_cfg?: boolean;
  io_read?: boolean;
  io_write?: boolean;
  gpu_mem_clock?: boolean;
  gpu_core_clock?: boolean;
  gpu_power?: boolean;
  arch?: boolean;
  media_player?: boolean;
  version?: boolean;
  vulkan_driver?: boolean;
  gpu_name?: boolean;
  engine_version?: boolean;
  histogram?: boolean;
  wine?: boolean;
  gpu_load_change?: boolean;
  cpu_load_change?: boolean;
  core_load_change?: boolean;
  graphs?: boolean;
  legacy_layout?: boolean;
  cpu_mhz?: boolean;
  cpu_max_core_load?: boolean;
  frametime?: boolean;
  frame_count?: boolean;
  resolution?: boolean;
  show_fps_limit?: boolean;
  fps_color_change?: boolean;
  custom_text_center?: boolean;
  custom_text?: boolean;
  exec?: boolean;
  vkbasalt?: boolean;
  gamemode?: boolean;
  battery?: boolean;
  battery_icon?: boolean;
  fps_only?: boolean;
  fsr?: boolean;
  mangoapp_steam?: boolean;
  debug?: boolean;
  device_battery_icon?: boolean;
  hide_fsr_sharpness?: boolean;
  fan?: boolean;
  throttling_status?: boolean;
  throttling_status_graph?: boolean;
  fcat?: boolean;
  log_versioning?: boolean;
  horizontal?: boolean;
  horizontal_stretch?: boolean;
  hud_no_margin?: boolean;
  hud_compact?: boolean;
  battery_watt?: boolean;
  battery_time?: boolean;
  exec_name?: boolean;
  trilinear?: boolean;
  bicubic?: boolean;
  retro?: boolean;
  gpu_fan?: boolean;
  gpu_voltage?: boolean;
  engine_short_names?: boolean;
  hide_engine_names?: boolean;
  hide_fps_superscript?: boolean;
  text_outline?: boolean;
  temp_fahrenheit?: boolean;
  dynamic_frame_timing?: boolean;
  duration?: boolean;
  inherit?: boolean;
  hdr?: boolean;
  refresh_rate?: boolean;
  frame_timing_detailed?: boolean;
  winesync?: boolean;
  present_mode?: boolean;
  time_no_label?: boolean;
  display_server?: boolean;
  cpu_efficiency?: boolean;
  gpu_efficiency?: boolean;
  flip_efficiency?: boolean;
  gpu_power_limit?: boolean;
  dx_api?: boolean;
  fps_sampling_period?: number;
  output_folder?: string;
  output_file?: string;
  font_file?: string;
  font_file_text?: string;
  font_glyph_ranges?: string;
  no_small_font?: boolean;
  font_size?: number;
  font_size_text?: number;
  font_size_secondary?: number;
  font_scale?: number;
  font_scale_media_player?: number;
  position?: MangoHudPosition;
  width?: number;
  height?: number;
  no_display?: boolean;
  control?: string;
  fps_limit?: string;
  fps_limit_method?: string;
  vulkan_present_mode?: string;
  vsync?: number;
  gl_vsync?: number;
  gl_size_query?: string;
  gl_bind_framebuffer?: number;
  gl_dont_flip?: boolean;
  toggle_hud?: string;
  toggle_hud_position?: string;
  toggle_preset?: string;
  toggle_fps_limit?: string;
  toggle_logging?: string;
  reset_fps_metrics?: string;
  reload_cfg?: string;
  upload_log?: string;
  upload_logs?: string;
  offset_x?: number;
  offset_y?: number;
  background_alpha?: number;
  time_format?: string;
  cpu_color?: string;
  gpu_color?: string;
  vram_color?: string;
  ram_color?: string;
  engine_color?: string;
  frametime_color?: string;
  background_color?: string;
  io_color?: string;
  text_color?: string;
  wine_color?: string;
  horizontal_separator_color?: string;
  battery_color?: string;
  network_color?: string;
  alpha?: number;
  log_duration?: number;
  pci_dev?: string;
  media_player_name?: string;
  media_player_color?: string;
  media_player_format?: string;
  cpu_text?: string;
  gpu_text?: string;
  log_interval?: number;
  permit_upload?: number;
  benchmark_percentiles?: string;
  help?: boolean;
  gpu_load_value?: string;
  cpu_load_value?: string;
  gpu_load_color?: string;
  cpu_load_color?: string;
  fps_value?: string;
  fps_color?: string;
  cellpadding_y?: number;
  table_columns?: number;
  blacklist?: string;
  autostart_log?: number;
  round_corners?: number;
  fsr_steam_sharpness?: number;
  fcat_screen_edge?: number;
  fcat_overlay_width?: number;
  picmip?: number;
  af?: number;
  text_outline_color?: string;
  text_outline_thickness?: number;
  fps_text?: string;
  device_battery?: string;
  fps_metrics?: string;
  network?: string;
  gpu_list?: string;
  fex_stats?: string;
  ftrace?: string;
  extra?: string[];
};

export type PresetState = {
  enabled: boolean;
  template: string | null;
};

export type PluginState = {
  config_exists: boolean;
  config: MangoHudConfig | null;
  templates: string[];
  presets: PresetState[];
};

export function toggleConfig(state: PluginState, enabled: boolean): PluginState {
  return { ...state, config_exists: enabled };
}

export function togglePreset(state: PluginState, preset: number, enabled: boolean): PluginState {
  if (!Number.isInteger(preset) || preset < 1 || preset > state.presets.length) {
    throw new RangeError(`preset must be between 1 and ${state.presets.length}`);
  }
  const presets = state.presets.map((current, index) =>
    index === preset - 1 ? { enabled, template: enabled ? "None" : null } : current,
  );
  return { ...state, presets };
}

export function selectTemplate(state: PluginState, preset: number, template: string): PluginState {
  if (!Number.isInteger(preset) || preset < 1 || preset > state.presets.length) {
    throw new RangeError(`preset must be between 1 and ${state.presets.length}`);
  }
  const presets = state.presets.map((current, index) =>
    index === preset - 1 ? { ...current, template } : current,
  );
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
