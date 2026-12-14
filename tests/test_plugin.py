import asyncio
import pathlib

from main import DEFAULT_CONFIG, PRESET_COUNT, Plugin


def call(coro):
    return asyncio.run(coro)


def make_plugin(tmp_path):
    return Plugin(mangohud_dir=tmp_path / "MangoHud")


def state_of(plugin):
    return call(plugin.get_state())


def test_default_dir_comes_from_decky_home():
    plugin = Plugin()
    assert plugin.mangohud_dir == pathlib.Path.home() / ".config" / "MangoHud"


def test_state_on_missing_dir_creates_nothing(tmp_path):
    plugin = make_plugin(tmp_path)
    assert state_of(plugin) == {
        "config_exists": False,
        "config": None,
        "presets": [False] * PRESET_COUNT,
    }
    assert not (tmp_path / "MangoHud").exists()


def test_state_reports_parsed_config(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    assert state_of(plugin)["config"] == {
        "fps": True,
        "frametime": True,
        "cpu_temp": True,
        "gpu_temp": True,
        "ram": True,
        "position": "top-left",
        "extra": [],
    }


def test_state_config_is_null_after_disable(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    call(plugin.set_config(False))
    assert state_of(plugin)["config"] is None


def test_enable_config_creates_default(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    conf = tmp_path / "MangoHud" / "MangoHud.conf"
    assert conf.read_text() == DEFAULT_CONFIG
    assert state_of(plugin)["config_exists"] is True


def test_disable_config_removes_file(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    call(plugin.set_config(False))
    assert not (tmp_path / "MangoHud" / "MangoHud.conf").exists()
    assert state_of(plugin)["config_exists"] is False


def test_preset_toggle_lifecycle(tmp_path):
    plugin = make_plugin(tmp_path)
    presets = tmp_path / "MangoHud" / "presets.conf"

    call(plugin.set_preset(5, True))
    call(plugin.set_preset(1, True))
    call(plugin.set_preset(3, True))
    assert presets.read_text() == "[preset 5]\nfps\n\n[preset 1]\nfps\n\n[preset 3]\nfps\n"
    assert state_of(plugin)["presets"] == [True, False, True, False, True]

    call(plugin.set_preset(3, False))
    call(plugin.set_preset(5, False))
    assert presets.read_text() == "[preset 1]\nfps\n"
    assert state_of(plugin)["presets"] == [True, False, False, False, False]

    call(plugin.set_preset(1, False))
    assert not presets.exists()


def test_preset_toggle_creates_missing_dir(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    assert (tmp_path / "MangoHud" / "presets.conf").read_text() == "[preset 1]\nfps\n"


def test_foreign_sections_survive_preset_toggle(tmp_path):
    mangohud_dir = tmp_path / "MangoHud"
    mangohud_dir.mkdir()
    presets = mangohud_dir / "presets.conf"
    presets.write_text("# top comment\n[other]\nram=1\n\n[preset 2]\nfps\ncpu_temp\n# note\n[preset 4]\n")

    plugin = Plugin(mangohud_dir=mangohud_dir)
    call(plugin.set_preset(2, False))
    assert presets.read_text() == "# top comment\n\n[other]\nram=1\n\n[preset 4]\n"


def test_disabling_config_keeps_presets(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    call(plugin.set_preset(2, True))
    call(plugin.set_config(False))

    state = state_of(plugin)
    assert state["config_exists"] is False
    assert state["presets"] == [False, True, False, False, False]
    assert (tmp_path / "MangoHud" / "presets.conf").exists()


def test_preset_state_survives_config_cycle(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    call(plugin.set_preset(1, True))
    call(plugin.set_config(False))
    call(plugin.set_config(True))
    assert state_of(plugin)["presets"] == [True, False, False, False, False]


def test_invalid_preset_number_raises(tmp_path):
    plugin = make_plugin(tmp_path)
    for preset in (0, PRESET_COUNT + 1):
        try:
            call(plugin.set_preset(preset, True))
        except ValueError:
            pass
        else:
            raise AssertionError(f"preset {preset} should be rejected")
