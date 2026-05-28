"""Shared helpers for CLI scripts."""

from __future__ import annotations

import argparse
import sys

from atproto import Client
from atproto.exceptions import AtProtocolError

from bsky_scripts.actors import resolve_actor
from bsky_scripts.client import get_client


def configure_stdio() -> None:
    """Use UTF-8 on stdout/stderr when the console supports reconfiguration."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (AttributeError, ValueError, OSError):
                pass


def read_stdin_lines() -> list[str]:
    if sys.stdin.isatty():
        return []
    return [line.strip() for line in sys.stdin if line.strip()]


def expand_actor_tokens(tokens: list[str]) -> list[str]:
    """Expand '-' tokens from stdin; pass other tokens through."""
    if not tokens:
        return read_stdin_lines()

    expanded: list[str] = []
    for token in tokens:
        if token == "-":
            stdin_values = read_stdin_lines()
            if not stdin_values:
                raise ValueError("Expected actor on stdin when using '-'.")
            expanded.extend(stdin_values)
        else:
            expanded.append(token)
    return expanded


def resolve_actor_tokens(client: Client, tokens: list[str]) -> list[str]:
    """Resolve handles or DIDs from CLI args and/or stdin."""
    actors = expand_actor_tokens(tokens)
    if not actors:
        raise ValueError("Provide at least one handle, DID, or '-' to read from stdin.")
    return [resolve_actor(client, actor) for actor in actors]


def format_profile_line(profile) -> str:
    handle = profile.handle or "-"
    name = profile.display_name or "-"
    return f"{profile.did}\t{handle}\t{name}"


def add_actor_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "actors",
        nargs="*",
        help="Handle(s) or DID(s). Use '-' to read one per line from stdin.",
    )


def add_list_format_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--ids-only",
        action="store_true",
        help="Print only DIDs (one per line), suitable for piping.",
    )


def run_with_client(func) -> int:
    """Log in and run func(client). Handles common errors."""
    configure_stdio()
    try:
        client = get_client()
    except Exception as exc:  # noqa: BLE001 - surface credential errors to user
        print(exc, file=sys.stderr)
        return 1

    try:
        return func(client)
    except (ValueError, RuntimeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    except AtProtocolError as exc:
        print(f"Bluesky API error: {exc}", file=sys.stderr)
        return 1
