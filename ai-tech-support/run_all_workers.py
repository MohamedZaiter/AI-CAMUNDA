import os
import sys
import uuid
import datetime
import asyncio
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from groq_client import GroqClient
from utils.knowledge_manager import KnowledgeManager

load_dotenv()

async def main():
    zeebe_address = os.getenv('ZEEBE_ADDRESS', 'localhost:26500')
    logger.info(f"Initializing AI Tech Support Workers on {zeebe_address}...")
    
    try:
        channel = create_insecure_channel(grpc_address=zeebe_address)
        worker = ZeebeWorker(channel)
        groq_client = GroqClient()
        kb_manager = KnowledgeManager(kb_directory="knowledge_base")
    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        return

    # 1. Classify Ticket Worker
    @worker.task(task_type="classify-ticket", timeout_ms=30000)
    async def classify_ticket(job: Job) -> dict:
        vars = job.variables
        logger.info(f"Classifying ticket {vars.get('ticketId')}: {vars.get('subject')}")
        try:
            result = groq_client.classify_ticket(vars.get("description", ""), vars.get("subject", ""))
            logger.success(f"Ticket {vars.get('ticketId')} classified: {result.get('category')}")
            return result
        except Exception as e:
            logger.error(f"Classification error: {e}")
            return {"category": "it", "priority": "medium", "confidence": 0.0}

    # 2-4. Analysis Workers (Security, Telecom, IT)
    @worker.task(task_type="analyze-security", timeout_ms=60000)
    async def analyze_security(job: Job) -> dict:
        vars = job.variables
        logger.info(f"Analyzing Security ticket {vars.get('ticketId')}")
        try:
            analysis = groq_client.analyze_issue("security", vars)
            return {"securityAnalysis": analysis}
        except Exception as e:
            logger.error(f"Security analysis error: {e}")
            return {"securityAnalysis": {"error": str(e)}}

    @worker.task(task_type="analyze-telecom", timeout_ms=60000)
    async def analyze_telecom(job: Job) -> dict:
        vars = job.variables
        logger.info(f"Analyzing Telecom ticket {vars.get('ticketId')}")
        try:
            analysis = groq_client.analyze_issue("telecom", vars)
            return {"telecomAnalysis": analysis}
        except Exception as e:
            logger.error(f"Telecom analysis error: {e}")
            return {"telecomAnalysis": {"error": str(e)}}

    @worker.task(task_type="analyze-it", timeout_ms=60000)
    async def analyze_it(job: Job) -> dict:
        vars = job.variables
        logger.info(f"Analyzing IT ticket {vars.get('ticketId')}")
        try:
            analysis = groq_client.analyze_issue("it", vars)
            return {"itAnalysis": analysis}
        except Exception as e:
            logger.error(f"IT analysis error: {e}")
            return {"itAnalysis": {"error": str(e)}}

    # 5. Search Knowledge Worker
    @worker.task(task_type="search-knowledge", timeout_ms=45000)
    async def search_knowledge(job: Job) -> dict:
        vars = job.variables
        category = vars.get("category")
        analysis = vars.get(f"{category}Analysis", {})
        query = f"{vars.get('description')} " + " ".join(analysis.get("keywords", []))
        
        logger.info(f"Searching KB for {vars.get('ticketId')} ({category})")
        try:
            kb_entries = kb_manager.get_all_by_category(category)
            kb_results = groq_client.search_knowledge_base(query, category, kb_entries)
            return {"knowledgeBaseResults": kb_results}
        except Exception as e:
            logger.error(f"KB search error: {e}")
            return {"knowledgeBaseResults": []}

    # 6. Generate Solution Worker
    @worker.task(task_type="generate-solution", timeout_ms=60000)
    async def generate_solution(job: Job) -> dict:
        vars = job.variables
        category = vars.get("category")
        analysis = vars.get(f"{category}Analysis", {})
        kb_results = vars.get("knowledgeBaseResults", [])
        
        logger.info(f"Generating solution for {vars.get('ticketId')}")
        try:
            solution = groq_client.generate_solution(vars, analysis, kb_results)
            logger.success(f"Solution ready for {vars.get('ticketId')} (conf: {solution.get('confidence')})")
            return {"solution": solution}
        except Exception as e:
            logger.error(f"Solution generation error: {e}")
            return {"solution": {"error": str(e), "confidence": 0.0}}

    # 7. Send Solution Worker
    @worker.task(task_type="send-solution", timeout_ms=30000)
    async def send_solution(job: Job) -> dict:
        vars = job.variables
        logger.info(f"Sending solution for {vars.get('ticketId')} to {vars.get('userEmail')}")
        logger.success(f"FINAL SOLUTION: {vars.get('solution', {}).get('solution_summary')}")
        return {"solutionSent": True, "sentTimestamp": datetime.datetime.now().isoformat()}

    # 8. Collect Feedback Worker
    @worker.task(task_type="collect-feedback", timeout_ms=30000)
    async def collect_feedback(job: Job) -> dict:
        logger.info(f"Collecting feedback for {job.variables.get('ticketId')}")
        return {"feedback": {"rating": 5, "comments": "Automated positive feedback", "resolved": True}}

    # 9. Update Knowledge Worker
    @worker.task(task_type="update-knowledge", timeout_ms=30000)
    async def update_knowledge(job: Job) -> dict:
        vars = job.variables
        feedback = vars.get("feedback", {})
        if feedback.get("resolved") and feedback.get("rating", 0) >= 4:
            logger.info(f"Updating KB with new insight from {vars.get('ticketId')}")
            solution = vars.get("solution", {})
            new_entry = {
                "id": f"NEW-{uuid.uuid4().hex[:6].upper()}",
                "title": vars.get("subject"),
                "category": vars.get("category"),
                "problem": vars.get("description"),
                "solution": "\n".join(solution.get("detailed_steps", [])),
                "estimated_time": solution.get("estimated_time"),
                "priority": vars.get("priority", "medium"),
                "success_rate": 1.0,
                "keywords": solution.get("keywords", [])
            }
            success = kb_manager.add_entry(vars.get("category"), new_entry)
            return {"knowledgeUpdated": success, "newEntryId": new_entry["id"] if success else None}
        return {"knowledgeUpdated": False}

    logger.success("All 9 workers are running! Press Ctrl+C to stop.")
    await worker.work()

if __name__ == "__main__":
    asyncio.run(main())
