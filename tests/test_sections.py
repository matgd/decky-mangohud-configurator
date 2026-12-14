import pytest

from main import (
    NONE_TEMPLATE_BODY,
    POSITIONS,
    PRESET_COUNT,
    PRESET_TEMPLATES,
    add_preset_item,
    apply_preset_template,
    coerce_value,
    default_value,
    find_param,
    parse_sections,
    preset_body_config,
    preset_body_lines,
    preset_items,
    preset_states,
    preset_template_name,
    remove_preset_item,
    serialize_sections,
    set_preset_in_sections,
    set_preset_item,
    template_body,
)


def test_parse_empty_text():
    assert parse_sections("") == []


def test_parse_preamble_without_header():
    assert parse_sections("# comment\n") == [(None, ["# comment"])]


def test_parse_header_and_body():
    assert parse_sections("[preset 1]\nfps\nposition=top-left\n") == [
        ("[preset 1]", ["fps", "position=top-left"])
    ]


def test_parse_header_with_surrounding_whitespace():
    assert parse_sections("  [preset 2]  \nfps\n") == [("[preset 2]", ["fps"])]


def test_parse_keeps_body_lines_verbatim():
    assert parse_sections("[preset 1]\n  indented  \n# note\n") == [
        ("[preset 1]", ["  indented  ", "# note"])
    ]


def test_parse_padded_header_is_not_a_preset():
    sections = parse_sections("[ preset 1 ]\nfps\n")
    assert preset_states(sections) == [
        {"enabled": False, "template": None, "items": []}
    ] * PRESET_COUNT


def test_parse_preamble_multiple_sections_and_blank_lines():
    text = "# top\n[other]\nram=1\n\n[preset 2]\nfps\n"
    assert parse_sections(text) == [
        (None, ["# top"]),
        ("[other]", ["ram=1", ""]),
        ("[preset 2]", ["fps"]),
    ]


def test_serialize_empty():
    assert serialize_sections([]) == ""
    assert serialize_sections([(None, [])]) == ""
    assert serialize_sections(parse_sections("")) == ""


def test_serialize_header_without_body():
    assert serialize_sections([("[preset 3]", [])]) == "[preset 3]\n"


def test_serialize_preamble_only():
    assert serialize_sections([(None, ["# top", ""])]) == "# top\n"


def test_serialize_joins_blocks_with_blank_line():
    sections = [("[preset 1]", ["fps"]), ("[preset 2]", ["ram"])]
    assert serialize_sections(sections) == "[preset 1]\nfps\n\n[preset 2]\nram\n"


def test_serialize_round_trip_is_stable():
    text = "# top\n\n[other]\nram=1\n\n[preset 2]\nfps\ncpu_temp\n"
    once = serialize_sections(parse_sections(text))
    twice = serialize_sections(parse_sections(once))
    assert once == twice


def blank_items():
    return [
        {"key": "fps", "kind": "bool", "value": False},
        {"key": "frame_timing", "kind": "bool", "value": False},
        {"key": "cpu_stats", "kind": "bool", "value": False},
        {"key": "gpu_stats", "kind": "bool", "value": False},
    ]


def test_set_preset_adds_blank_preset():
    assert set_preset_in_sections([], 1, True) == [
        ("[preset 1]", NONE_TEMPLATE_BODY.splitlines())
    ]


def test_set_preset_appends_after_existing_sections():
    sections = parse_sections("# top\n[other]\nram=1\n")
    assert set_preset_in_sections(sections, 2, True) == [
        (None, ["# top"]),
        ("[other]", ["ram=1"]),
        ("[preset 2]", NONE_TEMPLATE_BODY.splitlines()),
    ]


def test_set_preset_enable_is_noop_when_present():
    sections = [("[preset 1]", ["gpu_temp"])]
    assert set_preset_in_sections(sections, 1, True) == sections


def test_set_preset_disable_removes_only_that_section():
    sections = parse_sections("[preset 1]\nfps\n\n[preset 2]\nram\n\n[other]\nx=1\n")
    assert set_preset_in_sections(sections, 2, False) == [
        ("[preset 1]", ["fps", ""]),
        ("[other]", ["x=1"]),
    ]


