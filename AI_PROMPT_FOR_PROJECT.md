# AI PROMPT: Build AI-Based Autonomous Tech Support System

## PROJECT CONTEXT
You are tasked with creating a complete AI-powered autonomous tech support system using Camunda 8 (BPMN workflow engine) and GROQ API. The system will automatically handle support tickets in three categories: Security, Telecom, and IT Support.

## SYSTEM REQUIREMENTS

### Technology Stack
- **Workflow Engine**: Camunda 8 (Zeebe) running on Docker
- **AI Provider**: GROQ API (using Llama 3.1 70B model)
- **Programming Language**: Python 3.9+
- **Worker Framework**: PyZeebe
- **Modeling Tool**: Camunda Modeler (BPMN 2.0)
- **Database**: PostgreSQL (for future knowledge base storage)
- **Logging**: Loguru

### Environment Setup
- Camunda 8 runs on Docker Compose with these services:
  - Zeebe (workflow engine) on port 26500
  - Elasticsearch (data storage)
  - Operate (monitoring UI) on port 8081
  - Connectors (optional)

## PROJECT DELIVERABLES

You must create the following files and components:

### 1. BPMN WORKFLOW FILE (ai_tech_support.bpmn)

Create a complete BPMN 2.0 workflow with these components:

**Start Event:**
- Name: "Support Request Received"
- Input variables: ticketId, subject, description, userEmail, priority (optional)

**Service Tasks (AI-Powered Workers):**

1. **classify-ticket**: Classifies ticket into security/telecom/it
   - Input: subject, description, ticketId
   - Output: category, priority, urgency, subcategory, confidence, reasoning

2. **Exclusive Gateway**: Routes based on category
   - 3 outbound flows: security, telecom, it
   - Conditions: `category = "security"`, `category = "telecom"`, `category = "it"`

3. **analyze-security**: Deep analysis for security issues
   - Input: ticket data, category
   - Output: securityAnalysis (root_cause, affected_components, impact_assessment, recommended_actions, keywords, complexity)

4. **analyze-telecom**: Deep analysis for telecom issues
   - Input: ticket data, category
   - Output: telecomAnalysis (same structure as security)

5. **analyze-it**: Deep analysis for IT issues
   - Input: ticket data, category
   - Output: itAnalysis (same structure as security)

6. **Exclusive Gateway (Merge)**: Combines the three analysis paths

7. **search-knowledge**: Searches knowledge base using AI
   - Input: category, analysis keywords, description
   - Output: knowledgeBaseResults (array of relevant KB entries with relevance scores)

8. **generate-solution**: Creates solution using AI
   - Input: ticket data, analysis, KB results
   - Output: solution (solution_summary, detailed_steps, estimated_time, confidence, requires_human, additional_resources, preventive_measures)

9. **Exclusive Gateway**: Routes based on confidence
   - High confidence (≥0.8): Auto-send solution
   - Low confidence (<0.8): Escalate to human

10. **send-solution**: Automatically sends solution to user
    - Input: solution, userEmail
    - Output: solutionSent (boolean), sentTimestamp

11. **Human Agent Review (User Task)**: Manual review for low confidence
    - Assignee: support-agents
    - Form fields: solution review, approval/rejection

12. **collect-feedback**: Collects user feedback
    - Input: solution, ticketId
    - Output: feedback (rating, comments, resolved)

13. **update-knowledge**: Updates KB with learnings
    - Input: ticket data, solution, feedback
    - Output: knowledgeUpdated (boolean), newEntryId

**End Event:**
- Name: "Ticket Resolved"

**IMPORTANT**: Use Camunda 8 notation with zeebe:taskDefinition extensions for service tasks.

### 2. GROQ API CLIENT (groq_client.py)

Create a Python class `GroqClient` with these methods:

