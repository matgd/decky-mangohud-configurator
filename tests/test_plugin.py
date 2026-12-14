import asyncio
import pathlib

import pytest

from main import (
    NONE_TEMPLATE_BODY,
    PRESET_COUNT,
    PRESET_TEMPLATES,
    Plugin,
    param_kinds,
)


def call(coro):
    return asyncio.run(coro)


def make_plugin(tmp_path):
    return Plugin(mangohud_dir=tmp_path / "MangoHud")


def state_of(plugin):
    return call(plugin.get_state())


BLANK_ITEMS = [
    {"key": "fps", "kind": "bool", "value": False},
    {"key": "frame_timing", "kind": "bool", "value": False},
    {"key": "cpu_stats", "kind": "bool", "value": False},
    {"key": "gpu_stats", "kind": "bool", "value": False},
]


def expected_presets(enabled, items=None):
    items = items or {}
    return [
        {
            "enabled": n in enabled,
            "template": enabled.get(n),
            "items": items.get(
                n,
                BLANK_ITEMS if n in enabled and enabled.get(n) == "None" else [],
            ),
        }
        for n in range(1, PRESET_COUNT + 1)
    ]


def test_default_dir_comes_from_decky_home():
    plugin = Plugin()
    assert plugin.mangohud_dir == pathlib.Path.home() / ".config" / "MangoHud"


def test_state_on_missing_dir_creates_nothing(tmp_path):
    plugin = make_plugin(tmp_path)
    assert state_of(plugin) == {
        "config": None,
        "templates": list(PRESET_TEMPLATES),
        "param_kinds": param_kinds(),
        "presets": expected_presets({}),
    }
    assert not (tmp_path / "MangoHud").exists()


def test_state_reports_parsed_config(tmp_path):
    mangohud_dir = tmp_path / "MangoHud"
    mangohud_dir.mkdir()
    (mangohud_dir / "MangoHud.conf").write_text(
        "fps\nframetime\ncpu_temp\ngpu_temp\nram\nposition=top-left\n"
    )
    plugin = Plugin(mangohud_dir=mangohud_dir)
    assert state_of(plugin)["config"] == {
        "fps": True,
        "frametime": True,
        "cpu_temp": True,
        "gpu_temp": True,
        "ram": True,
        "position": "top-left",
        "extra": [],
    }


def test_preset_toggle_lifecycle(tmp_path):
    plugin = make_plugin(tmp_path)
    presets = tmp_path / "MangoHud" / "presets.conf"

    blank = NONE_TEMPLATE_BODY
    call(plugin.set_preset(5, True))
    call(plugin.set_preset(1, True))
    call(plugin.set_preset(3, True))
    assert presets.read_text() == (
        f"[preset 5]\n{blank}\n[preset 1]\n{blank}\n[preset 3]\n{blank}"
    )
    assert state_of(plugin)["presets"] == expected_presets({1: "None", 3: "None", 5: "None"})

    call(plugin.set_preset(3, False))
    call(plugin.set_preset(5, False))
    assert presets.read_text() == f"[preset 1]\n{blank}"
    assert state_of(plugin)["presets"] == expected_presets({1: "None"})

    call(plugin.set_preset(1, False))
    assert not presets.exists()


