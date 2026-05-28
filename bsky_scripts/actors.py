"""Resolve Bluesky handles to DIDs."""

from __future__ import annotations

from atproto import Client


def is_did(value: str) -> bool:
    return value.startswith("did:")


def normalize_handle(handle: str) -> str:
    return handle.strip().lstrip("@")


def resolve_actor(client: Client, actor: str) -> str:
    """Return a DID for a handle or pass through an existing DID."""
    actor = actor.strip()
    if not actor or actor == "-":
        raise ValueError("Actor cannot be empty.")
    if is_did(actor):
        return actor
    handle = normalize_handle(actor)
    return client.resolve_handle(handle).did


def describe_actor(client: Client, actor: str) -> tuple[str, str | None]:
    """Return (did, handle) for a handle or DID."""
    actor = actor.strip()
    if is_did(actor):
        profile = client.get_profile(actor)
        return profile.did, profile.handle
    handle = normalize_handle(actor)
    did = client.resolve_handle(handle).did
    return did, handle
