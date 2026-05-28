"""Block and mute list operations."""

from __future__ import annotations

from atproto import Client, models
from atproto_core.uri import AtUri


class GraphActionError(RuntimeError):
    """Raised when a graph action cannot be completed."""


def iter_blocks(client: Client, *, limit: int = 100):
    """Yield profile views for all blocked accounts."""
    cursor: str | None = None
    while True:
        response = client.app.bsky.graph.get_blocks(
            models.AppBskyGraphGetBlocks.Params(cursor=cursor, limit=limit)
        )
        yield from response.blocks
        cursor = response.cursor
        if not cursor:
            break


def iter_mutes(client: Client, *, limit: int = 100):
    """Yield profile views for all muted accounts."""
    cursor: str | None = None
    while True:
        response = client.app.bsky.graph.get_mutes(
            models.AppBskyGraphGetMutes.Params(cursor=cursor, limit=limit)
        )
        yield from response.mutes
        cursor = response.cursor
        if not cursor:
            break


def block_actor(client: Client, did: str) -> str:
    """Block an account by DID. Returns the block record URI."""
    repo = client.me.did
    if not repo:
        raise GraphActionError("Not logged in.")

    record = models.AppBskyGraphBlock.Record(
        subject=did,
        created_at=client.get_current_time_iso(),
    )
    response = client.app.bsky.graph.block.create(repo, record)
    return response.uri


def unblock_actor(client: Client, did: str) -> None:
    """Unblock an account by DID."""
    repo = client.me.did
    if not repo:
        raise GraphActionError("Not logged in.")

    cursor: str | None = None
    while True:
        response = client.app.bsky.graph.block.list(repo, cursor=cursor, limit=100)
        for uri, record in response.records.items():
            if record.subject == did:
                rkey = AtUri.from_str(uri).rkey
                client.app.bsky.graph.block.delete(repo, rkey)
                return
        cursor = response.cursor
        if not cursor:
            break

    raise GraphActionError(f"Not blocking {did}.")


def mute_actor(client: Client, actor: str) -> None:
    """Mute an account by handle or DID."""
    client.mute(actor)


def unmute_actor(client: Client, actor: str) -> None:
    """Unmute an account by handle or DID."""
    client.unmute(actor)
