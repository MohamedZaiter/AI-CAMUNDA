import os
import sys
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from groq_client import GroqClient
from utils.knowledge_manager import KnowledgeManager

load_dotenv()

def main():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        worker = ZeebeWorker(channel)
        groq_client = GroqClient()
        kb_manager = KnowledgeManager(kb_directory="knowledge_base")
    except Exception as e:
        logger.error(f"Failed to initialize worker: {e}")
        return

    @worker.task(task_type="search-knowledge", timeout_ms=45000)
    def search_knowledge(job: Job) -> dict:
        variables = job.variables
        ticket_id = variables.get("ticketId")
        category = variables.get("category")
        description = variables.get("description")
        
        # Determine which analysis result to use
        analysis = variables.get(f"{category}Analysis", {})
        keywords = analysis.get("keywords", [])
        
        logger.info(f"Searching KB for ticket {ticket_id} type {category}")
        
        try:
            # Get entries from KB
            kb_entries = kb_manager.get_all_by_category(category)
            
            # Use Groq for semantic search
            query = f"{description} " + " ".join(keywords)
            kb_results = groq_client.search_knowledge_base(query, category, kb_entries)
            
            logger.success(f"KB search complete for {ticket_id}, found {len(kb_results)} results")
            return {"knowledgeBaseResults": kb_results}
        except Exception as e:
            logger.error(f"Error searching KB for ticket {ticket_id}: {e}")
            return {"knowledgeBaseResults": []}

    logger.success(f"Search Knowledge Worker started on {zeebe_address}")
    worker.work()

if __name__ == "__main__":
    main()
