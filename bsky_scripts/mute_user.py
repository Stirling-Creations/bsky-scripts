"""Add or remove accounts from the mute list."""

from __future__ import annotations

import argparse
import sys

from bsky_scripts.actors import describe_actor, resolve_actor
from bsky_scripts.cli_utils import add_actor_argument, expand_actor_tokens, run_with_client
from bsky_scripts.graph import mute_actor, unmute_actor


def cmd_add(client, actors: list[str]) -> int:
    tokens = expand_actor_tokens(actors)
    for token in tokens:
        did = resolve_actor(client, token)
        mute_actor(client, did)
        _, handle = describe_actor(client, did)
        label = f"@{handle}" if handle else did
        print(f"Muted {label} ({did})", file=sys.stderr)
    return 0


def cmd_remove(client, actors: list[str]) -> int:
    tokens = expand_actor_tokens(actors)
    for token in tokens:
        did = resolve_actor(client, token)
        unmute_actor(client, did)
        _, handle = describe_actor(client, did)
        label = f"@{handle}" if handle else did
        print(f"Unmuted {label} ({did})", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Add or remove accounts from your Bluesky mute list.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Mute account(s)")
    add_actor_argument(add_parser)
    add_parser.set_defaults(func=cmd_add)

    remove_parser = subparsers.add_parser("remove", help="Unmute account(s)")
    add_actor_argument(remove_parser)
    remove_parser.set_defaults(func=cmd_remove)

    args = parser.parse_args(argv)

    def run(client) -> int:
        return args.func(client, args.actors)

    return run_with_client(run)


if __name__ == "__main__":
    raise SystemExit(main())
