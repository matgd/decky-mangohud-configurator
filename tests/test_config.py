import dataclasses

import pytest

from main import (
    DEFAULT_CONFIG,
    POSITIONS,
    MangoHudConfig,
    config_to_dict,
    param_kind,
    parse_config,
    serialize_config,
)


def fields_of(kind):
    return [
        f.name
        for f in dataclasses.fields(MangoHudConfig())
        if f.name != "extra" and param_kind(f) == kind
    ]


BOOL_FIELDS = fields_of("bool")
INT_FIELDS = fields_of("int")
FLOAT_FIELDS = fields_of("float")
STR_FIELDS = fields_of("str")


def test_param_counts():
    assert len(BOOL_FIELDS) == 103
    assert len(INT_FIELDS) == 18
    assert len(FLOAT_FIELDS) == 10
    assert len(STR_FIELDS) == 56
    assert len(fields_of("position")) == 1


def test_every_param_is_optional():
    config = MangoHudConfig()
    for f in dataclasses.fields(config):
        if f.name != "extra":
            assert getattr(config, f.name) is None
    assert config.extra == []


def test_default_config_is_the_curated_preset():
    assert DEFAULT_CONFIG == "fps\ncpu_temp\ngpu_temp\nram\nframetime\nposition=top-left\n"


def test_unset_fields_are_omitted():
    assert serialize_config(MangoHudConfig()) == ""
    config = parse_config("")
    assert config.fps is None
    assert config.position is None
    assert config.extra == []


def test_config_to_dict_drops_unset_fields():
    assert config_to_dict(MangoHudConfig()) == {"extra": []}
    assert config_to_dict(MangoHudConfig(fps=True)) == {"fps": True, "extra": []}


def test_invalid_position_is_rejected():
    with pytest.raises(ValueError):
        MangoHudConfig(position="middle")


def test_all_positions_are_accepted():
    for position in POSITIONS:
        assert serialize_config(MangoHudConfig(position=position)).endswith(f"position={position}\n")


def test_serialize_writes_only_set_fields():
    config = MangoHudConfig(fps=False, ram=False, position="bottom-center")
    assert serialize_config(config) == "fps=0\nram=0\nposition=bottom-center\n"


def test_serialize_appends_extra_lines():
    config = MangoHudConfig(extra=["# custom", "font_size=24"])
    assert serialize_config(config).endswith("# custom\nfont_size=24\n")


def test_parse_bool_values():
    config = parse_config("fps\nframetime=0\ncpu_temp=1\ngpu_stats=weird")
    assert config.fps is True
    assert config.frametime is False
    assert config.cpu_temp is True
    assert config.gpu_stats is None
    assert config.extra == ["gpu_stats=weird"]


def test_parse_position():
    assert parse_config("position=top-right").position == "top-right"
    assert parse_config("").position is None


def test_parse_rejects_malformed_numbers():
    config = parse_config("font_size=big\nwidth=\nbackground_alpha=x\nfont_size")
    assert config.font_size is None
    assert config.width is None
    assert config.background_alpha is None
    assert config.extra == ["font_size=big", "width=", "background_alpha=x", "font_size"]


def test_parse_keeps_unknown_lines_comments_and_blanks():
    text = "# top\nmade_up_key=24\n\n[not-a-section]\n"
    assert parse_config(text).extra == ["# top", "made_up_key=24", "[not-a-section]"]


def test_parse_position_with_unknown_value_stays_extra():
    config = parse_config("position=middle")
    assert config.position is None
    assert config.extra == ["position=middle"]


def test_io_threshold_values_stay_extra():
    config = parse_config("io_read=100")
    assert config.io_read is None
    assert config.extra == ["io_read=100"]


def test_round_trip_preserves_everything_set():
    text = "fps=0\nframetime\nfont_size=24\nposition=top-center\n# keep\nsome_unknown=1\n"
    config = parse_config(text)
    once = serialize_config(config)
    assert parse_config(once) == config
    assert serialize_config(parse_config(once)) == once


@pytest.mark.parametrize("name", BOOL_FIELDS)
def test_bool_fields_round_trip(name):
    text = serialize_config(MangoHudConfig(**{name: True}))
    assert text == f"{name}\n"
    assert getattr(parse_config(text), name) is True

    text = serialize_config(MangoHudConfig(**{name: False}))
    assert text == f"{name}=0\n"
    assert getattr(parse_config(text), name) is False


@pytest.mark.parametrize("name", INT_FIELDS)
def test_int_fields_round_trip(name):
    text = serialize_config(MangoHudConfig(**{name: 42}))
    assert text == f"{name}=42\n"
    assert getattr(parse_config(text), name) == 42


@pytest.mark.parametrize("name", FLOAT_FIELDS)
def test_float_fields_round_trip(name):
    text = serialize_config(MangoHudConfig(**{name: 0.5}))
    assert text == f"{name}=0.5\n"
    assert getattr(parse_config(text), name) == 0.5


@pytest.mark.parametrize("name", STR_FIELDS)
def test_str_fields_round_trip(name):
    text = serialize_config(MangoHudConfig(**{name: "raw value"}))
    assert text == f"{name}=raw value\n"
    assert getattr(parse_config(text), name) == "raw value"