def test_set_preset_disable_missing_is_noop():
    sections = [("[other]", ["ram=1"])]
    assert set_preset_in_sections(sections, 3, False) == sections


def test_set_preset_invalid_number_raises():
    for preset in (0, -1, PRESET_COUNT + 1):
        with pytest.raises(ValueError):
            set_preset_in_sections([], preset, True)
        with pytest.raises(ValueError):
            set_preset_in_sections([], preset, False)


def test_preset_states_across_all_five():
    blank = NONE_TEMPLATE_BODY
    sections = parse_sections(f"[preset 5]\n{blank}\n[preset 1]\n{blank}")
    assert preset_states(sections) == [
        {"enabled": True, "template": "None", "items": blank_items()},
        {"enabled": False, "template": None, "items": []},
        {"enabled": False, "template": None, "items": []},
        {"enabled": False, "template": None, "items": []},
        {"enabled": True, "template": "None", "items": blank_items()},
    ]
    assert preset_states([]) == [
        {"enabled": False, "template": None, "items": []}
    ] * PRESET_COUNT


def test_empty_preset_body_is_custom():
    sections = parse_sections("[preset 3]\n")
    assert preset_states(sections)[2] == {
        "enabled": True,
        "template": None,
        "items": [],
    }


def test_preset_states_report_items():
    sections = parse_sections("[preset 2]\nfps\nfont_size=24\nposition=top-right\n")
    assert preset_states(sections)[1] == {
        "enabled": True,
        "template": None,
        "items": [
            {"key": "fps", "kind": "bool", "value": True},
            {"key": "font_size", "kind": "float", "value": 24.0},
            {"key": "position", "kind": "position", "value": "top-right"},
        ],
    }


def test_preset_template_name_matches_structurally():
    template = preset_body_config(PRESET_TEMPLATES["Top-right 24h clock"].splitlines())
    assert preset_template_name(template) == "Top-right 24h clock"
    assert (
        preset_template_name(preset_body_config(NONE_TEMPLATE_BODY.splitlines())) == "None"
    )
    assert preset_template_name(preset_body_config([])) is None
    assert preset_template_name(preset_body_config(["cpu_temp"])) is None


def test_preset_template_name_survives_whitespace_and_blanks():
    body = PRESET_TEMPLATES["Top-right 24h clock"].splitlines()
    padded = [f"  {line}  " for line in body] + ["", "   "]
    assert preset_template_name(preset_body_config(padded)) == "Top-right 24h clock"


def test_template_body_resolves_names():
    assert template_body("None") == NONE_TEMPLATE_BODY.splitlines()
    for name in PRESET_TEMPLATES:
        assert template_body(name) == PRESET_TEMPLATES[name].splitlines()
    with pytest.raises(ValueError):
        template_body("nonexistent")


def test_apply_preset_template_replaces_only_target_body():
    body = ["time", "time_no_label"]
    sections = parse_sections("# top\n[preset 1]\nfps\n\n[preset 2]\nram\n")
    result = apply_preset_template(sections, 1, body)
    assert result == [
        (None, ["# top"]),
        ("[preset 1]", ["time", "time_no_label"]),
        ("[preset 2]", ["ram"]),
    ]


def test_apply_preset_template_requires_enabled_preset():
    with pytest.raises(ValueError):
        apply_preset_template([], 2, ["fps"])


def test_apply_preset_template_invalid_number_raises():
    for preset in (0, PRESET_COUNT + 1):
        with pytest.raises(ValueError):
            apply_preset_template([("[preset 1]", ["fps"])], preset, ["fps"])


def test_preset_body_lines_returns_body_or_raises():
    sections = parse_sections("[preset 1]\nfps\n")
    assert preset_body_lines(sections, 1) == ["fps"]
    with pytest.raises(ValueError):
        preset_body_lines(sections, 2)


def test_find_param_rejects_unknown_keys():
    assert find_param("fps").name == "fps"
    with pytest.raises(ValueError):
        find_param("not_a_param")


