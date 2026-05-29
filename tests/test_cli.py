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
