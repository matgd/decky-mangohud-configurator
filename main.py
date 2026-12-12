import asyncio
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


class Plugin:
    async def _main(self):
        decky.logger.info("MangoHud Configurator loaded")

    async def get_config(self) -> dict:
        path = self._config_path()
        return {
            "path": str(path),
            "exists": path.is_file(),
        }

    async def create_config(self) -> None:
        path = self._config_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_CONFIG)

    async def delete_config(self) -> None:
        self._config_path().unlink(missing_ok=True)

    def _config_path(self) -> pathlib.Path:
        return pathlib.Path(decky.DECKY_USER_HOME) / ".config" / "MangoHud" / "MangoHud.conf"
