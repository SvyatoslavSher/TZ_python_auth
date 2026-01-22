from jose import jwt, JWTError
from datetime import datetime, timedelta
from django.conf import settings
from .models import BlacklistedToken
 
SECRET_KEY = getattr(settings, 'JWT_SECRET_KEY', 'insecure-secret-for-demo')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(email: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": email, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> str:
    if BlacklistedToken.objects.filter(token=token).exists():
        raise ValueError("Токен отозван")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise ValueError("Invalid token")
        return email
    except JWTError:
        raise ValueError("Invalid token")