import os

from dotenv import load_dotenv


load_dotenv()


BOT_TOKEN = os.getenv("BOT_TOKEN")

OWNER_ID_RAW = os.getenv("OWNER_ID")

if OWNER_ID_RAW:
    try:
        OWNER_ID = int(OWNER_ID_RAW)
    except ValueError as error:
        raise RuntimeError(
            "OWNER_ID должен содержать только цифры."
        ) from error
else:
    OWNER_ID = None


PROJECT_NAME = "PoderBot"
VERSION = "0.1.0"

MAX_CHILD_BOTS = 10

DB_PATH = "database/poderbot.db"
