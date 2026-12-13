import pytest

from main import PRESET_COUNT, parse_sections, presets_present, serialize_sections, set_preset_in_sections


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
    assert presets_present(sections) == [False] * PRESET_COUNT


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


def test_presets_present_across_all_five():
    sections = parse_sections("[preset 5]\nfps\n\n[preset 1]\nfps\n")
    assert presets_present(sections) == [True, False, False, False, True]
    assert presets_present([]) == [False] * PRESET_COUNT