```python
class GroqClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None)
    
    def classify_ticket(self, ticket_description: str, ticket_subject: str = "") -> Dict[str, Any]:
        """
        Classifies ticket into category, priority, urgency
        Returns: {
            "category": "security|telecom|it",
            "priority": "critical|high|medium|low",
            "urgency": 1-5,
            "subcategory": "specific issue type",
            "confidence": 0.0-1.0,
            "reasoning": "brief explanation"
        }
        """
    
    def analyze_issue(self, category: str, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Performs deep analysis based on category
        Returns: {
            "root_cause": "likely root cause",
            "affected_components": ["list", "of", "components"],
            "impact_assessment": "description of impact",
            "recommended_actions": ["action1", "action2"],
            "keywords": ["keyword1", "keyword2"],
            "complexity": "simple|moderate|complex"
        }
        """
    
    def search_knowledge_base(self, query: str, category: str, kb_entries: List[Dict]) -> List[Dict]:
        """
        AI-powered semantic search of KB entries
        Returns: [{"kb_id": "id", "relevance": 0.95, "reason": "why relevant"}, ...]
        """
    
    def generate_solution(self, ticket_data: Dict, analysis: Dict, kb_results: List[Dict]) -> Dict[str, Any]:
        """
        Generates comprehensive solution
        Returns: {
            "solution_summary": "brief summary",
            "detailed_steps": ["step 1", "step 2", ...],
            "estimated_time": "time to resolve",
            "confidence": 0.0-1.0,
            "requires_human": true|false,
            "additional_resources": ["resource1", "resource2"],
            "preventive_measures": ["measure1", "measure2"]
        }
        """
```

**Requirements:**
- Use environment variable `GROQ_API_KEY` for authentication
- Use environment variable `GROQ_MODEL` for model selection (default: llama-3.1-70b-versatile)
- All responses must be valid JSON
- Strip markdown code blocks from responses
- Include comprehensive error handling
- Use loguru for logging
- Temperature settings: classification=0.3, analysis=0.4, search=0.2, solution=0.5

### 3. WORKERS (Python with PyZeebe)

Create these Zeebe worker files:

**classify_ticket_worker.py:**
- Task type: "classify-ticket"
- Timeout: 30000ms
- Uses GroqClient.classify_ticket()
- Returns classification results to workflow

**analyze_security_worker.py:**
- Task type: "analyze-security"
- Timeout: 60000ms
- Uses GroqClient.analyze_issue(category="security")

**analyze_telecom_worker.py:**
- Task type: "analyze-telecom"
- Timeout: 60000ms
- Uses GroqClient.analyze_issue(category="telecom")

**analyze_it_worker.py:**
- Task type: "analyze-it"
- Timeout: 60000ms
- Uses GroqClient.analyze_issue(category="it")

**search_knowledge_worker.py:**
- Task type: "search-knowledge"
- Timeout: 45000ms
- Uses KnowledgeManager to load KB entries
- Uses GroqClient.search_knowledge_base()

**generate_solution_worker.py:**
- Task type: "generate-solution"
- Timeout: 60000ms
- Uses GroqClient.generate_solution()

**send_solution_worker.py:**
- Task type: "send-solution"
- Timeout: 30000ms
- Simulates sending email/notification (use logger)

**collect_feedback_worker.py:**
- Task type: "collect-feedback"
- Timeout: 30000ms
- Simulates feedback collection

**update_knowledge_worker.py:**
- Task type: "update-knowledge"
- Timeout: 30000ms
- Appends new entries to KB JSON files

**Worker Template Structure:**
```python
from pyzeebe import ZeebeWorker, Job, create_insecure_channel
from loguru import logger
from dotenv import load_dotenv
import os

load_dotenv()

def main():
    # Initialize dependencies
    channel = create_insecure_channel(grpc_address=os.getenv('ZEEBE_ADDRESS', 'localhost:26500'))
    worker = ZeebeWorker(channel)
    
    @worker.task(task_type="task-name", timeout_ms=30000)
    def handle_task(job: Job) -> dict:
        # Process job
        variables = job.variables
        # ... processing logic ...
        return result_dict
    
    logger.success("Worker started")
    worker.work()

if __name__ == "__main__":
    main()
```

### 4. KNOWLEDGE BASES (JSON Files)

**security_kb.json** - Create 10 entries covering:
1. VPN Authentication Failure
2. Multi-Factor Authentication Issues
3. Account Lockout
4. Phishing/Suspicious Email
5. Malware/Virus Detection
6. Data Breach/Unauthorized Access
7. SSL/TLS Certificate Expired
8. Firewall Access Request
9. Password Reset
10. Security Audit/Compliance

