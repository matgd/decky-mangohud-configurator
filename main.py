import functools
import pathlib
from dataclasses import Field, dataclass, field, fields
from typing import Literal, get_args, get_origin

import decky


def log_rpc_errors(method):
    @functools.wraps(method)
    async def wrapper(self, *args, **kwargs):
        try:
            return await method(self, *args, **kwargs)
        except Exception:
            decky.logger.exception("%s failed", method.__name__)
            raise

    return wrapper


POSITIONS = (
    "top-left",
    "top-right",
    "middle-left",
    "middle-right",
    "bottom-left",
    "bottom-right",
    "top-center",
    "bottom-center",
)

Position = Literal[
    "top-left",
    "top-right",
    "middle-left",
    "middle-right",
    "bottom-left",
    "bottom-right",
    "top-center",
    "bottom-center",
]


@dataclass
class MangoHudConfig:
    fps: bool | None = None
    frame_timing: bool | None = None
    core_load: bool | None = None
    core_bars: bool | None = None
    core_type: bool | None = None
    cpu_temp: bool | None = None
    cpu_custom_temp_sensor: str | None = None
    cpu_power: bool | None = None
    gpu_temp: bool | None = None
    gpu_junction_temp: bool | None = None
    gpu_mem_temp: bool | None = None
    cpu_stats: bool | None = None
    gpu_stats: bool | None = None
    ram: bool | None = None
    ram_temp: bool | None = None
    swap: bool | None = None
    vram: bool | None = None
    proc_vram: bool | None = None
    procmem: bool | None = None
    procmem_shared: bool | None = None
    procmem_virt: bool | None = None
    cgroup_mem: bool | None = None
    time: bool | None = None
    full: bool | None = None
    read_cfg: bool | None = None
    io_read: bool | None = None
    io_write: bool | None = None
    gpu_mem_clock: bool | None = None
    gpu_core_clock: bool | None = None
    gpu_power: bool | None = None
    arch: bool | None = None
    media_player: bool | None = None
    version: bool | None = None
    vulkan_driver: bool | None = None
    gpu_name: bool | None = None
    engine_version: bool | None = None
    histogram: bool | None = None
    wine: bool | None = None
    gpu_load_change: bool | None = None
    cpu_load_change: bool | None = None
    core_load_change: bool | None = None
    graphs: bool | None = None
    legacy_layout: bool | None = None
    cpu_mhz: bool | None = None
    cpu_max_core_load: bool | None = None
    frametime: bool | None = None
    frame_count: bool | None = None
    resolution: bool | None = None
    show_fps_limit: bool | None = None
    fps_color_change: bool | None = None
    custom_text_center: bool | None = None
    custom_text: bool | None = None
    exec: bool | None = None
    vkbasalt: bool | None = None
    gamemode: bool | None = None
    battery: bool | None = None
    battery_icon: bool | None = None
    fps_only: bool | None = None
    fsr: bool | None = None
    mangoapp_steam: bool | None = None
    debug: bool | None = None
    device_battery_icon: bool | None = None
    hide_fsr_sharpness: bool | None = None
    fan: bool | None = None
    throttling_status: bool | None = None
    throttling_status_graph: bool | None = None
    fcat: bool | None = None
    log_versioning: bool | None = None
    horizontal: bool | None = None
    horizontal_stretch: bool | None = None
    hud_no_margin: bool | None = None
    hud_compact: bool | None = None
    battery_watt: bool | None = None
    battery_time: bool | None = None
    exec_name: bool | None = None
    trilinear: bool | None = None
    bicubic: bool | None = None
    retro: bool | None = None
    gpu_fan: bool | None = None
    gpu_voltage: bool | None = None
    engine_short_names: bool | None = None
    hide_engine_names: bool | None = None
    hide_fps_superscript: bool | None = None
    text_outline: bool | None = None
    temp_fahrenheit: bool | None = None
    dynamic_frame_timing: bool | None = None
    duration: bool | None = None
    inherit: bool | None = None
    hdr: bool | None = None
    refresh_rate: bool | None = None
    frame_timing_detailed: bool | None = None
    winesync: bool | None = None
    present_mode: bool | None = None
    time_no_label: bool | None = None
    display_server: bool | None = None
    cpu_efficiency: bool | None = None
    gpu_efficiency: bool | None = None
    flip_efficiency: bool | None = None
    gpu_power_limit: bool | None = None
    dx_api: bool | None = None
    fps_sampling_period: int | None = None
    output_folder: str | None = None
    output_file: str | None = None
    font_file: str | None = None
    font_file_text: str | None = None
    font_glyph_ranges: str | None = None
    no_small_font: bool | None = None
    font_size: float | None = None
    font_size_text: float | None = None
    font_size_secondary: float | None = None
    font_scale: float | None = None
    font_scale_media_player: float | None = None
    position: Position | None = None
    width: int | None = None
    height: int | None = None
    no_display: bool | None = None
    control: str | None = None
    fps_limit: str | None = None
    fps_limit_method: str | None = None
    vulkan_present_mode: str | None = None
    vsync: int | None = None
    gl_vsync: int | None = None
    gl_size_query: str | None = None
    gl_bind_framebuffer: int | None = None
    gl_dont_flip: bool | None = None
    toggle_hud: str | None = None
    toggle_hud_position: str | None = None
    toggle_preset: str | None = None
    toggle_fps_limit: str | None = None
    toggle_logging: str | None = None
    reset_fps_metrics: str | None = None
    reload_cfg: str | None = None
    upload_log: str | None = None
    upload_logs: str | None = None
    offset_x: int | None = None
    offset_y: int | None = None
    background_alpha: float | None = None
    time_format: str | None = None
    cpu_color: str | None = None
    gpu_color: str | None = None
    vram_color: str | None = None
    ram_color: str | None = None
    engine_color: str | None = None
    frametime_color: str | None = None
    background_color: str | None = None
    io_color: str | None = None
    text_color: str | None = None
    wine_color: str | None = None
    horizontal_separator_color: str | None = None
    battery_color: str | None = None
    network_color: str | None = None
    alpha: float | None = None
    log_duration: int | None = None
    pci_dev: str | None = None
    media_player_name: str | None = None
    media_player_color: str | None = None
    media_player_format: str | None = None
    cpu_text: str | None = None
    gpu_text: str | None = None
    log_interval: int | None = None
    permit_upload: int | None = None
    benchmark_percentiles: str | None = None
    help: bool | None = None
    gpu_load_value: str | None = None
    cpu_load_value: str | None = None
    gpu_load_color: str | None = None
    cpu_load_color: str | None = None
    fps_value: str | None = None
    fps_color: str | None = None
    cellpadding_y: float | None = None
    table_columns: int | None = None
    blacklist: str | None = None
    autostart_log: int | None = None
    round_corners: int | None = None
    fsr_steam_sharpness: float | None = None
    fcat_screen_edge: int | None = None
    fcat_overlay_width: int | None = None
    picmip: int | None = None
    af: int | None = None
    text_outline_color: str | None = None
    text_outline_thickness: float | None = None
    fps_text: str | None = None
    device_battery: str | None = None
    fps_metrics: str | None = None
    network: str | None = None
    gpu_list: str | None = None
    fex_stats: str | None = None
    ftrace: str | None = None
    extra: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.position is not None and self.position not in POSITIONS:
            raise ValueError(f"position must be one of: {', '.join(POSITIONS)}")


