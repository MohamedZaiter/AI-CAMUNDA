# 🤖 AI-Based Autonomous Tech Support System

![AI Tech Support Banner](ai_camunda_support_banner_1770130778774.png)

## 🌟 Overview
Elevate your tech support with a state-of-the-art **autonomous ticketing system**. This project integrates **Camunda 8 (Zeebe)** for robust workflow orchestration and the **GROQ API (Llama 3.1 70B)** for intelligent, context-aware decision-making.

The system automatically:
1.  **Classifies** incoming tickets (Security, Telecom, IT).
2.  **Analyzes** technical issues with domain-specific AI workers.
3.  **Searches** dynamic knowledge bases for historical solutions.
4.  **Generates** detailed, high-confidence resolutions.
5.  **Escalates** complex cases to human agents seamlessly.
6.  **Learns** from feedback to improve its own knowledge base.

---

## 🛠️ Technology Stack

| Component | Technology |
| :--- | :--- |
| **Workflow Engine** | Camunda 8 (Zeebe Self-Managed) |
| **Orchestration** | BPMN 2.0 |
| **Intelligence** | GROQ API (Llama 4 Scout 17B) |
| **Implementation** | Python 3.12+ |
| **Worker Framework**| PyZeebe |
| **Database** | JSON-based Knowledge Bases |

---

## 🚀 Getting Started

### 1. Prerequisites
- **Docker & Docker Compose** installed.
- **Python 3.12+** installed.
- A **GROQ API Key**.

### 2. Infrastructure Setup
Spin up the Camunda 8 stack (Zeebe, Operate, Tasklist, Elasticsearch):
```powershell
cd docker-compose-8.8
docker-compose up -d
```
*Wait until all containers are healthy (check `docker ps`).*

### 3. Python Environment
Install the required dependencies:
```bash
cd ai-tech-support
pip install -r requirements.txt
```

### 4. Configuration
Create a `.env` file in the `ai-tech-support` directory:
```env
ZEEBE_ADDRESS=127.0.0.1:26500
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
LOG_LEVEL=INFO
```

---

## 🎬 How to Run & Test

### Step 1: Deploy the Workflow
Upload the BPMN process to the Zeebe engine:
```bash
python deploy_workflow.py
```

### Step 2: Start the AI Workers
Launch all autonomous workers to handle the service tasks:
```bash
python run_all_workers.py
```

### Step 3: Trigger a Test Ticket
Create a simulated support request:
```bash
python test_ticket.py
```

---

## 📊 Monitoring the Magic

### Camunda Operate
Monitor your process instances in real-time:
🔗 **URL**: [http://localhost:8088/operate](http://localhost:8088/operate)
🔑 **Credentials**: `demo` / `demo`

> **Note**: Look for the **AI_Tech_Support_Process**. You can see the path the ticket took, from classification to final resolution.

### Camunda Tasklist
For low-confidence tickets, check the human task queue:
🔗 **URL**: [http://localhost:8088/tasklist](http://localhost:8088/tasklist)

---

## 🛡️ Project Structure
```text
ai-tech-support/
├── ai_tech_support.bpmn      # The core BPMN process definition
├── run_all_workers.py        # Central script to run all AI workers
├── groq_client.py            # AI logic and prompt engineering
├── knowledge_base/           # Domain-specific intelligence (JSON)
├── workers/                  # Individual task handlers
├── tests/                    # Ticket samples and unit tests
└── utils/                    # Shared utilities
```

---

## 📈 Features & Capabilities
- **Semantic Search**: Uses AI to find relevant solutions in the KB even without exact keyword matches.
- **High Confidence Auto-Reply**: Tickets with confidence >= 0.8 are resolved without human intervention.
- **Continuous Learning**: Positive user feedback automatically updates the knowledge base with new insights.
- **Multi-Domain**: Specialized tracks for Security (phishing, access), Telecom (VoIP, connectivity), and IT (hardware, software).

---