**telecom_kb.json** - Create 10 entries covering:
1. VoIP Call Quality (Jitter/Latency)
2. SIP Trunk Registration Failure
3. Network Connectivity Issues
4. WiFi Performance Issues
5. Bandwidth Congestion
6. PBX System Down
7. Cannot Make Outbound Calls
8. Inbound Calls Not Routing
9. Voicemail Not Working
10. Network Port Configuration

**it_kb.json** - Create 10 entries covering:
1. Printer Not Working
2. Email Issues
3. Software Installation Problems
4. Slow Computer Performance
5. Blue Screen/System Crashes
6. Account Access Issues
7. File/Folder Permissions
8. Backup/Restore Issues
9. Software License Problems
10. Hardware Failure

**KB Entry Structure:**
```json
{
  "id": "CAT-001",
  "title": "Issue Title",
  "category": "security|telecom|it",
  "subcategory": "specific_type",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "problem": "Detailed problem description",
  "solution": "Step-by-step solution with numbered steps",
  "estimated_time": "X-Y minutes/hours",
  "priority": "critical|high|medium|low",
  "success_rate": 0.85,
  "related_ids": ["CAT-002", "CAT-003"]
}
```

### 5. CONFIGURATION FILES

**requirements.txt:**
```
pyzeebe==4.0.0
grpcio==1.62.0
protobuf==4.25.3
groq==0.9.0
pandas==2.2.0
numpy==1.26.4
psycopg2-binary==2.9.9
sqlalchemy==2.0.27
python-dotenv==1.0.1
pyyaml==6.0.1
requests==2.31.0
loguru==0.7.2
pytest==8.0.2
pytest-asyncio==0.23.5
jsonschema==4.21.1
pydantic==2.6.3
```

**.env.example:**
```
ZEEBE_ADDRESS=localhost:26500
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-70b-versatile
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tech_support_kb
DB_USER=postgres
DB_PASSWORD=postgres
LOG_LEVEL=INFO
CONFIDENCE_THRESHOLD=0.8
```

### 6. UTILITY MODULES

**utils/knowledge_manager.py:**
```python
class KnowledgeManager:
    def __init__(self, kb_directory="knowledge_base")
    def load_all(self) -> None
    def search(self, category: str, keywords: List[str]) -> List[Dict]
    def add_entry(self, category: str, entry: Dict) -> bool
    def get_by_id(self, entry_id: str) -> Optional[Dict]
```

### 7. DOCUMENTATION FILES

**README.md** - Include:
- Project overview
- Architecture diagram (text)
- Technology stack
- Setup instructions
- Project structure
- Implementation roadmap (5 phases)
- Resources and links

**IMPLEMENTATION_GUIDE.md** - Include:
- Phase 1: Environment Setup (Day 1)
  - Verify Camunda, install Modeler, get GROQ key, create directories, setup Python
- Phase 2: Deploy Workflow (Day 2)
  - Open BPMN, deploy to Zeebe, verify in Operate
- Phase 3: First Worker (Day 3)
  - Test GROQ client, run classification worker, test with sample
- Phase 4: Knowledge Base (Day 4)
  - Load KB files, create knowledge manager
- Phase 5: Additional Workers (Days 5-7)
  - Create all analysis, search, and solution workers
- Phase 6: Testing (Day 8)
  - Start all workers, run test cases, monitor results
- Phase 7: Monitoring (Days 9-10)
  - Create API, add metrics

**PROJECT_SUMMARY.md** - Include:
- What was built
- Delivered files list
- Workflow overview diagram
- Key features
- Quick start guide
- Implementation phases checklist
- Success metrics

### 8. TESTING

Create **tests/test_workers.py** with:
- Test classification with sample tickets
- Test each category analysis
- Test knowledge base search
- Test solution generation
- Mock Zeebe job objects

Create **test_tickets.json** with sample tickets:
```json
[
  {
    "ticketId": "TEST-SEC-001",
    "subject": "Suspicious Email Received",
    "description": "I received an email claiming to be from IT asking for my password...",
    "category": "security",
    "expected_priority": "high"
  },
  {
    "ticketId": "TEST-TEL-001",
    "subject": "VoIP Calls Dropping",
    "description": "Our phone calls keep dropping after a few minutes...",
    "category": "telecom",
    "expected_priority": "critical"
  },
  {
    "ticketId": "TEST-IT-001",
    "subject": "Cannot Print",
    "description": "Printer shows as offline when I try to print...",
    "category": "it",
    "expected_priority": "medium"
  }
]
```

