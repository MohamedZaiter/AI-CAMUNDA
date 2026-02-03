import os
import sys
import asyncio
import uuid
from pyzeebe import ZeebeClient, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

async def trigger_test_ticket():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    
    # Sample ticket data
    ticket_payload = {
        "ticketId": f"TKT-{uuid.uuid4().hex[:6].upper()}",
        "subject": "VPN Access Denied",
        "description": "I am unable to login to the VPN. It says my password expired, but I just changed it yesterday. This is urgent as I have a client meeting.",
        "userEmail": "employee@example.com"
    }

    logger.info(f"Connecting to Zeebe at {zeebe_address}...")
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        client = ZeebeClient(channel)
        
        logger.info(f"Starting process 'AI_Tech_Support_Process' with ticket {ticket_payload['ticketId']}...")
        process_instance_key = await client.run_process("AI_Tech_Support_Process", variables=ticket_payload)
        logger.success(f"Process instance started! Key: {process_instance_key}")
        logger.info("Monitor the progress in Camunda Operate: http://localhost:8088")
        
    except Exception as e:
        logger.error(f"Failed to start process: {e}")

if __name__ == "__main__":
    asyncio.run(trigger_test_ticket())
