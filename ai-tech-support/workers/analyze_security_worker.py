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

    @worker.task(task_type="analyze-security", timeout_ms=60000)
    def analyze_security(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        logger.info(f"Analyzing security ticket {ticket_id}")
        
        try:
            analysis = groq_client.analyze_issue("security", variables)
            logger.success(f"Security analysis complete for {ticket_id}")
            return {"securityAnalysis": analysis}
        except Exception as e:
            logger.error(f"Error analyzing security ticket {ticket_id}: {e}")
            return {"securityAnalysis": {"error": str(e)}}

    logger.success(f"Analyze Security Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
