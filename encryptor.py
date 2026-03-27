import os
import struct
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import base64


SALT_SIZE = 16          
ITERATIONS = 480_000    
MAGIC = b"FENC"         
VERSION = 1             


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))


def encrypt_file(src_path: str, dst_path: str, password: str) -> None:
    
    salt = os.urandom(SALT_SIZE)
    key = _derive_key(password, salt)
    fernet = Fernet(key)

    with open(src_path, "rb") as f:
        plaintext = f.read()

    ciphertext = fernet.encrypt(plaintext)

    with open(dst_path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("B", VERSION))
        f.write(salt)
        f.write(ciphertext)


def decrypt_file(src_path: str, dst_path: str, password: str) -> None:
    
    with open(src_path, "rb") as f:
        magic = f.read(4)
        if magic != MAGIC:
            raise ValueError(
                f"'{src_path}' does not appear to be an encrypted file "
                "(missing magic header)."
            )
        version = struct.unpack("B", f.read(1))[0]
        if version != VERSION:
            raise ValueError(f"Unsupported file format version: {version}")
        salt = f.read(SALT_SIZE)
        ciphertext = f.read()

    key = _derive_key(password, salt)
    fernet = Fernet(key)

    try:
        plaintext = fernet.decrypt(ciphertext)
    except InvalidToken:
        raise WrongPasswordError("Incorrect password or corrupted file.")

    with open(dst_path, "wb") as f:
        f.write(plaintext)


def is_encrypted(path: str) -> bool:
    try:
        with open(path, "rb") as f:
            return f.read(4) == MAGIC
    except OSError:
        return False


class WrongPasswordError(Exception):
    pass