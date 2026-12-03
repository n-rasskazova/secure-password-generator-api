from zxcvbn import zxcvbn
from app.schemas import PasswordCheckRequest, PasswordCheckResponse


def check_password(params: PasswordCheckRequest) -> PasswordCheckResponse:
    strength = zxcvbn(params.password)

    feedback_text = None
    if strength['feedback']['warning']:
        feedback_text = strength['feedback']['warning']
    if strength['feedback']['suggestions']:
        suggestions = ", ".join(strength['feedback']['suggestions'])
        feedback_text = f"{feedback_text + '. ' if feedback_text else ''}{suggestions}"

    return PasswordCheckResponse(
        strength_score=strength['score'],
        crack_time_display=strength['crack_times_display']['offline_slow_hashing_1e4_per_second'],
        feedback=feedback_text
    )
