"""Short code generation utilities."""

import nanoid
from app.config import get_settings


def generate_short_code(length: int | None = None, alphabet: str | None = None) -> str:
    """
    Generate a unique short code using nanoid.

    Args:
        length: Length of the short code (default from settings)
        alphabet: Character set to use (default from settings)

    Returns:
        A URL-safe short code string
    """
    settings = get_settings()
    code_length = length or settings.short_code_length
    code_alphabet = alphabet or settings.short_code_alphabet
    return nanoid.generate(alphabet=code_alphabet, size=code_length)


def validate_short_code(code: str) -> bool:
    """
    Validate a short code format.

    Args:
        code: The short code to validate

    Returns:
        True if valid, False otherwise
    """
    settings = get_settings()
    if len(code) != settings.short_code_length:
        return False
    return all(c in settings.short_code_alphabet for c in code)


async def generate_unique_short_code(db_session, max_attempts: int = 10) -> str:
    """
    Generate a unique short code that doesn't exist in the database.

    Args:
        db_session: Database session
        max_attempts: Maximum number of attempts to generate a unique code

    Returns:
        A unique short code

    Raises:
        RuntimeError: If unable to generate a unique code after max_attempts
    """
    from sqlalchemy import select
    from app.models.url import URLMapping

    for _ in range(max_attempts):
        code = generate_short_code()
        result = await db_session.execute(
            select(URLMapping).where(URLMapping.short_code == code)
        )
        if result.scalar_one_or_none() is None:
            return code

    raise RuntimeError("Failed to generate unique short code after maximum attempts")