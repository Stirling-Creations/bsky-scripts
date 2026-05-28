# bsky-scripts

Python scripts for the Bluesky (AT Protocol) client.

Credentials are stored in your operating system's secure credential store (Windows Credential Manager, macOS Keychain, or Linux Secret Service) — never in plain-text files.

## Setup

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -e .
```

## Credentials

Store your Bluesky handle and [app password](https://bsky.app/settings/app-passwords):

```bash
bsky-credentials set
```

Other commands:

```bash
bsky-credentials show      # show stored handle (password stays hidden)
bsky-credentials delete    # remove stored credentials

# Test stored credentials (login to Bluesky)
bsky-test-credentials
# or: bsky-credentials test
# or: python -m bsky_scripts.test_credentials
```

You can also pass values non-interactively (this works better for copy / paste):

```bash
bsky-credentials set --handle you.bsky.social --password "your-app-password"
```

## Using credentials in scripts

```python
from bsky_scripts.client import get_client

client = get_client()
print(client.me.display_name)
```

## Graph scripts

All commands accept a **handle** (e.g. `user.bsky.social`) or **DID** (e.g. `did:plc:…`).
Use `-` as the actor to read values from stdin (one per line).

### Resolve handle to DID

```bash
bsky-resolve-id user.bsky.social
echo user.bsky.social | bsky-resolve-id
```

Stdout is only the DID, so you can pipe it:

```bash
bsky-resolve-id user.bsky.social | bsky-block add -
bsky-resolve-id user.bsky.social | bsky-mute add -
```

### Block list

```bash
bsky-list-blocks              # did, handle, display name (tab-separated)
bsky-list-blocks --ids-only   # DIDs only, for piping

bsky-block add user.bsky.social
bsky-block add did:plc:example
bsky-block remove user.bsky.social

bsky-list-blocks --ids-only | bsky-block remove -
```

### Mute list

```bash
bsky-list-mutes
bsky-list-mutes --ids-only

bsky-mute add user.bsky.social
bsky-mute remove did:plc:example
```

