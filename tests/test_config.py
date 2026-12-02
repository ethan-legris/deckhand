import pytest

from deckhand.config import Config, ConfigError, load_config, parse_config


def test_empty_config_gives_defaults():
    assert parse_config({}) == Config()


def test_full_config():
    config = parse_config(
        {
            "general": {"log_level": "debug", "brightness": 40},
            "devices": {"global_serial": "ABC"},
            "apps": {"pinned": ["discord", "steam"]},
        }
    )
    assert config.general.log_level == "DEBUG"
    assert config.general.brightness == 40
    assert config.devices.global_serial == "ABC" and config.devices.contextual_serial is None
    assert config.pinned == ("discord", "steam")


@pytest.mark.parametrize(
    "data",
    [
        {"nope": {}},
        {"general": {"brightnes": 10}},
        {"general": {"brightness": 101}},
        {"general": {"brightness": True}},
        {"general": {"log_level": "LOUD"}},
        {"devices": {"global_serial": 5}},
        {"apps": {"pinned": "discord"}},
        {"general": "oops"},
    ],
)
def test_invalid_configs_raise_config_error(data):
    with pytest.raises(ConfigError):
        parse_config(data)


def test_load_from_file(tmp_path):
    path = tmp_path / "c.toml"
    path.write_text('[apps]\npinned = ["discord"]\n', encoding="utf-8")
    assert load_config(path).pinned == ("discord",)


def test_missing_explicit_file_is_an_error(tmp_path):
    with pytest.raises(ConfigError):
        load_config(tmp_path / "absent.toml")


def test_invalid_toml_is_reported(tmp_path):
    path = tmp_path / "c.toml"
    path.write_text("[general\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(path)
