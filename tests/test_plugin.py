import asyncio
import pathlib

import pytest

from main import DEFAULT_CONFIG, PRESET_COUNT, PRESET_TEMPLATES, Plugin


def call(coro):
    return asyncio.run(coro)


def make_plugin(tmp_path):
    return Plugin(mangohud_dir=tmp_path / "MangoHud")


def state_of(plugin):
    return call(plugin.get_state())


def expected_presets(enabled):
    return [
        {"enabled": n in enabled, "template": enabled.get(n)}
        for n in range(1, PRESET_COUNT + 1)
    ]


def test_default_dir_comes_from_decky_home():
    plugin = Plugin()
    assert plugin.mangohud_dir == pathlib.Path.home() / ".config" / "MangoHud"


def test_state_on_missing_dir_creates_nothing(tmp_path):
    plugin = make_plugin(tmp_path)
    assert state_of(plugin) == {
        "config_exists": False,
        "config": None,
        "templates": list(PRESET_TEMPLATES),
        "presets": expected_presets({}),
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
    assert state_of(plugin)["presets"] == expected_presets({1: "None", 3: "None", 5: "None"})

    call(plugin.set_preset(3, False))
    call(plugin.set_preset(5, False))
    assert presets.read_text() == "[preset 1]\nfps\n"
    assert state_of(plugin)["presets"] == expected_presets({1: "None"})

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
    assert state["presets"] == expected_presets({2: "None"})
    assert (tmp_path / "MangoHud" / "presets.conf").exists()


def test_preset_state_survives_config_cycle(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_config(True))
    call(plugin.set_preset(1, True))
    call(plugin.set_config(False))
    call(plugin.set_config(True))
    assert state_of(plugin)["presets"] == expected_presets({1: "None"})


def test_invalid_preset_number_raises(tmp_path):
    plugin = make_plugin(tmp_path)
    for preset in (0, PRESET_COUNT + 1):
        with pytest.raises(ValueError):
            call(plugin.set_preset(preset, True))


def test_preset_template_writes_template_body(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(2, True))
    call(plugin.set_preset_template(2, "Top-right 24h clock"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    body = PRESET_TEMPLATES["Top-right 24h clock"].rstrip("\n")
    assert presets.read_text() == f"[preset 2]\n{body}\n"

    state = state_of(plugin)
    assert state["presets"][1] == {"enabled": True, "template": "Top-right 24h clock"}


def test_preset_template_none_restores_default_body(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(2, True))
    call(plugin.set_preset_template(2, "Top-right 24h clock"))
    call(plugin.set_preset_template(2, "None"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    assert presets.read_text() == "[preset 2]\nfps\n"
    assert state_of(plugin)["presets"][1] == {"enabled": True, "template": "None"}


def test_preset_template_keeps_other_sections(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    call(plugin.set_preset(3, True))
    call(plugin.set_preset_template(1, "Top-right 24h clock"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    text = presets.read_text()
    assert "[preset 3]\nfps\n" in text
    body = PRESET_TEMPLATES["Top-right 24h clock"].rstrip("\n")
    assert f"[preset 1]\n{body}\n" in text


def test_preset_template_custom_body_reports_null(tmp_path):
    mangohud_dir = tmp_path / "MangoHud"
    mangohud_dir.mkdir()
    (mangohud_dir / "presets.conf").write_text("[preset 4]\ncpu_temp\n")

    plugin = Plugin(mangohud_dir=mangohud_dir)
    assert state_of(plugin)["presets"][3] == {"enabled": True, "template": None}


def test_preset_template_unknown_name_raises(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    with pytest.raises(ValueError):
        call(plugin.set_preset_template(1, "nonexistent"))


def test_preset_template_requires_enabled_preset(tmp_path):
    plugin = make_plugin(tmp_path)
    with pytest.raises(ValueError):
        call(plugin.set_preset_template(1, "None"))


def test_templates_listed_in_state(tmp_path):
    plugin = make_plugin(tmp_path)
    assert state_of(plugin)["templates"] == ["Top-right 24h clock"]
