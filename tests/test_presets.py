"""Presets und Permalink: vollständig, innerhalb der Regler, auf die Schritte eingerastet."""

import pytest

import uaz_constants as C
import uaz_evaluation as ev
import uaz_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_fit_the_controls():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            assert P.snap(spec, value) == value, (name, key, value)


def test_default_preset_equals_the_default_settings():
    assert ev.Settings(**next(iter(C.PRESETS.values()))) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


@pytest.mark.parametrize("key, raw, snapped", [
    ("f_slider", 0.23, 0.25), ("f_slider", 9.0, 0.5), ("p_slider", 0.5512, 0.55), ("chi_slider", -1.0, 0.0),
    ("n_slider", 149, 100), ("n_slider", 10**9, 2000), ("rounds_slider", 700, 500), ("rounds_slider", 10**9, 10000),
    ("seed_input", -3, 0),
])
def test_permalink_values_snap_into_the_controls(key, raw, snapped):
    assert P.snap(P.SETTING_SPECS[key], raw) == pytest.approx(snapped)
