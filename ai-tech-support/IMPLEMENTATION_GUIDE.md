# Implementation Guide

## Phase 1: Environment Setup
1. **Docker**: Start the Camunda 8 stack.
   ```bash
   cd ../docker-compose-8.8
   docker-compose up -d
   ```
2. **Python**: Create a virtual environment and install dependencies.
   ```bash
   python -m venv venv
   source venv/bin/activate  # Or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
3. **API Key**: Get a GROQ API key from [Groq Console](https://console.groq.com/) and add it to `.env`.

## Phase 2: Deploy Workflow
1. Open `ai_tech_support.bpmn` in Camunda Modeler.
2. Click "Deploy" to send it to your local Zeebe engine (localhost:26500).
3. Verify the deployment in **Camunda Operate** (http://localhost:8081).

## Phase 3: Run Workers
Open multiple terminal windows and run each worker:
- `python workers/classify_ticket_worker.py`
- `python workers/analyze_security_worker.py`
- ... (and so on)

## Phase 4: Testing
1. Use `zbctl` or Camunda Modeler to start an instance.
2. **Example Payload**:
   ```json
   {
     "ticketId": "SEC-TEST-01",
     "subject": "VPN Locked",
     "description": "My account is locked and I can't reach the VPN server.",
     "userEmail": "employee@company.com"
   }
   ```
3. Monitor progress in Operate.

## Phase 5: Monitoring & Scale
- Check `logs/` for detailed execution logs.
- Increase worker count for specific tasks if bottlenecked.
