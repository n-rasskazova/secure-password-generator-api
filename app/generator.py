import secrets
import string
from zxcvbn import zxcvbn
from app.schemas import PasswordRequest, PasswordResponse


def generate_password(params: PasswordRequest) -> PasswordResponse:
    charset = ""
    if params.include_uppercase:
        charset += string.ascii_uppercase
    if params.include_lowercase:
        charset += string.ascii_lowercase
    if params.include_digits:
        charset += string.digits
    if params.include_symbols:
        charset += string.punctuation

    if not charset:
        charset = string.ascii_letters + string.digits

    password = ''.join(secrets.choice(charset) for _ in range(params.length))

    strength = zxcvbn(password)

    return PasswordResponse(
        password=password,
        length=len(password),
        strength_score=strength['score'],
        crack_time_display=strength['crack_times_display']['offline_slow_hashing_1e4_per_second']
    )

