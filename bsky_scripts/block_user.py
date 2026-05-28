"""Add or remove accounts from the block list."""

from __future__ import annotations

import argparse
import sys

from bsky_scripts.actors import describe_actor
from bsky_scripts.cli_utils import add_actor_argument, resolve_actor_tokens, run_with_client
from bsky_scripts.graph import GraphActionError, block_actor, unblock_actor


def cmd_add(client, actors: list[str]) -> int:
    dids = resolve_actor_tokens(client, actors)
    for did in dids:
        uri = block_actor(client, did)
        _, handle = describe_actor(client, did)
        label = f"@{handle}" if handle else did
        print(f"Blocked {label} ({did})", file=sys.stderr)
        print(uri, file=sys.stderr)
    return 0


def cmd_remove(client, actors: list[str]) -> int:
    dids = resolve_actor_tokens(client, actors)
    for did in dids:
        try:
            unblock_actor(client, did)
        except GraphActionError as exc:
            print(exc, file=sys.stderr)
            return 1
        _, handle = describe_actor(client, did)
        label = f"@{handle}" if handle else did
        print(f"Unblocked {label} ({did})", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Add or remove accounts from your Bluesky block list.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Block account(s)")
    add_actor_argument(add_parser)
    add_parser.set_defaults(func=cmd_add)

    remove_parser = subparsers.add_parser("remove", help="Unblock account(s)")
    add_actor_argument(remove_parser)
    remove_parser.set_defaults(func=cmd_remove)

    args = parser.parse_args(argv)

    def run(client) -> int:
        return args.func(client, args.actors)

    return run_with_client(run)


if __name__ == "__main__":
    raise SystemExit(main())
