from fastapi import FastAPI, Request
from pydantic import BaseModel
from kafka import KafkaConsumer
import json
import time
import hmac
import hashlib
import os
import httpx
import asyncio
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="FinFlow Processing Service")

ACCOUNT_SERVICE_URL = "http://account-service:8000"
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
HMAC_SECRET = os.getenv("HMAC_SECRET", "finflow-internal-secret-key-2025")

class TransactionUpdate(BaseModel):
    transaction_id: str
    status: str
    message: str = ""

def generate_hmac_signature(payload: str, timestamp: str, nonce: str) -> str:
    message = f"{payload}{timestamp}{nonce}"
    return hmac.new(
        HMAC_SECRET.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

async def update_transaction_status(transaction_id: str, status: str, message: str = ""):
    """Send HMAC-protected request to update transaction status"""
    try:
        timestamp = str(int(time.time()))
        nonce = os.urandom(16).hex()
        
        payload = {
            "transaction_id": transaction_id,
            "status": status,
            "message": message,
            "processed_at": datetime.utcnow().isoformat()
        }
        
        payload_str = json.dumps(payload, sort_keys=True)
        signature = generate_hmac_signature(payload_str, timestamp, nonce)

        headers = {
            "X-HMAC-Signature": signature,
            "X-Timestamp": timestamp,
            "X-Nonce": nonce,
            "Content-Type": "application/json"
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{ACCOUNT_SERVICE_URL}/api/transactions/{transaction_id}/update-status/",
                json=payload,
                headers=headers,
                timeout=10.0
            )
            if response.status_code == 200:
                logger.info(f"✅ Updated transaction {transaction_id} to {status}")
            else:
                logger.error(f"Failed to update: {response.status_code}")
    except Exception as e:
        logger.error(f"Error updating transaction: {e}")

async def consume_kafka():
    """Kafka Consumer Background Task"""
    consumer = KafkaConsumer(
        'transaction.created',
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        group_id='processing-group',
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )
    
    logger.info("🚀 Kafka consumer started...")
    
    while True:
        try:
            for message in consumer:
                event = message.value
                logger.info(f"Received transaction event: {event}")
                
                transaction_id = event.get('id') or event.get('transaction_id')
                
                # Simulate processing time
                await asyncio.sleep(3)
                
                # Mock processing result
                new_status = "COMPLETED" if hash(str(transaction_id)) % 3 != 0 else "FAILED"
                msg = "Payment processed successfully" if new_status == "COMPLETED" else "Processing failed"
                
                await update_transaction_status(transaction_id, new_status, msg)
        except Exception as e:
            logger.error(f"Kafka error: {e}")
            await asyncio.sleep(5)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(consume_kafka())

@app.get("/")
async def health():
    return {"service": "processing-service", "status": "running"}

@app.get("/health")
async def detailed_health():
    return {"service": "processing-service", "kafka": "connected", "status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)