def param_kind(param: Field) -> str:
    args = get_args(param.type)
    underlying = args[0] if args else param.type
    if underlying is bool:
        return "bool"
    if underlying is int:
        return "int"
    if underlying is float:
        return "float"
    if get_origin(underlying) is Literal:
        return "position"
    return "str"


def parse_config(text: str) -> MangoHudConfig:
    config = MangoHudConfig()
    known = {f.name: f for f in fields(config) if f.name != "extra"}

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        key, sep, value = line.partition("=")
        param = known.get(key)
        if param is None:
            config.extra.append(raw)
            continue

        kind = param_kind(param)
        if kind == "bool":
            if not sep:
                setattr(config, key, True)
            elif value in ("0", "1"):
                setattr(config, key, value == "1")
            else:
                config.extra.append(raw)
        elif kind == "position":
            if sep and value in POSITIONS:
                config.position = value
            else:
                config.extra.append(raw)
        elif not sep:
            config.extra.append(raw)
        elif kind == "int":
            try:
                setattr(config, key, int(value))
            except ValueError:
                config.extra.append(raw)
        elif kind == "float":
            try:
                setattr(config, key, float(value))
            except ValueError:
                config.extra.append(raw)
        else:
            setattr(config, key, value)

    return config


def serialize_config(config: MangoHudConfig) -> str:
    lines = []
    for param in fields(config):
        if param.name == "extra":
            continue
        value = getattr(config, param.name)
        if value is None:
            continue
        if value is True:
            lines.append(param.name)
        elif value is False:
            lines.append(f"{param.name}=0")
        else:
            lines.append(f"{param.name}={value}")
    lines.extend(config.extra)

    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def config_to_dict(config: MangoHudConfig) -> dict:
    return {
        param.name: getattr(config, param.name)
        for param in fields(config)
        if getattr(config, param.name) is not None
    }