## DETAILED REQUIREMENTS

### BPMN Workflow Specifics
1. Use Camunda 8 / Zeebe notation (not Camunda 7)
2. All service tasks must have `zeebe:taskDefinition` with type attribute
3. Gateway conditions must use FEEL expressions (e.g., `=category = "security"`)
4. Include proper sequence flows with IDs
5. Add BPMN diagram coordinates for visual layout
6. Ensure workflow is executable (isExecutable="true")

### AI Prompts for GROQ
Each AI call should include:
1. **System prompt**: Define role and output format (always JSON)
2. **User prompt**: Provide context and clear instructions
3. **Examples**: Show expected JSON structure
4. **Constraints**: Specify requirements (e.g., "respond ONLY with valid JSON")

### Error Handling
1. All workers must handle exceptions gracefully
2. Log errors with context (ticket ID, task type)
3. Return default/fallback values on error
4. Never crash the worker

### Logging
1. Use loguru for all logging
2. Log levels: INFO (general), SUCCESS (completed), ERROR (failures), DEBUG (details)
3. Include timestamps, worker name, ticket ID
4. Rotate logs (500 MB max)

### Knowledge Base Guidelines
1. Each entry must be realistic and actionable
2. Solutions should have 5-10 steps
3. Include estimated time (realistic)
4. Keywords should match common user language
5. Related IDs should reference similar issues

## PROJECT STRUCTURE
```
ai-tech-support/
├── ai_tech_support.bpmn
├── README.md
├── IMPLEMENTATION_GUIDE.md
├── PROJECT_SUMMARY.md
├── requirements.txt
├── .env.example
├── groq_client.py
├── workers/
│   ├── classify_ticket_worker.py
│   ├── analyze_security_worker.py
│   ├── analyze_telecom_worker.py
│   ├── analyze_it_worker.py
│   ├── search_knowledge_worker.py
│   ├── generate_solution_worker.py
│   ├── send_solution_worker.py
│   ├── collect_feedback_worker.py
│   └── update_knowledge_worker.py
├── knowledge_base/
│   ├── security_kb.json
│   ├── telecom_kb.json
│   └── it_kb.json
├── utils/
│   └── knowledge_manager.py
├── tests/
│   ├── test_workers.py
│   └── test_tickets.json
└── logs/
    └── .gitkeep
```

## TESTING SCENARIOS

Provide commands to test:

1. **Deploy Workflow:**
```bash
zbctl deploy ai_tech_support.bpmn --address localhost:26500 --insecure
```

2. **Start Process Instance:**
```bash
zbctl create instance AI_Tech_Support_Process \
  --variables '{"ticketId": "TEST-001", "subject": "VPN Issue", "description": "Cannot connect to VPN"}' \
  --address localhost:26500 --insecure
```

3. **Start Worker:**
```bash
python classify_ticket_worker.py
```

## SUCCESS CRITERIA

The project is complete when:
1. ✅ BPMN workflow deploys without errors
2. ✅ All 9 workers start successfully
3. ✅ Sample ticket processes end-to-end
4. ✅ High-confidence tickets auto-resolve
5. ✅ Low-confidence tickets escalate to human task
6. ✅ Knowledge base searches return relevant results
7. ✅ Solutions are detailed and actionable
8. ✅ All documentation is clear and complete

## ADDITIONAL INSTRUCTIONS

1. **Code Quality**: Use type hints, docstrings, and follow PEP 8
2. **Security**: Never hardcode API keys, use environment variables
3. **Modularity**: Each worker should be independent and reusable
4. **Scalability**: Design for multiple worker instances
5. **Maintainability**: Clear variable names, comments where needed

## FINAL DELIVERABLE

Create all files listed above with production-ready code that:
- Works out of the box (after environment setup)
- Is well-documented
- Handles errors gracefully
- Uses best practices
- Is ready for deployment

The system should autonomously handle tech support tickets from intake to resolution, using AI to classify, analyze, search, and solve problems, only escalating to humans when confidence is low.
