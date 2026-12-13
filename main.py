import pathlib

import decky

DEFAULT_CONFIG = """\
fps
frametime
cpu_temp
gpu_temp
ram
position=top-left
"""

PRESET_BODY = "fps\n"
PRESET_COUNT = 5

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


def presets_present(sections: list[Section]) -> list[bool]:
    headers = {header for header, _ in sections if header is not None}
    return [preset_header(n) in headers for n in range(1, PRESET_COUNT + 1)]


def set_preset_in_sections(sections: list[Section], preset: int, enabled: bool) -> list[Section]:
    validate_preset(preset)
    header = preset_header(preset)
    if enabled and any(existing == header for existing, _ in sections):
        return sections

    kept = [section for section in sections if section[0] != header]
    if enabled:
        kept.append((header, PRESET_BODY.splitlines()))
    return kept


class Plugin:
    def __init__(self, mangohud_dir: str | pathlib.Path | None = None):
        if mangohud_dir is None:
            mangohud_dir = pathlib.Path(decky.DECKY_USER_HOME) / ".config" / "MangoHud"
        self.mangohud_dir = pathlib.Path(mangohud_dir)

    async def _main(self):
        decky.logger.info("MangoHud Configurator loaded")

    async def get_state(self) -> dict:
        return {
            "config_exists": self.config_path.is_file(),
            "presets": presets_present(self._read_sections()),
        }

    async def set_config(self, enabled: bool) -> None:
        if enabled:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            self.config_path.write_text(DEFAULT_CONFIG)
        else:
            self.config_path.unlink(missing_ok=True)

    async def set_preset(self, preset: int, enabled: bool) -> None:
        self._write_sections(set_preset_in_sections(self._read_sections(), preset, enabled))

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
