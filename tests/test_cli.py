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
