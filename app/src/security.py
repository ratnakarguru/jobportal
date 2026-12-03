from argon2 import PasswordHasher, Type
from argon2.exceptions import VerifyMismatchError

password_hasher = PasswordHasher(
    time_cost=2,
    memory_cost=19456,
    parallelism=1,
    type=Type.ID
)


def hash_password(password: str):
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str):
    try:
        return password_hasher.verify(
            hashed_password,
            password
        )
    except VerifyMismatchError:
        return False