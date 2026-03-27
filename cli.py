import getpass
import os
import sys

from encryptor import encrypt_file, decrypt_file, is_encrypted, WrongPasswordError


# ── Helpers ────────────────────────────────────────────────────────────────────

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    print("=" * 45)
    print("              FILE ENCRYPTOR  ")
    print("=" * 45)


def pause():
    input("\nPress Enter to return to the menu…")


def size_label(path: str) -> str:
    try:
        n = os.path.getsize(path)
        for unit in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.1f} {unit}"
            n /= 1024
        return f"{n:.1f} TB"
    except OSError:
        return "?"


def prompt_file(prompt: str) -> str:
    path = input(f"{prompt}: ").strip()
    if not path:
        print("  Error: no path entered.")
        return ""
    if not os.path.isfile(path):
        print(f"  Error: '{path}' not found.")
        return ""
    return path


def prompt_password(confirm: bool = False) -> str:
    pw = getpass.getpass("  Password: ")
    if not pw:
        print("  Error: password cannot be empty.")
        return ""
    if confirm:
        pw2 = getpass.getpass("  Confirm password: ")
        if pw != pw2:
            print("  Error: passwords do not match.")
            return ""
    return pw


def default_enc_name(path: str) -> str:
    return path + ".enc"


def default_dec_name(path: str) -> str:
    return path[:-4] if path.endswith(".enc") else path + ".dec"


# ── Menu actions ───────────────────────────────────────────────────────────────

def action_encrypt():
    clear(); banner()
    print("\n  ENCRYPT A FILE")
    print("  The original file will be deleted after encryption.\n")

    src = prompt_file("  Enter file path to encrypt")
    if not src:
        return pause()

    if is_encrypted(src):
        print(f"\n  Warning: '{src}' already appears to be encrypted.")
        if input("  Continue anyway? (y/N): ").strip().lower() != "y":
            return pause()

    dst = default_enc_name(src)
    if os.path.exists(dst):
        print(f"\n  Output '{dst}' already exists.")
        if input("  Overwrite? (y/N): ").strip().lower() != "y":
            custom = input("  Enter a different output path: ").strip()
            if not custom:
                print("  Cancelled.")
                return pause()
            dst = custom

    print()
    pw = prompt_password(confirm=True)
    if not pw:
        return pause()

    print(f"\n  Encrypting '{src}' ({size_label(src)}) …")
    try:
        encrypt_file(src, dst, pw)
        os.remove(src)
    except OSError as e:
        print(f"  Error: {e}")
        return pause()

    print(f"  ✓ Saved to '{dst}' ({size_label(dst)})")
    print(f"  ✓ Original '{src}' has been removed.")
    pause()


def action_decrypt():
    clear(); banner()
    print("\n  DECRYPT A FILE\n")

    src = prompt_file("  Enter encrypted file path")
    if not src:
        return pause()

    if not is_encrypted(src):
        print(f"\n  Error: '{src}' does not appear to be an encrypted file.")
        return pause()

    dst = default_dec_name(src)
    if os.path.exists(dst):
        print(f"\n  Output '{dst}' already exists.")
        if input("  Overwrite? (y/N): ").strip().lower() != "y":
            custom = input("  Enter a different output path: ").strip()
            if not custom:
                print("  Cancelled.")
                return pause()
            dst = custom

    print()
    pw = prompt_password(confirm=False)
    if not pw:
        return pause()

    print(f"\n  Decrypting '{src}' …")
    try:
        decrypt_file(src, dst, pw)
    except WrongPasswordError:
        print("  ✗ Incorrect password or corrupted file.")
        return pause()
    except (ValueError, OSError) as e:
        print(f"  Error: {e}")
        return pause()

    print(f"  ✓ Done! Saved to '{dst}' ({size_label(dst)})")
    pause()


def action_check():
    clear(); banner()
    print("\n  CHECK FILE STATUS\n")

    path = prompt_file("  Enter file path to check")
    if not path:
        return pause()

    status = " ENCRYPTED" if is_encrypted(path) else " NOT encrypted"
    print(f"\n  File  : {path}")
    print(f"  Size  : {size_label(path)}")
    print(f"  Status: {status}")
    pause()


# ── Main menu loop ─────────────────────────────────────────────────────────────

MENU = [
    ("Encrypt a file",    action_encrypt),
    ("Decrypt a file",    action_decrypt),
    ("Check file status", action_check),
    ("Exit",              None),
]


def main():
    while True:
        clear()
        banner()
        print()
        for i, (label, _) in enumerate(MENU, 1):
            print(f"  [{i}] {label}")
        print()

        choice = input("  Choose an option: ").strip()

        if not choice.isdigit():
            continue

        idx = int(choice) - 1
        if idx < 0 or idx >= len(MENU):
            continue

        label, action = MENU[idx]

        if action is None:
            clear()
            print("FAAAAAHHHHHHH! ")
            sys.exit(0)

        action()


if __name__ == "__main__":
    main()
