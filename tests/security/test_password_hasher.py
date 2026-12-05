from security.infrastructure.pbkdf2_password_hasher import Pbkdf2PasswordHasher


def test_hash_and_verify():
    hasher = Pbkdf2PasswordHasher()
    hashed = hasher.hash("secret123")

    assert hashed != "secret123"
    assert hasher.verify("secret123", hashed) is True
    assert hasher.verify("wrong", hashed) is False


def test_verify_invalid_hash():
    hasher = Pbkdf2PasswordHasher()

    assert hasher.verify("secret123", "not-a-valid-hash") is False
