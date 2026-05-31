import base64
from cryptography.fernet import Fernet

from app.core.config import settings
from app.models.credential import Credential


def _get_cipher() -> Fernet:
    raw = settings.SECRET_KEY.encode().ljust(32, b"\0")[:32]
    key = base64.urlsafe_b64encode(raw)
    return Fernet(key)


def encrypt_value(value: str) -> str:
    return _get_cipher().encrypt(value.encode()).decode()


def decrypt_value(value: str) -> str:
    return _get_cipher().decrypt(value.encode()).decode()


def save_credential(db, site: str, email: str, password: str) -> Credential:
    existing = db.query(Credential).filter(Credential.site == site).first()
    if existing:
        existing.email = encrypt_value(email)
        existing.password = encrypt_value(password)
    else:
        existing = Credential(
            site=site,
            email=encrypt_value(email),
            password=encrypt_value(password),
        )
        db.add(existing)
    db.commit()
    return existing


def get_credential(db, site: str) -> tuple[str, str] | None:
    cred = db.query(Credential).filter(Credential.site == site).first()
    if not cred:
        return None
    return (
        decrypt_value(cred.email),
        decrypt_value(cred.password),
    )
