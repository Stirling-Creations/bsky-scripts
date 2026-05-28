"""Secure credential storage via the OS keyring."""

from __future__ import annotations

import keyring
import keyring.errors

SERVICE_NAME = "bsky-scripts"
HANDLE_KEY = "handle"
PASSWORD_KEY = "password"


class CredentialsNotFoundError(RuntimeError):
    """Raised when no credentials are stored."""


class CredentialsError(RuntimeError):
    """Raised when credential operations fail."""


def has_credentials() -> bool:
    return get_handle() is not None and get_password() is not None


def get_handle() -> str | None:
    return keyring.get_password(SERVICE_NAME, HANDLE_KEY)


def get_password() -> str | None:
    return keyring.get_password(SERVICE_NAME, PASSWORD_KEY)


def set_credentials(handle: str, password: str) -> None:
    handle = handle.strip()
    password = password.strip()
    if not handle:
        raise CredentialsError("Handle cannot be empty.")
    if not password:
        raise CredentialsError("Password cannot be empty.")

    try:
        keyring.set_password(SERVICE_NAME, HANDLE_KEY, handle)
        keyring.set_password(SERVICE_NAME, PASSWORD_KEY, password)
    except keyring.errors.KeyringError as exc:
        raise CredentialsError(f"Failed to store credentials: {exc}") from exc


def delete_credentials() -> bool:
    """Remove stored credentials. Returns True if anything was removed."""
    removed = False
    for key in (HANDLE_KEY, PASSWORD_KEY):
        try:
            if keyring.get_password(SERVICE_NAME, key) is not None:
                keyring.delete_password(SERVICE_NAME, key)
                removed = True
        except keyring.errors.PasswordDeleteError:
            pass
        except keyring.errors.KeyringError as exc:
            raise CredentialsError(f"Failed to delete credentials: {exc}") from exc
    return removed


def require_credentials() -> tuple[str, str]:
    handle = get_handle()
    password = get_password()
    if not handle or not password:
        raise CredentialsNotFoundError(
            "No credentials stored. Run: bsky-credentials set"
        )
    return handle, password
