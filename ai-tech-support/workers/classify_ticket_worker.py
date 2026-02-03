import os
import sys
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

# Add parent directory to path to import GroqClient
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from groq_client import GroqClient

load_dotenv()

def main():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        worker = ZeebeWorker(channel)
        groq_client = GroqClient()
    except Exception as e:
        logger.error(f"Failed to initialize worker: {e}")
        return

    @worker.task(task_type="classify-ticket", timeout_ms=30000)
    def classify_ticket(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        subject = variables.get("subject", "")
        description = variables.get("description", "")
        
        logger.info(f"Classifying ticket {ticket_id}: {subject}")
        
        try:
            result = groq_client.classify_ticket(description, subject)
            logger.success(f"Ticket {ticket_id} classified as {result.get('category')}")
            return result
        except Exception as e:
            logger.error(f"Error classifying ticket {ticket_id}: {e}")
            return {
                "category": "it",
                "priority": "medium",
                "confidence": 0.0,
                "error": str(e)
            }

    logger.success(f"Classify Ticket Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
