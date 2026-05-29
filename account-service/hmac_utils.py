import hmac
import hashlib
import time
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed
import logging

logger = logging.getLogger(__name__)

HMAC_SECRET = getattr(settings, 'HMAC_SECRET', 'finflow-internal-secret-key-2025')
TIMESTAMP_TOLERANCE = 300  # 5 minutes

def verify_hmac_signature(request):
    """Verify HMAC signature with timestamp and nonce protection"""
    signature = request.headers.get('X-HMAC-Signature')
    timestamp = request.headers.get('X-Timestamp')
    nonce = request.headers.get('X-Nonce')

    if not all([signature, timestamp, nonce]):
        raise AuthenticationFailed("Missing HMAC headers")

    try:
        timestamp = int(timestamp)
    except ValueError:
        raise AuthenticationFailed("Invalid timestamp")

    # Timestamp tolerance check
    if abs(int(time.time()) - timestamp) > TIMESTAMP_TOLERANCE:
        raise AuthenticationFailed("Timestamp expired")

    # Build message for signature
    body = request.body.decode('utf-8') if request.body else ""
    message = f"{body}{timestamp}{nonce}"

    expected_signature = hmac.new(
        HMAC_SECRET.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, signature):
        raise AuthenticationFailed("Invalid HMAC signature")

    logger.info(f"✅ HMAC verification passed for nonce: {nonce[:8]}...")
    return True