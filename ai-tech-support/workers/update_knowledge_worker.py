import os
import sys
import uuid
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.knowledge_manager import KnowledgeManager

load_dotenv()

def main():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        worker = ZeebeWorker(channel)
        kb_manager = KnowledgeManager(kb_directory="knowledge_base")
    except Exception as e:
        logger.error(f"Failed to initialize worker: {e}")
        return

    @worker.task(task_type="update-knowledge", timeout_ms=30000)
    def update_knowledge(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        category = variables.get("category")
        solution = variables.get("solution", {})
        feedback = variables.get("feedback", {})
        
        # Only update if feedback says it's resolved and high quality
        if feedback.get("resolved") and feedback.get("rating", 0) >= 4:
            logger.info(f"Updating KB for ticket {ticket_id}")
            
            new_entry = {
                "id": f"NEW-{uuid.uuid4().hex[:6].upper()}",
                "title": variables.get("subject"),
                "category": category,
                "problem": variables.get("description"),
                "solution": "\n".join(solution.get("detailed_steps", [])),
                "estimated_time": solution.get("estimated_time"),
                "priority": variables.get("priority", "medium"),
                "success_rate": 1.0, # Since it worked for this user
                "keywords": solution.get("keywords", [])
            }
            
            success = kb_manager.add_entry(category, new_entry)
            return {
                "knowledgeUpdated": success,
                "newEntryId": new_entry["id"] if success else None
            }
        
        logger.info(f"Skipping KB update for ticket {ticket_id} (not resolved or low rating)")
        return {"knowledgeUpdated": False}

    logger.success(f"Update Knowledge Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
