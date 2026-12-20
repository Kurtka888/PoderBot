import os

from cryptography.fernet import Fernet, InvalidToken

def get_cipher():
key = os.getenv("BOT_TOKEN_ENCRYPTION_KEY")

if not key:
    raise RuntimeError(
        "Не задан ключ BOT_TOKEN_ENCRYPTION_KEY!"
    )

return Fernet(key.encode())

def encrypt_token(token: str) -> str:
cipher = get_cipher()

return cipher.encrypt(
    token.encode()
).decode()

def decrypt_token(encrypted_token: str) -> str:
cipher = get_cipher()

try:
    return cipher.decrypt(
        encrypted_token.encode()
    ).decode()

except InvalidToken:
    raise ValueError(
        "Не удалось расшифровать токен."
    )
