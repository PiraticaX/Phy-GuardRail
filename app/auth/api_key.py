from fastapi import Header, HTTPException, status

# 🔐 TEMP: In production this comes from DB / Vault / Env
VALID_API_KEYS = {
    "dev-key-123": {
        "client_name": "internal-dev",
        "role": "admin"
    },
    "qsaas-key-456": {
        "client_name": "qsaas-platform",
        "role": "service"
    }
}


def verify_api_key(x_api_key: str = Header(...)):
    """
    Verifies API key passed via X-API-Key header
    """
    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

    return VALID_API_KEYS[x_api_key]

