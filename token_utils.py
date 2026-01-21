import secrets
from datetime import datetime, timezone
from passlib.context import CryptContext

pwd_ctx = CryptContext(schemes=["argon2"], deprecated="auto")

def generate_raw_refresh_token():
    token = secrets.token_urlsafe(64)
    return token

def hash_refresh_token(raw_token) :
    hash_token = pwd_ctx.hash(raw_token)
    return hash_token

def verify_refresh_token(raw_token, hashed):
    bools = pwd_ctx.verify(raw_token, hashed)
    return bools
def utc_now():
    return datetime.now(timezone.utc)
