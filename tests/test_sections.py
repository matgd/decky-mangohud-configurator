import pytest

from main import (
    PRESET_BODY,
    PRESET_COUNT,
    PRESET_TEMPLATES,
    apply_preset_template,
    parse_sections,
    preset_states,
    preset_template_name,
    serialize_sections,
    set_preset_in_sections,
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
        {"enabled": False, "template": None}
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


def test_set_preset_adds_section():
    assert set_preset_in_sections([], 1, True) == [("[preset 1]", ["fps"])]


def test_set_preset_appends_after_existing_sections():
    sections = parse_sections("# top\n[other]\nram=1\n")
    assert set_preset_in_sections(sections, 2, True) == [
        (None, ["# top"]),
        ("[other]", ["ram=1"]),
        ("[preset 2]", ["fps"]),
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
    sections = parse_sections("[preset 5]\nfps\n\n[preset 1]\nfps\n")
    assert preset_states(sections) == [
        {"enabled": True, "template": "None"},
        {"enabled": False, "template": None},
        {"enabled": False, "template": None},
        {"enabled": False, "template": None},
        {"enabled": True, "template": "None"},
    ]
    assert preset_states([]) == [{"enabled": False, "template": None}] * PRESET_COUNT


def test_preset_template_name_matches_known_bodies():
    template = PRESET_TEMPLATES["Top-right 24h clock"]
    assert preset_template_name(template.splitlines()) == "Top-right 24h clock"
    assert preset_template_name(PRESET_BODY.splitlines()) == "None"
    assert preset_template_name(["cpu_temp"]) is None


def test_preset_template_name_ignores_whitespace_and_blanks():
    body = PRESET_TEMPLATES["Top-right 24h clock"].splitlines()
    padded = [f"  {line}  " for line in body] + ["", "   "]
    assert preset_template_name(padded) == "Top-right 24h clock"


def test_template_body_resolves_names():
    assert template_body("None") == PRESET_BODY.splitlines()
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
