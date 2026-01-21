import jwt
import os
import uuid
from typing import Dict
from datetime import datetime, timedelta, timezone


secret_key = "odwhfh9t3hoheyfhrt38oht39th3th4hegh9ugv8tf&&$E^TT*6g8*F^&FVYV#$4h"
ALGORITHM = "HS256"

def encode_token(data: Dict, expiry_min: int = 15) -> str:
  
    to_encode = data.copy()
    now = datetime.now(timezone.utc)

    # consistent issued-at and expiry
    to_encode.setdefault("iat", now)
    to_encode.setdefault("exp", now + timedelta(minutes=expiry_min))

    to_encode.setdefault("type", "access")

    to_encode.setdefault("jti", uuid.uuid4().hex)

    token = jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)
    return token

def encode_token_verify(payload: dict, minutes: int = 15):
    """Generate EMAIL VERIFICATION token"""

    now = datetime.now(timezone.utc)

    payload = payload.copy()
    payload["iat"] = now
    payload["exp"] = now + timedelta(minutes=minutes)

    # REMOVE ACCESS TYPE IF PRESENT
    if "type" in payload:
        del payload["type"]

    return jwt.encode(payload, secret_key, algorithm=ALGORITHM)

def decode_token(token: str) -> Dict:
    try:
        payload = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise
    except jwt.InvalidTokenError:
        raise
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Token is not an access token")

    return payload

def decode_verification_token(token: str):
    try:
        payload = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise
    except jwt.InvalidTokenError:
        raise

    if payload.get("purpose") != "email_verify":
        raise jwt.InvalidTokenError("Token is not an email verification token")
    
    return payload
