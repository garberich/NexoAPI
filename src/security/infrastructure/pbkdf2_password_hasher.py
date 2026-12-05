import base64
import binascii
import hashlib
import hmac
import os

from security.domain.password_hasher import PasswordHasher

_PREFIX = "pbkdf2_sha256"
_ITERATIONS = 100_000
_KEY_LENGTH = 32
_SALT_LENGTH = 16


class Pbkdf2PasswordHasher(PasswordHasher):
    def hash(self, password: str) -> str:
        salt = os.urandom(_SALT_LENGTH)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            _ITERATIONS,
            dklen=_KEY_LENGTH,
        )
        return "{}${}${}${}".format(
            _PREFIX,
            _ITERATIONS,
            base64.b64encode(salt).decode("ascii"),
            base64.b64encode(digest).decode("ascii"),
        )

    def verify(self, password: str, hashed_password: str) -> bool:
        try:
            prefix, iterations, salt_b64, digest_b64 = hashed_password.split("$")
            if prefix != _PREFIX:
                return False

            salt = base64.b64decode(salt_b64)
            expected_digest = base64.b64decode(digest_b64)
            actual_digest = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                int(iterations),
                dklen=len(expected_digest),
            )
            return hmac.compare_digest(actual_digest, expected_digest)
        except (AttributeError, TypeError, ValueError, binascii.Error):
            return False
