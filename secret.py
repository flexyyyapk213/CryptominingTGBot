from dotenv import load_dotenv
from dataclasses import dataclass
import os

load_dotenv()

@dataclass(frozen=True)
class Tokens:
    BOT_TOKEN: str = os.getenv('BOT_TOKEN')