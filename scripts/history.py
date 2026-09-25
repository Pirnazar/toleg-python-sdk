import sys
import os
import asyncio
from typing import Optional

# Add the src directory to sys.path so we can import our package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from toleg import Session, TolegClient, pb

def load_env(path: str = ".env") -> None:
    if not os.path.exists(path): return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name, default)

async def _token_valid(api: TolegClient) -> bool:
    try:
        # A simple lightweight call to verify token validity
        await api.services()
        return True
    except Exception:
        return False

async def authenticate(api: TolegClient, phone: str, session_path: str):
    sess = Session.load(session_path)

    if sess and sess.device_id and sess.token:
        print(f"[*] found saved session (age {int(sess.age_seconds)}s) — validating ...")
        api.device_id = sess.device_id
        api.token = sess.token
        if await _token_valid(api):
            print("[*] saved session is valid — skipping registration/OTP.")
            return

    print("[!] session missing or invalid. Need to log in via OTP.")
    sys.exit(1)

async def main():
    load_env()
    phone = env("TOLEG_PHONE", "61234567")
    device_id = env("TOLEG_DEVICE_ID", "")
    session_path = env("TOLEG_SESSION_FILE", ".toleg_session.json")
    
    api = TolegClient(device_id=device_id)

    # 1. Ensure we are authenticated
    await authenticate(api, phone, session_path)
    
    # 2. Get history
    print("\n[*] Fetching transaction history...")
    try:
        orders_resp = await api.history_v6()
        
        if not orders_resp.orders:
            print("No transactions found.")
            return
            
        print(f"Found {len(orders_resp.orders)} transactions:")
        for order in orders_resp.orders:
            print("-" * 40)
            print(f"ID: {order.id}")
            print(f"Service: {order.type}")
            print(f"Pay Number: {order.payNumber}")
            print(f"Amount: {order.amount / 100:.2f} TMT")
            print(f"Status: {order.status}")
            print(f"Created At: {order.createdAt}")
            if order.errorCode != 0:
                print(f"Error: {order.msg} (Code: {order.errorCode})")
                
    except Exception as e:
        print(f"[!] Error fetching history: {e}")

if __name__ == "__main__":
    asyncio.run(main())
