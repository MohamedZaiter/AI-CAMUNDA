import os
import sys
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

def main():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        worker = ZeebeWorker(channel)
    except Exception as e:
        logger.error(f"Failed to initialize worker: {e}")
        return

    @worker.task(task_type="collect-feedback", timeout_ms=30000)
    def collect_feedback(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        
        logger.info(f"Collecting feedback for ticket {ticket_id}")
        
        # Simulate feedback collection. In a real app, this might wait for a user response.
        # For simulation, we return a positive feedback.
        return {
            "feedback": {
                "rating": 5,
                "comments": "Great service, issues fixed quickly!",
                "resolved": True
            }
        }

    logger.success(f"Collect Feedback Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
