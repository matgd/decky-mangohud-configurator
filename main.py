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


class Plugin:
    async def _main(self):
        decky.logger.info("MangoHud Configurator loaded")

    async def get_state(self) -> dict:
        return {
            "config_exists": self._config_path().is_file(),
            "presets": [self._has_preset(n) for n in range(1, PRESET_COUNT + 1)],
        }

    async def set_config(self, enabled: bool) -> None:
        if enabled:
            self._create_config()
        else:
            self._config_path().unlink(missing_ok=True)

    async def set_preset(self, preset: int, enabled: bool) -> None:
        if not 1 <= preset <= PRESET_COUNT:
            raise ValueError(f"preset must be between 1 and {PRESET_COUNT}")

        sections = self._read_sections()
        header = f"[preset {preset}]"
        kept = [section for section in sections if section[0] != header]

        if enabled:
            kept.append((header, [PRESET_BODY]))

        self._write_sections(kept)

    def _create_config(self) -> None:
        path = self._config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_CONFIG)

    def _has_preset(self, preset: int) -> bool:
        header = f"[preset {preset}]"
        return any(section[0] == header for section in self._read_sections())

    def _read_sections(self) -> list:
        path = self._presets_path()
        sections = [(None, [])]
        if not path.is_file():
            return sections

        for line in path.read_text().splitlines():
            stripped = line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                sections.append((stripped, []))
            else:
                sections[-1][1].append(line)

        return sections

    def _write_sections(self, sections: list) -> None:
        path = self._presets_path()
        blocks = []
        for header, lines in sections:
            body = "\n".join(lines).strip("\n")
            if header is not None:
                blocks.append(f"{header}\n{body}" if body else header)
            elif body:
                blocks.append(body)

        if not blocks:
            path.unlink(missing_ok=True)
            return

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n\n".join(blocks) + "\n")

    def _config_path(self) -> pathlib.Path:
        return self._mangohud_dir() / "MangoHud.conf"

    def _presets_path(self) -> pathlib.Path:
        return self._mangohud_dir() / "presets.conf"

    def _mangohud_dir(self) -> pathlib.Path:
        return pathlib.Path(decky.DECKY_USER_HOME) / ".config" / "MangoHud"
