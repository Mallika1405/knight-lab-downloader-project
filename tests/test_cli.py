from click.testing import CliRunner
from downloader.cli import main


def test_download_study_dry_run():
    runner = CliRunner()
    result = runner.invoke(main, ["download-study", "ERP021896", "--dry-run"])
    assert result.exit_code == 0
    assert "Study: ERP021896" in result.output
    assert "Dry-run" in result.output
