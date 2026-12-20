import os

from cryptography.fernet import Fernet, InvalidToken


def get_cipher():
    key = os.getenv("BOT_TOKEN_ENCRYPTION_KEY")

    if not key:
        raise RuntimeError(
            "Не задан BOT_TOKEN_ENCRYPTION_KEY!"
        )

    try:
        return Fernet(key.encode())

    except Exception as error:
        raise RuntimeError(
            "Некорректный ключ шифрования!"
        ) from error


def encrypt_token(token: str) -> str:
    if not token:
        raise ValueError("Нельзя зашифровать пустой токен.")

    cipher = get_cipher()

    encrypted = cipher.encrypt(token.encode())

    return encrypted.decode()


def decrypt_token(encrypted_token: str) -> str:
    if not encrypted_token:
        raise ValueError("Передан пустой зашифрованный токен.")

    cipher = get_cipher()

    try:
        decrypted = cipher.decrypt(
            encrypted_token.encode()
        )

        return decrypted.decode()

    except InvalidToken as error:
        raise ValueError(
            "Не удалось расшифровать токен. "
            "Проверьте ключ шифрования."
        ) from error
