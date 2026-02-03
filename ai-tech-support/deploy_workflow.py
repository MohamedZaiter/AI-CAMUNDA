import os
import sys
import asyncio
from pyzeebe import ZeebeClient, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

async def deploy():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    bpmn_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_tech_support.bpmn")
    
    if not os.path.exists(bpmn_file):
        logger.error(f"BPMN file not found: {bpmn_file}")
        return

    logger.info(f"Connecting to Zeebe at {zeebe_address}...")
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        client = ZeebeClient(channel)
        
        logger.info(f"Deploying {bpmn_file}...")
        await client.deploy_resource(bpmn_file)
        logger.success("Workflow deployed successfully!")
        
    except Exception as e:
        logger.error(f"Failed to deploy workflow: {e}")

if __name__ == "__main__":
    asyncio.run(deploy())
