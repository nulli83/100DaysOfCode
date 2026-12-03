#!/usr/bin/env python3
"""A small command-line tool for generating and checking SHA-256 hashes."""

import hashlib
import hmac
from pathlib import Path


CHUNK_SIZE = 1024 * 1024  # 1 MiB


def hash_text() -> None:
    text = input("Enter text: ")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(f"SHA-256: {digest}")


def hash_file() -> None:
    file_path = Path(input("Enter file path: ").strip().strip('"'))

    try:
        sha256 = hashlib.sha256()

        with file_path.open("rb") as file:
            while chunk := file.read(CHUNK_SIZE):
                sha256.update(chunk)

        print(f"File: {file_path}")
        print(f"SHA-256: {sha256.hexdigest()}")

    except (OSError, PermissionError) as error:
        print(f"Could not read file: {error}")


def compare_hashes() -> None:
    first_hash = input("Enter first hash: ").strip().lower()
    second_hash = input("Enter second hash: ").strip().lower()

    if not is_valid_sha256(first_hash) or not is_valid_sha256(second_hash):
        print("Invalid SHA-256 hash. A SHA-256 hash must contain 64 hexadecimal characters.")
        return

    if hmac.compare_digest(first_hash, second_hash):
        print("The hashes match.")
    else:
        print("The hashes do not match.")


def verify_file() -> None:
    file_path = Path(input("Enter file path: ").strip().strip('"'))
    expected_hash = input("Enter expected SHA-256 hash: ").strip().lower()

    if not is_valid_sha256(expected_hash):
        print("Invalid SHA-256 hash. A SHA-256 hash must contain 64 hexadecimal characters.")
        return

    try:
        sha256 = hashlib.sha256()

        with file_path.open("rb") as file:
            while chunk := file.read(CHUNK_SIZE):
                sha256.update(chunk)

        actual_hash = sha256.hexdigest()

        print(f"Expected: {expected_hash}")
        print(f"Actual:   {actual_hash}")

        if hmac.compare_digest(actual_hash, expected_hash):
            print("Verification successful: the file matches.")
        else:
            print("Verification failed: the file does not match.")

    except (OSError, PermissionError) as error:
        print(f"Could not read file: {error}")


def is_valid_sha256(value: str) -> bool:
    if len(value) != 64:
        return False

    try:
        int(value, 16)
        return True
    except ValueError:
        return False


def main() -> None:
    while True:
        print("\n" + "=" * 36)
        print("          SHA-256 HASH TOOL")
        print("=" * 36)
        print("[1] Hash text")
        print("[2] Hash file")
        print("[3] Compare hashes")
        print("[4] Verify file")
        print("[5] Exit")
        print("=" * 36)

        choice = input("Select an option: ").strip()

        if choice == "1":
            hash_text()
        elif choice == "2":
            hash_file()
        elif choice == "3":
            compare_hashes()
        elif choice == "4":
            verify_file()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1-5.")


if __name__ == "__main__":
    main()
