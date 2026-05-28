"""CLI for managing Bluesky credentials."""

from __future__ import annotations

import argparse
import getpass
import sys

from bsky_scripts.credentials import (
    CredentialsError,
    delete_credentials,
    get_handle,
    has_credentials,
    set_credentials,
)


def _confirm(prompt: str) -> bool:
    try:
        answer = input(f"{prompt} [y/N]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print(file=sys.stderr)
        return False
    return answer in {"y", "yes"}


def _prompt_handle(default: str | None = None) -> str:
    prompt = "Bluesky handle"
    if default:
        prompt += f" [{default}]"
    prompt += ": "
    try:
        value = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print(file=sys.stderr)
        raise SystemExit(1) from None
    return value or (default or "")


def _prompt_password() -> str:
    try:
        return getpass.getpass("App password: ")
    except (EOFError, KeyboardInterrupt):
        print(file=sys.stderr)
        raise SystemExit(1) from None


def cmd_set(args: argparse.Namespace) -> int:
    if has_credentials() and not args.force:
        if not _confirm("Credentials already exist. Overwrite?"):
            print("Cancelled.")
            return 1

    handle = args.handle or _prompt_handle(get_handle())
    if args.password:
        password = args.password
    else:
        password = _prompt_password()
        confirm = getpass.getpass("Confirm app password: ")
        if password != confirm:
            print("Passwords do not match.", file=sys.stderr)
            return 1

    try:
        set_credentials(handle, password)
    except CredentialsError as exc:
        print(exc, file=sys.stderr)
        return 1

    print(f"Stored credentials for {handle.strip()}.")
    return 0


def cmd_show(_args: argparse.Namespace) -> int:
    handle = get_handle()
    if not handle:
        print("No credentials stored.", file=sys.stderr)
        return 1

    print(f"Handle:   {handle}")
    print("Password: ******** (stored in OS keyring)")
    return 0


def cmd_delete(args: argparse.Namespace) -> int:
    if not has_credentials():
        print("No credentials stored.")
        return 0

    if not args.force and not _confirm("Delete stored credentials?"):
        print("Cancelled.")
        return 1

    try:
        delete_credentials()
    except CredentialsError as exc:
        print(exc, file=sys.stderr)
        return 1

    print("Credentials deleted.")
    return 0


def cmd_test(_args: argparse.Namespace) -> int:
    from bsky_scripts.test_credentials import main as test_main

    return test_main()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage Bluesky credentials in the OS secure store.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    set_parser = subparsers.add_parser("set", help="Store or update credentials")
    set_parser.add_argument("--handle", help="Bluesky handle (e.g. you.bsky.social)")
    set_parser.add_argument("--password", help="App password (prefer interactive prompt)")
    set_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing credentials without confirmation",
    )
    set_parser.set_defaults(func=cmd_set)

    show_parser = subparsers.add_parser("show", help="Show stored handle")
    show_parser.set_defaults(func=cmd_show)

    delete_parser = subparsers.add_parser("delete", help="Remove stored credentials")
    delete_parser.add_argument(
        "--force",
        action="store_true",
        help="Delete without confirmation",
    )
    delete_parser.set_defaults(func=cmd_delete)

    test_parser = subparsers.add_parser("test", help="Verify credentials by logging in")
    test_parser.set_defaults(func=cmd_test)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
