import hashlib
from typing import Dict, Optional

from app.data_manager import load_users


def hash_password(password: str) -> str:
    """Gera um hash simples para a senha local."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def authenticate(username: str, password: str) -> Optional[Dict]:
    """Valida o login comparando o hash da senha com o JSON local."""
    users = load_users()
    password_hash = hash_password(password)

    for user in users:
        if user["username"] == username and user["password_hash"] == password_hash:
            return user

    return None

