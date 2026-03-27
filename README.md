# File Encryptor

A command-line tool to encrypt and decrypt any file using a password.

**Stack:** Python · AES-128 (Fernet) · PBKDF2-HMAC-SHA256

---

## How it works

1. You provide a password.
2. A random 16-byte salt is generated.
3. Your password + salt are fed through **PBKDF2-HMAC-SHA256** (480,000 iterations) to derive a strong key.
4. The file is encrypted with **AES-128-CBC** (via Python's `cryptography` library Fernet implementation), which also includes an HMAC for integrity verification.
5. The output file stores: `MAGIC | VERSION | SALT | CIPHERTEXT`.

---

## Installation

```bash
git clone https://github.com/reuelrmx/file-encryptor.git
cd file-encryptor
pip install -r requirements.txt
```

---

## Usage

```bash
python cli.py
# → prompts for password
```

---

## Security notes

| Property | Detail |
|---|---|
| Encryption | AES-128-CBC with HMAC-SHA256 (Fernet) |
| Key derivation | PBKDF2-HMAC-SHA256, 480,000 iterations (OWASP 2023 recommendation) |
| Salt | 16 bytes, cryptographically random per encryption |
| Integrity | Fernet includes an HMAC - tampered ciphertext is rejected |
| Password in memory | Never written to disk |

> **This tool is for educational purposes and personal use.** For protecting highly sensitive data in production, consider established tools like [age](https://github.com/FiloSottile/age) or [GPG](https://gnupg.org/).


---

## License

MIT
