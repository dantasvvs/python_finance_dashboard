import json
from pathlib import Path
from typing import Dict, List


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"
TRANSACTIONS_FILE = DATA_DIR / "transactions.json"


def ensure_data_files() -> None:
    """Garante que os arquivos JSON existam antes do sistema abrir."""
    DATA_DIR.mkdir(exist_ok=True)

    if not USERS_FILE.exists():
        USERS_FILE.write_text("[]", encoding="utf-8")

    if not TRANSACTIONS_FILE.exists():
        TRANSACTIONS_FILE.write_text("[]", encoding="utf-8")


def load_json(file_path: Path) -> List[Dict]:
    ensure_data_files()

    try:
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def save_json(file_path: Path, data: List[Dict]) -> None:
    ensure_data_files()

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load_users() -> List[Dict]:
    return load_json(USERS_FILE)


def load_transactions() -> List[Dict]:
    return load_json(TRANSACTIONS_FILE)


def save_transactions(transactions: List[Dict]) -> None:
    save_json(TRANSACTIONS_FILE, transactions)
