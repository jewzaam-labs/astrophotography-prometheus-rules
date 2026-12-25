import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import cull  # noqa: E402

GOOD = "img_STARS_120_RMSAC_0.5_x.fits"
BAD_RMSAC = "img_STARS_120_RMSAC_2.5_x.fits"
FEW_STARS = "img_STARS_5_RMSAC_0.5_x.fits"


def test_parse_metrics():
    assert cull.parse_metrics(GOOD) == (120, 0.5)


@pytest.mark.parametrize("name", ["plain.fits", "a_STARS_3_.fits", "a_RMSAC_1.0_.fits", "a_STARS_3_RMSAC_1.2.3_.fits"])
def test_parse_metrics_mismatch(name):
    assert cull.parse_metrics(name) is None


def test_should_reject_boundaries():
    assert not cull.should_reject(10, 1.0, 10, 1.0)
    assert cull.should_reject(9, 1.0, 10, 1.0)
    assert cull.should_reject(10, 1.1, 10, 1.0)


def test_main_moves_rejects_and_survives_bad_names(tmp_path, monkeypatch, capsys):
    src = tmp_path / "src"
    src.mkdir()
    for name in (GOOD, BAD_RMSAC, FEW_STARS, "odd.fits"):
        (src / name).write_text("x")
    monkeypatch.chdir(src)
    monkeypatch.setattr("builtins.input", lambda _: "10")
    assert cull.main(["--rejectdir", str(tmp_path / "rej")]) == cull.EXIT_SUCCESS
    assert sorted(os.listdir(src)) == sorted([GOOD, "odd.fits"])
    assert "odd.fits" in capsys.readouterr().err
    assert (tmp_path / "rej").exists()


def test_bad_star_input_skips_directory(tmp_path, monkeypatch):
    (tmp_path / BAD_RMSAC).write_text("x")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("builtins.input", lambda _: "abc")
    cull.main(["--rejectdir", str(tmp_path.parent / "rej2")])
    assert (tmp_path / BAD_RMSAC).exists()


def test_rejectdir_is_required():
    with pytest.raises(SystemExit):
        cull.main([])
