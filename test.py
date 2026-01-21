def get_current_user_id_verify(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials

    try:
        payload = decode_verification_token(token)
        return payload["user_id"]

    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired verification token")


a = int