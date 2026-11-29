import random
import string

ADJECTIVES = [
    "swift", "dark", "silent", "brave", "crazy", "cool", "wild", "neon",
    "ghost", "shadow", "lucky", "fast", "cold", "hot", "tiny", "huge"
]

NOUNS = [
    "wolf", "ninja", "coder", "pilot", "fox", "blade", "storm", "king",
    "queen", "dragon", "pixel", "byte", "runner", "hacker", "wizard", "ghost"
]

def generate_adjective_noun():
    return f"{random.choice(ADJECTIVES)}{random.choice(NOUNS)}{random.randint(1, 99)}"

def generate_random(length=10):
    chars = string.ascii_lowercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))

def main():
    print("Username Generator\n")
    print("1. Adjective + Noun style")
    print("2. Pure random")
    choice = input("Pick 1 or 2: ").strip()

    count = int(input("How many? (default 5): ") or 5)

    print("\nGenerated usernames:\n")
    for _ in range(count):
        if choice == "1":
            print(generate_adjective_noun())
        else:
            length = int(input("Length (default 10): ") or 10) if _ == 0 else 10
            print(generate_random(length))

if __name__ == "__main__":
    main()
