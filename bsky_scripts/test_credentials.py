"""Test stored Bluesky credentials by logging in."""

from __future__ import annotations

import sys

from atproto.exceptions import AtProtocolError

from bsky_scripts.client import verify_credentials
from bsky_scripts.credentials import CredentialsNotFoundError


def main(argv: list[str] | None = None) -> int:
    del argv  # reserved for future flags
    try:
        print(verify_credentials())
        return 0
    except CredentialsNotFoundError as exc:
        print(exc, file=sys.stderr)
        return 1
    except AtProtocolError as exc:
        print(f"Login failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
