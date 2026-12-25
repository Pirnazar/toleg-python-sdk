import sys
import os
import asyncio
import argparse
from decimal import Decimal

# Add the src directory to sys.path so we can import our package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from toleg import Session, TolegClient, TolegError, normalize_phone
import httpx

def load_env(path: str = ".env") -> None:
    if not os.path.exists(path): return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name, default)

def load_session(phone, path):
    session = Session.load(path)
    if not session or not session.token:
        raise SystemExit("No active session. Sign in first.")
    if phone and normalize_phone(session.phone) != normalize_phone(phone):
        raise SystemExit("Session belongs to a different phone. Sign in with the selected account.")
    return session


async def main():
    parser = argparse.ArgumentParser(description="Read transaction history from a saved session.")
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--service")
    parser.add_argument("--search")
    parser.add_argument("--all", action="store_true", help="Follow subsequent pages")
    args = parser.parse_args()
    load_env()
    session = load_session(env("TOLEG_PHONE"), env("TOLEG_SESSION_FILE", ".toleg_session.json"))
    query = {k: v for k, v in vars(args).items() if k != "all"}
    count = 0
    try:
        async with TolegClient(token=session.token, device_id=session.device_id) as api:
            async for item in api.iter_history(**query, max_pages=None if args.all else 1):
                count += 1
                amount = Decimal(item.amount) / 100
                print(f"{item.createdAt}  #{item.id}  {item.type}  {amount:.2f} TMT  status={item.status}")
        print(f"Transactions: {count}")
    except (TolegError, httpx.HTTPError, ValueError) as exc:
        raise SystemExit(f"History unavailable ({type(exc).__name__}).") from None


if __name__ == "__main__":
    asyncio.run(main())
