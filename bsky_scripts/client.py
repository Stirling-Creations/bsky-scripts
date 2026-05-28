"""Authenticated Bluesky client helpers."""

from __future__ import annotations

from atproto import Client

from bsky_scripts.credentials import require_credentials


def get_client() -> Client:
    """Return an authenticated Bluesky client using stored credentials."""
    handle, password = require_credentials()
    client = Client()
    client.login(handle, password)
    return client


def verify_credentials() -> str:
    """Log in with stored credentials. Returns a success message."""
    handle, password = require_credentials()
    client = Client()
    profile = client.login(handle, password)
    display = profile.display_name or profile.handle or handle
    return f"Login OK — {display} (@{profile.handle})"