PRESET_COUNT = 5

NONE_TEMPLATE_BODY = """\
cpu_stats=0
gpu_stats=0
frame_timing=0
fps=0
"""

PRESET_TEMPLATES = {
    "Top-right 24h clock": """\
alpha=0.6
background_alpha=0
time_format=%H:%M
offset_y=-6
offset_x=233
position=top-right
cpu_stats=0
gpu_stats=0
frame_timing=0
fps=0
width=300
time
time_no_label
""",
}

Section = tuple[str | None, list[str]]


def validate_preset(preset: int) -> None:
    if not 1 <= preset <= PRESET_COUNT:
        raise ValueError(f"preset must be between 1 and {PRESET_COUNT}")


def preset_header(preset: int) -> str:
    return f"[preset {preset}]"


def parse_sections(text: str) -> list[Section]:
    sections: list[Section] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            sections.append((stripped, []))
        elif sections:
            sections[-1][1].append(line)
        else:
            sections.append((None, [line]))
    return sections


def serialize_sections(sections: list[Section]) -> str:
    blocks = []
    for header, lines in sections:
        body = "\n".join(lines).strip("\n")
        if header is not None:
            blocks.append(f"{header}\n{body}" if body else header)
        elif body:
            blocks.append(body)

    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"


def set_preset_in_sections(sections: list[Section], preset: int, enabled: bool) -> list[Section]:
    validate_preset(preset)
    header = preset_header(preset)
    if enabled and any(existing == header for existing, _ in sections):
        return sections

    kept = [section for section in sections if section[0] != header]
    if enabled:
        kept.append((header, NONE_TEMPLATE_BODY.splitlines()))
    return kept


def preset_body_lines(sections: list[Section], preset: int) -> list[str]:
    validate_preset(preset)
    header = preset_header(preset)
    for existing, lines in sections:
        if existing == header:
            return lines
    raise ValueError(f"preset {preset} is not enabled")


def apply_preset_template(sections: list[Section], preset: int, body: list[str]) -> list[Section]:
    validate_preset(preset)
    header = preset_header(preset)
    if not any(existing == header for existing, _ in sections):
        raise ValueError(f"preset {preset} is not enabled")

    return [
        (header, body) if existing == header else (existing, lines)
        for existing, lines in sections
    ]


def preset_body_config(body_lines: list[str]) -> MangoHudConfig:
    return parse_config("\n".join(body_lines))


def config_body_lines(config: MangoHudConfig) -> list[str]:
    return serialize_config(config).splitlines()


def preset_template_name(config: MangoHudConfig) -> str | None:
    none_config = preset_body_config(NONE_TEMPLATE_BODY.splitlines())
    if config == none_config:
        return "None"
    for name, body in PRESET_TEMPLATES.items():
        if config == preset_body_config(body.splitlines()):
            return name
    return None


def preset_items(config: MangoHudConfig) -> list[dict]:
    items = []
    for param in fields(config):
        if param.name == "extra":
            continue
        value = getattr(config, param.name)
        if value is None:
            continue
        items.append({"key": param.name, "kind": param_kind(param), "value": value})
    return items


def preset_states(sections: list[Section]) -> list[dict]:
    states = []
    for preset in range(1, PRESET_COUNT + 1):
        header = preset_header(preset)
        body = next((lines for existing, lines in sections if existing == header), None)
        if body is None:
            states.append({"enabled": False, "template": None, "items": []})
            continue
        config = preset_body_config(body)
        states.append(
            {
                "enabled": True,
                "template": preset_template_name(config),
                "items": preset_items(config),
            }
        )
    return states


def param_kinds() -> dict:
    return {
        param.name: param_kind(param)
        for param in fields(MangoHudConfig())
        if param.name != "extra"
    }


def find_param(key: str) -> Field:
    for param in fields(MangoHudConfig()):
        if param.name == key:
            return param
    raise ValueError(f"unknown parameter: {key}")


