import argparse
import getpass
import hashlib
import hmac
import json
import secrets
from pathlib import Path

VAULT_FILE = Path(__file__).with_name("vault.json")


def load_vault():
    if VAULT_FILE.exists():
        return json.loads(VAULT_FILE.read_text(encoding="utf-8"))
    return None


def save_vault(vault):
    VAULT_FILE.write_text(json.dumps(vault, indent=2), encoding="utf-8")


def derive_key(master, salt):
    # scrypt is intentionally slow, which makes guessing the master password harder.
    return hashlib.scrypt(master.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)


def init_vault():
    if load_vault() is not None:
        print("The vault already exists.")
        return

    master = getpass.getpass("Choose a master password: ")
    if master != getpass.getpass("Repeat the master password: "):
        print("The passwords did not match.")
        return

    salt = secrets.token_bytes(16)
    vault = {
        "salt": salt.hex(),
        "check": derive_key(master, salt).hex(),
        "entries": {},
    }
    save_vault(vault)
    print("The vault was created.")


def unlock(vault):
    master = getpass.getpass("Master password: ")
    salt = bytes.fromhex(vault["salt"])
    if not hmac.compare_digest(derive_key(master, salt).hex(), vault["check"]):
        raise SystemExit("Wrong master password.")


def main():
    parser = argparse.ArgumentParser(description="Simple password vault (draft).")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Create the vault")
    sub.add_parser("list", help="List saved services")

    add_p = sub.add_parser("add", help="Save a password")
    add_p.add_argument("service", help="Service name, e.g. github")
    add_p.add_argument("username", help="Username for the service")
    add_p.add_argument("--generate", action="store_true", help="Generate a random password")

    get_p = sub.add_parser("get", help="Get a saved password")
    get_p.add_argument("service", help="Service name")

    args = parser.parse_args()

    if args.command == "init":
        init_vault()
        return

    vault = load_vault()
    if vault is None:
        raise SystemExit("No vault found. Run 'init' first.")
    unlock(vault)

    if args.command == "list":
        for name in sorted(vault["entries"]):
            print(name)

    elif args.command == "add":
        if args.generate:
            password = secrets.token_urlsafe(16)
        else:
            password = getpass.getpass("Password for the service: ")
        vault["entries"][args.service] = {"username": args.username, "password": password}
        save_vault(vault)
        print(f"Saved {args.service}.")
        if args.generate:
            print(f"Generated password: {password}")

    elif args.command == "get":
        entry = vault["entries"].get(args.service)
        if entry is None:
            raise SystemExit(f"Nothing saved for {args.service}.")
        print(f"Username: {entry['username']}")
        print(f"Password: {entry['password']}")


if __name__ == "__main__":
    main()
