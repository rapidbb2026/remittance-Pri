#!/usr/bin/env python3
"""Lock the GitHub key for the site's Update now button with the backup password.

Reads the UPDATE_KEY and BACKUP_PASSWORD secrets and writes site/update-key.bin, in the same locked
format as the backup (AES-256-GCM, key from PBKDF2-SHA256). The site asks for the backup password,
unlocks the key in the browser and starts the update. The key itself is never stored in the repository.
"""
import os
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def lock(data: bytes, password: str) -> bytes:
    salt, iv, iters = os.urandom(16), os.urandom(12), 310_000
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iters).derive(password.encode("utf-8"))
    return b"PRIB1" + salt + iv + iters.to_bytes(4, "big") + AESGCM(key).encrypt(iv, data, None)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "site/update-key.bin"
    key, pw = os.environ.get("UPDATE_KEY", "").strip(), os.environ.get("BACKUP_PASSWORD", "")
    if not key or not pw:
        print("UPDATE_KEY or BACKUP_PASSWORD secret not set: the Update now button will ask for the key instead.")
        return
    with open(out, "wb") as f:
        f.write(lock(key.encode("utf-8"), pw))
    print(f"Locked key for the Update now button written to {out}")


if __name__ == "__main__":
    main()
