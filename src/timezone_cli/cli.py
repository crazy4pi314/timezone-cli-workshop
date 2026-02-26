"""CLI entry point for timezone-cli."""

from datetime import datetime

import click
import pytz
from rich.console import Console
from rich.table import Table

console = Console()


@click.group()
@click.version_option(package_name="timezone-cli")
def cli():
    """🕐 timezone-cli — a simple timezone conversion tool."""
    pass


@cli.command()
@click.argument("timezone", default="UTC")
def now(timezone):
    """Show the current time in a given timezone.

    Examples:
        timezone-cli now US/Eastern
        timezone-cli now Europe/London
        timezone-cli now CST
    """
    # BUG 4: Doesn't handle ambiguous abbreviations like "CST" gracefully.
    # pytz.timezone("CST") raises UnknownTimeZoneError — no fallback or
    # helpful message, just a raw traceback.
    tz = pytz.timezone(timezone)
    current = datetime.now(tz)

    table = Table(title="Current Time")
    table.add_column("Timezone", style="cyan")
    table.add_column("Time", style="green")
    table.add_column("UTC Offset", style="yellow")

    offset = current.strftime("%z")
    table.add_row(timezone, current.strftime("%Y-%m-%d %H:%M:%S"), offset)
    console.print(table)


@cli.command()
@click.argument("time_str")
@click.argument("from_tz")
@click.argument("to_tz")
def convert(time_str, from_tz, to_tz):
    """Convert a time from one timezone to another.

    TIME_STR should be in HH:MM or HH:MM:SS format (24-hour).

    Examples:
        timezone-cli convert 14:30 US/Eastern Europe/London
        timezone-cli convert 09:00:00 Asia/Tokyo US/Pacific
    """
    try:
        parts = time_str.split(":")
        hour, minute = int(parts[0]), int(parts[1])
        second = int(parts[2]) if len(parts) > 2 else 0
        source_tz = pytz.timezone(from_tz)
        target_tz = pytz.timezone(to_tz)
        # BUG 2: Uses datetime.replace(tzinfo=...) instead of localize().
        # This silently gives WRONG results for timezones with DST because
        # replace() doesn't account for DST offsets — it uses LMT (Local Mean Time).
        today = datetime.now().date()
        naive_dt = datetime(today.year, today.month, today.day, hour, minute, second)
    except (ValueError, IndexError):
        click.echo(
            f"Error: Invalid time format '{time_str}'. Please use HH:MM or "
            f"HH:MM:SS format (24-hour). Example: 14:30 or 09:00:00"
        )
        raise SystemExit(1)
    source_dt = naive_dt.replace(tzinfo=source_tz)

    target_dt = source_dt.astimezone(target_tz)

    table = Table(title="Time Conversion")
    table.add_column("From", style="cyan")
    table.add_column("To", style="green")
    table.add_row(
        f"{source_dt.strftime('%H:%M:%S')} ({from_tz})",
        f"{target_dt.strftime('%H:%M:%S')} ({to_tz})",
    )
    console.print(table)


@cli.command(name="list")
@click.argument("search", default="")
def list_timezones(search):
    """List available timezones, optionally filtered by a search term.

    Examples:
        timezone-cli list
        timezone-cli list america
        timezone-cli list europe
    """
    all_zones = pytz.all_timezones_set

    if search:
        # BUG 3: Case-sensitive search — searching "america" won't find
        # "America/New_York". Should use case-insensitive matching.
        filtered = sorted(tz for tz in all_zones if search in tz)
    else:
        filtered = sorted(all_zones)

    if not filtered:
        console.print(f"[red]No timezones found matching '{search}'[/red]")
        return

    table = Table(title=f"Timezones ({len(filtered)} found)")
    table.add_column("Timezone", style="cyan")

    for tz in filtered:
        table.add_row(tz)

    console.print(table)


@cli.command()
@click.argument("tz1")
@click.argument("tz2")
def diff(tz1, tz2):
    """Show the time difference between two timezones.

    Examples:
        timezone-cli diff US/Eastern US/Pacific
        timezone-cli diff Europe/London Asia/Tokyo
    """
    tz1_obj = pytz.timezone(tz1)
    tz2_obj = pytz.timezone(tz2)

    now_utc = datetime.now(pytz.utc)
    time1 = now_utc.astimezone(tz1_obj)
    time2 = now_utc.astimezone(tz2_obj)

    # BUG 1: Off-by-one in difference calculation. Uses total_seconds() / 3600
    # but then adds 1 to "round up", which is just wrong. Should be a
    # straightforward offset difference.
    offset1 = time1.utcoffset().total_seconds() / 3600
    offset2 = time2.utcoffset().total_seconds() / 3600
    diff_hours = offset2 - offset1 + 1  # <-- the +1 is the bug

    table = Table(title="Time Difference")
    table.add_column("Timezone", style="cyan")
    table.add_column("Current Time", style="green")
    table.add_column("UTC Offset", style="yellow")

    table.add_row(tz1, time1.strftime("%H:%M:%S"), time1.strftime("%z"))
    table.add_row(tz2, time2.strftime("%H:%M:%S"), time2.strftime("%z"))

    direction = "ahead of" if diff_hours > 0 else "behind"
    console.print(table)
    console.print(
        f"\n[bold]{tz2}[/bold] is [yellow]{abs(diff_hours):.1f}h[/yellow] "
        f"{direction} [bold]{tz1}[/bold]"
    )


if __name__ == "__main__":
    cli()
