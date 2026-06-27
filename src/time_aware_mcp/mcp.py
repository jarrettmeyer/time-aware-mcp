import json
from datetime import datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP

STATE_FILE = Path.cwd() / ".time.json"


mcp = FastMCP("time-aware-mcp")


def _load_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text())
    except (json.JSONDecodeError, OSError):
        return {}


def _save_state(current_timestamp: datetime) -> None:
    STATE_FILE.write_text(
        json.dumps({"timestamp": current_timestamp.astimezone().isoformat()})
    )


@mcp.tool()
def get_current_time() -> str:
    """Return the current local time as an ISO 8601 string with timezone offset."""
    return datetime.now().astimezone().isoformat()


@mcp.tool()
def get_elapsed_time() -> dict:
    """Return the number of seconds since this tool was last called.

    On the first call, returns the current time and a note that no previous
    call exists. On subsequent calls, returns the previous timestamp, the
    current timestamp, and the elapsed time in seconds between them.
    """
    now: datetime = datetime.now().astimezone()

    # Load and save state.
    state = _load_state()
    _save_state(now)

    previous: str | None = state.get("timestamp")
    if previous is None:
        return {
            "current": now.isoformat(),
            "note": "No previous time on record. This is the first time this function has been called.",
        }

    previous_ts: datetime = datetime.fromisoformat(previous)
    elasped_seconds: float = (now - previous_ts).total_seconds()

    return {
        "previous": previous,
        "current": now.isoformat(),
        "elasped_seconds": elasped_seconds,
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
