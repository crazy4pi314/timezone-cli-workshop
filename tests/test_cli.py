"""Tests for timezone-cli."""

from click.testing import CliRunner
from timezone_cli.cli import cli


runner = CliRunner()


class TestNowCommand:
    """Tests for the 'now' command."""

    def test_now_utc(self):
        """now command works with UTC."""
        result = runner.invoke(cli, ["now", "UTC"])
        assert result.exit_code == 0
        assert "UTC" in result.output

    def test_now_named_timezone(self):
        """now command works with named timezones."""
        result = runner.invoke(cli, ["now", "US/Eastern"])
        assert result.exit_code == 0
        assert "US/Eastern" in result.output

    def test_now_ambiguous_abbreviation(self):
        """BUG 4: now command should handle abbreviations like CST gracefully."""
        result = runner.invoke(cli, ["now", "CST"])
        # Should give a helpful error, not a raw traceback
        assert result.exit_code == 0 or "not found" in result.output.lower()
        assert "Traceback" not in result.output


class TestConvertCommand:
    """Tests for the 'convert' command."""

    def test_convert_basic(self):
        """Basic conversion between two timezones."""
        result = runner.invoke(cli, ["convert", "12:00", "UTC", "US/Eastern"])
        assert result.exit_code == 0
        assert "Time Conversion" in result.output

    def test_convert_dst_aware(self):
        """BUG 2: Convert should handle DST correctly.

        Converting 12:00 from US/Eastern to UTC:
        - In EST (winter): should get 17:00 UTC (EST = UTC-5)
        - In EDT (summer): should get 16:00 UTC (EDT = UTC-4)
        Due to the replace() bug, pytz returns LMT offsets (e.g., -4:56:02)
        instead of standard offsets, producing times like 16:56:02.
        """
        result = runner.invoke(cli, ["convert", "12:00", "US/Eastern", "UTC"])
        assert result.exit_code == 0
        output = result.output
        # The UTC time should be a whole hour (:00:00 seconds).
        # The LMT bug causes non-zero minutes/seconds in the result.
        lines = output.split("\n")
        utc_line = [l for l in lines if "UTC" in l and ":" in l]
        assert len(utc_line) > 0
        # Extract time from the UTC side — should be HH:00:00
        import re
        times = re.findall(r"\d{2}:\d{2}:\d{2}", utc_line[0])
        assert len(times) > 0
        utc_time = times[-1]  # last time on the line is the target
        assert utc_time.endswith(":00:00"), (
            f"Expected whole-hour UTC time, got {utc_time} "
            f"(likely LMT offset bug from replace() instead of localize())"
        )

    def test_convert_invalid_time(self):
        """BUG 5: Should show a friendly error for invalid time input."""
        result = runner.invoke(cli, ["convert", "banana", "UTC", "US/Eastern"])
        # Should show a user-friendly error message, not crash silently
        assert result.exit_code != 0
        assert "invalid" in result.output.lower() or "error" in result.output.lower(), (
            "Expected a user-friendly error message for invalid time input, "
            f"but got exit_code={result.exit_code} with output: {result.output!r}"
        )


class TestListCommand:
    """Tests for the 'list' command."""

    def test_list_all(self):
        """List all timezones."""
        result = runner.invoke(cli, ["list"])
        assert result.exit_code == 0
        assert "Timezones" in result.output

    def test_list_search_exact_case(self):
        """Search with correct case works."""
        result = runner.invoke(cli, ["list", "America"])
        assert result.exit_code == 0
        assert "America" in result.output

    def test_list_search_case_insensitive(self):
        """BUG 3: Search should be case-insensitive."""
        result = runner.invoke(cli, ["list", "america"])
        assert result.exit_code == 0
        # Should still find America/* timezones
        assert "America" in result.output


class TestDiffCommand:
    """Tests for the 'diff' command."""

    def test_diff_same_timezone(self):
        """Diff between the same timezone should be 0 hours."""
        result = runner.invoke(cli, ["diff", "UTC", "UTC"])
        assert result.exit_code == 0
        assert "0.0h" in result.output

    def test_diff_known_offset(self):
        """BUG 1: US/Eastern to US/Pacific should be exactly 3.0h difference."""
        result = runner.invoke(cli, ["diff", "US/Eastern", "US/Pacific"])
        assert result.exit_code == 0
        assert "3.0h" in result.output

    def test_diff_display_format(self):
        """Diff command should show both times and offset."""
        result = runner.invoke(cli, ["diff", "UTC", "Asia/Tokyo"])
        assert result.exit_code == 0
        assert "Time Difference" in result.output
        assert "UTC" in result.output
        assert "Asia/Tokyo" in result.output
