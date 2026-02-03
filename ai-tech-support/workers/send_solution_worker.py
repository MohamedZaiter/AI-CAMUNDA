import os
import sys
import datetime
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

    @worker.task(task_type="send-solution", timeout_ms=30000)
    def send_solution(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        user_email = variables.get("userEmail")
        solution = variables.get("solution", {})
        
        logger.info(f"Sending solution for ticket {ticket_id} to {user_email}")
        
        # In a real app, this would send an email. For now, we simulate it.
        logger.success(f"Ticket {ticket_id} Solution: {solution.get('solution_summary')}")
        
        return {
            "solutionSent": True,
            "sentTimestamp": datetime.datetime.now().isoformat()
        }

    logger.success(f"Send Solution Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
