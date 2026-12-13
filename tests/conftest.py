import logging
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if "decky" not in sys.modules:
    decky = types.ModuleType("decky")
    decky.DECKY_USER_HOME = str(pathlib.Path.home())
    decky.logger = logging.getLogger("decky")
    sys.modules["decky"] = decky
