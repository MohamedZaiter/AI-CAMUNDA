import os
import sys
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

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

    @worker.task(task_type="generate-solution", timeout_ms=60000)
    def generate_solution(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        category = variables.get("category")
        analysis = variables.get(f"{category}Analysis", {})
        kb_results = variables.get("knowledgeBaseResults", [])
        
        logger.info(f"Generating solution for ticket {ticket_id}")
        
        try:
            solution = groq_client.generate_solution(variables, analysis, kb_results)
            logger.success(f"Solution generated for {ticket_id} with confidence {solution.get('confidence')}")
            return {"solution": solution}
        except Exception as e:
            logger.error(f"Error generating solution for {ticket_id}: {e}")
            return {"solution": {"error": str(e), "confidence": 0.0}}

    logger.success(f"Generate Solution Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