def default_value(param: Field) -> bool | int | float | str:
    kind = param_kind(param)
    if kind == "bool":
        return True
    if kind == "position":
        return "top-left"
    if kind == "int":
        return 0
    if kind == "float":
        return 0.0
    return ""


def coerce_value(param: Field, value: bool | int | float | str) -> bool | int | float | str:
    kind = param_kind(param)
    if kind == "bool":
        if isinstance(value, bool):
            return value
    elif kind == "int":
        if isinstance(value, int) and not isinstance(value, bool):
            return value
    elif kind == "float":
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
    elif kind == "position":
        if value in POSITIONS:
            return value
    else:
        return str(value)
    raise ValueError(f"invalid value for {param.name}: {value!r}")


def _without_extra_key(config: MangoHudConfig, key: str) -> MangoHudConfig:
    config.extra = [
        line
        for line in config.extra
        if line.strip().partition("=")[0].strip() != key
    ]
    return config


def add_preset_item(sections: list[Section], preset: int, key: str) -> list[Section]:
    param = find_param(key)
    config = preset_body_config(preset_body_lines(sections, preset))
    _without_extra_key(config, key)
    setattr(config, key, default_value(param))
    return apply_preset_template(sections, preset, config_body_lines(config))


def set_preset_item(sections: list[Section], preset: int, key: str, value) -> list[Section]:
    param = find_param(key)
    config = preset_body_config(preset_body_lines(sections, preset))
    _without_extra_key(config, key)
    setattr(config, key, coerce_value(param, value))
    return apply_preset_template(sections, preset, config_body_lines(config))


def remove_preset_item(sections: list[Section], preset: int, key: str) -> list[Section]:
    find_param(key)
    config = preset_body_config(preset_body_lines(sections, preset))
    setattr(config, key, None)
    _without_extra_key(config, key)
    return apply_preset_template(sections, preset, config_body_lines(config))


def template_body(template: str) -> list[str]:
    if template == "None":
        return NONE_TEMPLATE_BODY.splitlines()
    if template not in PRESET_TEMPLATES:
        raise ValueError(f"unknown template: {template}")
    return PRESET_TEMPLATES[template].splitlines()


class Plugin:
    def __init__(self, mangohud_dir: str | pathlib.Path | None = None):
        if mangohud_dir is None:
            mangohud_dir = pathlib.Path(decky.DECKY_USER_HOME) / ".config" / "MangoHud"
        self.mangohud_dir = pathlib.Path(mangohud_dir)

    async def _main(self):
        decky.logger.info("MangoHud Configurator loaded")

    @log_rpc_errors
    async def get_state(self) -> dict:
        config = None
        if self.config_path.is_file():
            config = config_to_dict(parse_config(self.config_path.read_text()))
        sections = self._read_sections()
        return {
            "config": config,
            "templates": list(PRESET_TEMPLATES),
            "param_kinds": param_kinds(),
            "presets": preset_states(sections),
        }

    @log_rpc_errors
    async def set_preset(self, preset: int, enabled: bool) -> None:
        self._write_sections(set_preset_in_sections(self._read_sections(), preset, enabled))

    @log_rpc_errors
    async def set_preset_template(self, preset: int, template: str) -> None:
        sections = self._read_sections()
        body = template_body(template)
        self._write_sections(apply_preset_template(sections, preset, body))

    @log_rpc_errors
    async def add_preset_item(self, preset: int, key: str) -> None:
        self._write_sections(add_preset_item(self._read_sections(), preset, key))

    @log_rpc_errors
    async def set_preset_item(self, preset: int, key: str, value) -> None:
        self._write_sections(set_preset_item(self._read_sections(), preset, key, value))

    @log_rpc_errors
    async def remove_preset_item(self, preset: int, key: str) -> None:
        self._write_sections(remove_preset_item(self._read_sections(), preset, key))

    @property
    def config_path(self) -> pathlib.Path:
        return self.mangohud_dir / "MangoHud.conf"

    @property
    def presets_path(self) -> pathlib.Path:
        return self.mangohud_dir / "presets.conf"

    def _read_sections(self) -> list[Section]:
        if not self.presets_path.is_file():
            return []
        return parse_sections(self.presets_path.read_text())

    def _write_sections(self, sections: list[Section]) -> None:
        text = serialize_sections(sections)
        if not text:
            self.presets_path.unlink(missing_ok=True)
            return
        self.presets_path.parent.mkdir(parents=True, exist_ok=True)
        self.presets_path.write_text(text)
