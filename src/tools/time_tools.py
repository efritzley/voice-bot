"""Time and date tools for the voice assistant."""

import datetime as dt
from langchain_core.tools import tool


@tool
def get_current_time() -> str:
    """Get the current time in a human-readable format."""
    return dt.datetime.now().strftime("%I:%M %p")


@tool
def get_current_date() -> str:
    """Get the current date in a human-readable format."""
    return dt.datetime.now().strftime("%A, %B %d, %Y")