def test_preset_toggle_creates_missing_dir(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    assert (tmp_path / "MangoHud" / "presets.conf").read_text() == (
        f"[preset 1]\n{NONE_TEMPLATE_BODY}"
    )


def test_foreign_sections_survive_preset_toggle(tmp_path):
    mangohud_dir = tmp_path / "MangoHud"
    mangohud_dir.mkdir()
    presets = mangohud_dir / "presets.conf"
    presets.write_text("# top comment\n[other]\nram=1\n\n[preset 2]\nfps\ncpu_temp\n# note\n[preset 4]\n")

    plugin = Plugin(mangohud_dir=mangohud_dir)
    call(plugin.set_preset(2, False))
    assert presets.read_text() == "# top comment\n\n[other]\nram=1\n\n[preset 4]\n"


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
    assert state["presets"][1]["enabled"] is True
    assert state["presets"][1]["template"] == "Top-right 24h clock"


def test_preset_template_none_restores_default_body(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(2, True))
    call(plugin.set_preset_template(2, "Top-right 24h clock"))
    call(plugin.set_preset_template(2, "None"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    assert presets.read_text() == f"[preset 2]\n{NONE_TEMPLATE_BODY}"
    assert state_of(plugin)["presets"][1] == expected_presets({2: "None"})[1]


def test_preset_template_keeps_other_sections(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    call(plugin.set_preset(3, True))
    call(plugin.set_preset_template(1, "Top-right 24h clock"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    text = presets.read_text()
    assert f"[preset 3]\n{NONE_TEMPLATE_BODY}" in text
    body = PRESET_TEMPLATES["Top-right 24h clock"].rstrip("\n")
    assert f"[preset 1]\n{body}\n" in text


def test_preset_template_custom_body_reports_null(tmp_path):
    mangohud_dir = tmp_path / "MangoHud"
    mangohud_dir.mkdir()
    (mangohud_dir / "presets.conf").write_text("[preset 4]\ncpu_temp\n")

    plugin = Plugin(mangohud_dir=mangohud_dir)
    assert state_of(plugin)["presets"][3] == {
        "enabled": True,
        "template": None,
        "items": [{"key": "cpu_temp", "kind": "bool", "value": True}],
    }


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


def test_param_kinds_cover_all_params(tmp_path):
    plugin = make_plugin(tmp_path)
    kinds = state_of(plugin)["param_kinds"]
    assert len(kinds) == 188
    assert kinds["fps"] == "bool"
    assert kinds["font_size"] == "float"
    assert kinds["width"] == "int"
    assert kinds["position"] == "position"
    assert kinds["fps_limit"] == "str"


def test_add_preset_item(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    call(plugin.add_preset_item(1, "time"))
    call(plugin.add_preset_item(1, "width"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    assert presets.read_text() == (
        "[preset 1]\nfps=0\nframe_timing=0\ncpu_stats=0\ngpu_stats=0\ntime\nwidth=0\n"
    )

    items = state_of(plugin)["presets"][0]["items"]
    assert items == BLANK_ITEMS[:4] + [
        {"key": "time", "kind": "bool", "value": True},
        {"key": "width", "kind": "int", "value": 0},
    ]


def test_set_preset_item_value(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    call(plugin.add_preset_item(1, "time"))
    call(plugin.set_preset_item(1, "time", False))
    call(plugin.set_preset_item(1, "fps_limit", "0,30,60"))
    call(plugin.set_preset_item(1, "position", "bottom-center"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    assert presets.read_text() == (
        "[preset 1]\nfps=0\nframe_timing=0\ncpu_stats=0\ngpu_stats=0\n"
        "time=0\nposition=bottom-center\nfps_limit=0,30,60\n"
    )


def test_remove_preset_item(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    call(plugin.add_preset_item(1, "time"))
    call(plugin.remove_preset_item(1, "time"))

    presets = tmp_path / "MangoHud" / "presets.conf"
    assert presets.read_text() == (
        "[preset 1]\nfps=0\nframe_timing=0\ncpu_stats=0\ngpu_stats=0\n"
    )
    assert state_of(plugin)["presets"][0]["items"] == BLANK_ITEMS


def test_item_ops_require_enabled_preset(tmp_path):
    plugin = make_plugin(tmp_path)
    for operation in (
        lambda: plugin.add_preset_item(1, "time"),
        lambda: plugin.set_preset_item(1, "time", True),
        lambda: plugin.remove_preset_item(1, "time"),
    ):
        with pytest.raises(ValueError):
            call(operation())


def test_item_ops_reject_unknown_keys(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    with pytest.raises(ValueError):
        call(plugin.add_preset_item(1, "not_a_param"))
    with pytest.raises(ValueError):
        call(plugin.set_preset_item(1, "not_a_param", "x"))
    with pytest.raises(ValueError):
        call(plugin.remove_preset_item(1, "not_a_param"))


def test_set_preset_item_rejects_invalid_values(tmp_path):
    plugin = make_plugin(tmp_path)
    call(plugin.set_preset(1, True))
    with pytest.raises(ValueError):
        call(plugin.set_preset_item(1, "width", "300"))
    with pytest.raises(ValueError):
        call(plugin.set_preset_item(1, "position", "middle"))
    with pytest.raises(ValueError):
        call(plugin.set_preset_item(1, "fps", 1))
