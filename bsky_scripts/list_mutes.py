"""List accounts on the mute list."""

from __future__ import annotations

import argparse
import sys

from bsky_scripts.cli_utils import add_list_format_arguments, format_profile_line, run_with_client
from bsky_scripts.graph import iter_mutes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Show your Bluesky mute list.")
    add_list_format_arguments(parser)
    args = parser.parse_args(argv)

    def run(client) -> int:
        profiles = list(iter_mutes(client))
        if not profiles:
            print("Mute list is empty.", file=sys.stderr)
            return 0

        for profile in profiles:
            if args.ids_only:
                print(profile.did)
            else:
                print(format_profile_line(profile))
        return 0

    return run_with_client(run)


if __name__ == "__main__":
    raise SystemExit(main())
