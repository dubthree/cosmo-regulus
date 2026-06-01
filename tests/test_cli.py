"""Tests for the cosmo-regulus CLI."""

from pathlib import Path

from cosmo_regulus import cli


def test_pareto_command_creates_artifacts(tmp_path: Path, capsys):
    output_dir = tmp_path / "experiments" / "01-pareto-baseline"
    rc = cli.main(
        [
            "pareto",
            "--site",
            "connecting-ridge",
            "--quality",
            "0.95",
            "--output-dir",
            str(output_dir),
        ]
    )
    assert rc == 0
    assert (output_dir / "result.png").exists()
    assert (output_dir / "points.csv").exists()

    captured = capsys.readouterr()
    assert "Pareto-optimal points" in captured.out


def test_pareto_rejects_quality_above_one(tmp_path: Path, capsys):
    rc = cli.main(
        [
            "pareto",
            "--site",
            "connecting-ridge",
            "--quality",
            "1.5",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert rc == 2
    captured = capsys.readouterr()
    assert "error" in captured.err
    assert "--quality" in captured.err


def test_pareto_rejects_quality_zero(tmp_path: Path, capsys):
    rc = cli.main(
        [
            "pareto",
            "--site",
            "connecting-ridge",
            "--quality",
            "0.0",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert rc == 2
    captured = capsys.readouterr()
    assert "error" in captured.err


def test_pareto_rejects_negative_quality(tmp_path: Path, capsys):
    rc = cli.main(
        [
            "pareto",
            "--site",
            "connecting-ridge",
            "--quality",
            "-1",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert rc == 2
    captured = capsys.readouterr()
    assert "error" in captured.err


def test_sel_command_runs_end_to_end(capsys):
    rc = cli.main(
        [
            "sel",
            "--site",
            "connecting-ridge",
            "--shielding-cm",
            "100",
            "--gpu-count",
            "1000",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "single-event latch-up" in out
    assert "PLACEHOLDER" in out
    assert "availability" in out
    assert "SEL $/M-tokens" in out


def test_sel_command_peak_sep_wipes_availability(capsys):
    """Worst-case peak-SEP heavy-ion flux drives availability to zero (unmitigated)."""
    rc = cli.main(
        [
            "sel",
            "--site",
            "connecting-ridge",
            "--shielding-cm",
            "100",
            "--peak-sep",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "peak SEP" in out
    assert "availability              : 0.000000" in out


def test_sel_command_survivability_lowers_destructive_rate(capsys):
    """High survivability (good mitigation) cuts the destructive rate and SEL cost."""
    cli.main(["sel", "--site", "connecting-ridge", "--shielding-cm", "100"])
    base_out = capsys.readouterr().out

    cli.main(
        [
            "sel",
            "--site",
            "connecting-ridge",
            "--shielding-cm",
            "100",
            "--survivability",
            "0.99",
        ]
    )
    mit_out = capsys.readouterr().out

    def destructive(text: str) -> float:
        for line in text.splitlines():
            if "destructive/device/yr" in line:
                return float(line.split(":")[1].strip())
        raise AssertionError("destructive line not found")

    assert destructive(mit_out) < destructive(base_out)


def test_sel_rejects_bad_survivability(capsys):
    rc = cli.main(
        [
            "sel",
            "--site",
            "connecting-ridge",
            "--survivability",
            "1.5",
        ]
    )
    assert rc == 2
    assert "error" in capsys.readouterr().err
