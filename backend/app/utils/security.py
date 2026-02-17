"""
Security utilities for authentication and authorization
"""
from datetime import datetime, timedelta
from typing import Optional, Union
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)


def create_access_token(
    subject: Union[str, int],
    role: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create JWT access token
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode = {
        "sub": str(subject),
        "role": role,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(
    subject: Union[str, int],
    role: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create JWT refresh token
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    
    to_encode = {
        "sub": str(subject),
        "role": role,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """
    Decode and validate JWT token
    Returns payload if valid, None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def validate_token_type(payload: dict, expected_type: str = "access") -> bool:
    """Validate that token is of expected type"""
    return payload.get("type") == expected_type


class ContentModerator:
    """
    Simple content moderation utility
    Checks for potentially sensitive content
    """
    
    # Patterns that might indicate personal contact info
    CONTACT_PATTERNS = [
        r'\b\d{10}\b',  # 10-digit phone numbers
        r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # Phone formats
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
        r'\b\d{5,6}\b',  # Postal codes
    ]
    
    # Keywords to flag for review
    FLAG_KEYWORDS = [
        "phone number", "email", "address", "money", "payment",
        "bank", "account", "password", "credit card", "send money",
        "meet in person", "come visit", "my house", "home address"
    ]
    
    @classmethod
    def check_content(cls, content: str) -> dict:
        """
        Check content for potentially sensitive information
        Returns dict with 'safe' boolean and 'flags' list
        """
        import re
        
        content_lower = content.lower()
        flags = []
        
        # Check for contact patterns
        for pattern in cls.CONTACT_PATTERNS:
            if re.search(pattern, content):
                flags.append("potential_contact_info")
                break
        
        # Check for flag keywords
        for keyword in cls.FLAG_KEYWORDS:
            if keyword in content_lower:
                flags.append(f"keyword: {keyword}")
        
        return {
            "safe": len(flags) == 0,
            "flags": flags,
            "requires_review": len(flags) > 0
        }
    
    @classmethod
    def redact_contact_info(cls, content: str) -> str:
        """
        Redact potential contact information from content
        """
        import re
        
        redacted = content
        for pattern in cls.CONTACT_PATTERNS:
            redacted = re.sub(pattern, "[REDACTED]", redacted)
        
        return redacted
