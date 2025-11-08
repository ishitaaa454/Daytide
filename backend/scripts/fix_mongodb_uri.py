"""
Utility to fix MongoDB URI in .env by encoding credentials and enforcing TLS parameters.
"""
from __future__ import annotations

import os
import re
from urllib.parse import urlparse, quote_plus, urlunparse, parse_qsl, urlencode

from dotenv import load_dotenv

ENV_FILE = ".env"


def load_env_content() -> str:
    """Read the .env file contents."""
    if not os.path.exists(ENV_FILE):
        raise FileNotFoundError(".env file not found; run update_env.py first.")
    with open(ENV_FILE, "r", encoding="utf-8") as handle:
        return handle.read()


def write_env_content(content: str) -> None:
    """Write the updated .env content back to disk."""
    with open(ENV_FILE, "w", encoding="utf-8") as handle:
        handle.write(content)


def fix_mongodb_uri(original_uri: str) -> str:
    """Encode user/password and add TLS flags to the MongoDB URI."""
    if not original_uri:
        raise ValueError("MONGODB_URI is empty. Please set it first using update_env.py")

    parsed = urlparse(original_uri)

    if not parsed.scheme.startswith("mongodb"):
        raise ValueError("MONGODB_URI must start with mongodb:// or mongodb+srv://")

    # Split credentials from host
    netloc = parsed.netloc
    credentials, host = None, netloc
    if "@" in netloc:
        credentials, host = netloc.split("@", maxsplit=1)
    elif parsed.username or parsed.password:
        # urlparse already isolated username/password
        credentials = f"{parsed.username or ''}:{parsed.password or ''}"
        host = parsed.hostname or ""

    encoded_netloc = netloc
    if credentials:
        username, password = credentials.split(":", maxsplit=1)
        encoded_user = quote_plus(username)
        encoded_password = quote_plus(password)
        encoded_netloc = f"{encoded_user}:{encoded_password}@{host}"

    # Ensure database name path exists
    path = parsed.path or "/whatsapp_bot"

    # Update query parameters
    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query_params.setdefault("retryWrites", "true")
    query_params.setdefault("w", "majority")
    query_params.setdefault("tls", "true")

    new_query = urlencode(query_params)

    fixed_uri = urlunparse(
        (
            parsed.scheme,
            encoded_netloc,
            path,
            parsed.params,
            new_query,
            parsed.fragment,
        )
    )
    return fixed_uri


def update_env_uri() -> None:
    """Encode the MongoDB URI inside .env and rewrite the file."""
    load_dotenv(ENV_FILE)
    current_uri = os.getenv("MONGODB_URI", "")
    print("Current MONGODB_URI:")
    print(current_uri)

    fixed_uri = fix_mongodb_uri(current_uri)

    env_content = load_env_content()
    env_content = re.sub(r"MONGODB_URI=.*", f"MONGODB_URI={fixed_uri}", env_content)
    write_env_content(env_content)

    print("\nUpdated MONGODB_URI:")
    print(fixed_uri)
    print("\nNext steps:")
    print("1. Start the bot: python run.py")
    print("2. (Optional) Send a test message: python -m backend.scripts.send_test_message")


if __name__ == "__main__":
    try:
        update_env_uri()
    except Exception as exc:
        print(f"[ERROR] {exc}")
