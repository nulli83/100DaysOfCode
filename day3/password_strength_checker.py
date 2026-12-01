from __future__ import annotations

import argparse
import getpass
import math
import re
import sys

COMMON_PASSWORDS = {
    "123456",
    "123456789",
    "qwerty",
    "password",
    "password123",
    "abc123",
    "letmein",
    "welcome",
    "admin",
    "iloveyou",
}


def estimate_pool_size(password: str) -> int:
    pool = 0
    if re.search(r"[a-z]", password):
        pool += 26
    if re.search(r"[A-Z]", password):
        pool += 26
    if re.search(r"\d", password):
        pool += 10
    if re.search(r"[^a-zA-Z0-9]", password):
        pool += 32
    return pool


def estimate_entropy_bits(password: str) -> float:
    if not password:
        return 0.0
    pool = estimate_pool_size(password)
    if pool <= 1:
        return 0.0
    return len(password) * math.log2(pool)


def has_sequential_run(password: str, run_length: int = 3) -> bool:
    lower = password.lower()
    if len(lower) < run_length:
        return False

    for i in range(len(lower) - run_length + 1):
        chunk = lower[i : i + run_length]
        if chunk.isalpha() or chunk.isdigit():
            diffs = [ord(chunk[j + 1]) - ord(chunk[j]) for j in range(run_length - 1)]
            if diffs == [1] * (run_length - 1) or diffs == [-1] * (run_length - 1):
                return True
    return False


def has_repeated_run(password: str, run_length: int = 3) -> bool:
    if len(password) < run_length:
        return False
    return any(len(set(password[i : i + run_length])) == 1 for i in range(len(password) - run_length + 1))


def evaluate_password(password: str) -> tuple[int, str, float, list[str]]:
    if not password:
        return 0, "Empty", 0.0, ["Password cannot be empty."]

    score = 0
    feedback: list[str] = []

    length = len(password)
    if length >= 8:
        score += 20
    else:
        feedback.append("Use at least 8 characters (12+ is strongly recommended).")

    if length >= 12:
        score += 15
    if length >= 16:
        score += 10

    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_symbol = bool(re.search(r"[^a-zA-Z0-9]", password))

    variety_count = sum([has_lower, has_upper, has_digit, has_symbol])
    score += variety_count * 10

    if not has_lower:
        feedback.append("Add lowercase letters (a-z).")
    if not has_upper:
        feedback.append("Add uppercase letters (A-Z).")
    if not has_digit:
        feedback.append("Add numbers (0-9).")
    if not has_symbol:
        feedback.append("Add special characters (e.g., !@#$%).")

    if any(ch.isspace() for ch in password):
        feedback.append("Avoid leading/trailing or accidental whitespace unless intentional.")

    if password.lower() in COMMON_PASSWORDS:
        score -= 40
        feedback.append("Avoid common or easily guessed passwords.")

    if has_repeated_run(password):
        score -= 15
        feedback.append("Avoid repeating the same character 3 or more times in a row.")

    if has_sequential_run(password):
        score -= 15
        feedback.append("Avoid sequential runs like 'abc', '123', or 'cba'.")

    score = max(0, min(100, score))
    entropy = estimate_entropy_bits(password)

    if score < 30:
        rating = "Weak"
    elif score < 55:
        rating = "Fair"
    elif score < 80:
        rating = "Strong"
    else:
        rating = "Very Strong"

    return score, rating, entropy, feedback


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate password strength.")
    parser.add_argument(
        "-p",
        "--password",
        help="Password to check (if omitted, you will be prompted securely).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    password = args.password
    if password is None:
        password = getpass.getpass("Enter password to check: ")

    score, rating, entropy, feedback = evaluate_password(password)

    print(f"Rating:   {rating} ({score}/100)")
    print(f"Entropy:  ~{entropy:.1f} bits")
    if feedback:
        print("Suggestions:")
        for item in feedback:
            print(f"  - {item}")
    else:
        print("Suggestions: None — looks solid.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