def test_default_value_per_kind():
    assert default_value(find_param("fps")) is True
    assert default_value(find_param("position")) == "top-left"
    assert default_value(find_param("width")) == 0
    assert default_value(find_param("font_size")) == 0.0
    assert default_value(find_param("fps_limit")) == ""


def test_coerce_value_per_kind():
    assert coerce_value(find_param("fps"), True) is True
    assert coerce_value(find_param("width"), 300) == 300
    assert coerce_value(find_param("font_size"), 24) == 24.0
    assert coerce_value(find_param("fps_limit"), "0,30,60") == "0,30,60"
    assert coerce_value(find_param("position"), "top-right") == "top-right"
    for bad in ("on", 1, None):
        with pytest.raises(ValueError):
            coerce_value(find_param("fps"), bad)
    with pytest.raises(ValueError):
        coerce_value(find_param("position"), "middle")
    with pytest.raises(ValueError):
        coerce_value(find_param("width"), "300")


def enabled_preset(key_values=None):
    key_values = key_values or {}
    body = [f"{key}={value}" for key, value in key_values.items()]
    return parse_sections("[preset 1]\n" + "\n".join(body) + "\n")


def test_add_preset_item_writes_default_value():
    sections = parse_sections("[preset 1]\n")
    result = add_preset_item(sections, 1, "fps")
    assert preset_body_lines(result, 1) == ["fps"]

    result = add_preset_item(sections, 1, "width")
    assert preset_body_lines(result, 1) == ["width=0"]

    result = add_preset_item(sections, 1, "position")
    assert preset_body_lines(result, 1) == ["position=top-left"]


def test_add_preset_item_replaces_conflicting_extra_line():
    sections = parse_sections("[preset 1]\n# note\nfps = 1\n")
    result = add_preset_item(sections, 1, "fps")
    assert preset_body_lines(result, 1) == ["fps", "# note"]


def test_set_preset_item_coerces_and_updates():
    sections = parse_sections("[preset 1]\nfps\nfont_size=24\n")
    result = set_preset_item(sections, 1, "font_size", 32)
    assert preset_body_lines(result, 1) == ["fps", "font_size=32.0"]

    result = set_preset_item(sections, 1, "fps", False)
    assert preset_body_lines(result, 1) == ["fps=0", "font_size=24.0"]


def test_set_preset_item_rejects_invalid_values():
    sections = parse_sections("[preset 1]\n")
    with pytest.raises(ValueError):
        set_preset_item(sections, 1, "width", "300")
    with pytest.raises(ValueError):
        set_preset_item(sections, 1, "position", "middle")
    with pytest.raises(ValueError):
        set_preset_item(sections, 1, "unknown_key", "x")


def test_remove_preset_item_unsets_and_clears_extra():
    sections = parse_sections("[preset 1]\nfps\n# keep\nfont_size=24\n")
    result = remove_preset_item(sections, 1, "fps")
    assert preset_body_lines(result, 1) == ["font_size=24.0", "# keep"]

    result = remove_preset_item(result, 1, "font_size")
    assert preset_body_lines(result, 1) == ["# keep"]


def test_remove_preset_item_unknown_key_raises():
    sections = parse_sections("[preset 1]\n")
    with pytest.raises(ValueError):
        remove_preset_item(sections, 1, "unknown_key")


def test_item_ops_require_enabled_preset():
    for operation in (
        lambda sections: add_preset_item(sections, 1, "fps"),
        lambda sections: set_preset_item(sections, 1, "fps", True),
        lambda sections: remove_preset_item(sections, 1, "fps"),
    ):
        with pytest.raises(ValueError):
            operation(parse_sections("[preset 2]\nfps\n"))


def test_preset_items_uses_declaration_order():
    config = preset_body_config(["position=top-right", "fps"])
    keys = [item["key"] for item in preset_items(config)]
    assert keys.index("fps") < keys.index("position")


def test_positions_tuple_matches_documented_values():
    assert POSITIONS == (
        "top-left",
        "top-right",
        "middle-left",
        "middle-right",
        "bottom-left",
        "bottom-right",
        "top-center",
        "bottom-center",
    )
