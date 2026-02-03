import os
import json
import re
from typing import List, Dict, Any, Optional
from groq import Groq
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

class GroqClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            logger.error("GROQ_API_KEY not found in environment")
            # In a real app we might raise an error, for now we will log it.
        
        self.client = Groq(api_key=self.api_key)
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
        logger.info(f"GroqClient initialized with model: {self.model}")

    def _clean_json_response(self, text: str) -> str:
        """Strips markdown code blocks and returns clean JSON string."""
        pattern = r"```json\s*(.*?)\s*```"
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return text.strip()

    def _call_groq(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> Dict[str, Any]:
        """Generic method to call Groq API and parse JSON response."""
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model=self.model,
                temperature=temperature,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            return json.loads(self._clean_json_response(content))
        except Exception as e:
            logger.error(f"Error calling Groq API: {e}")
            return {}

    def classify_ticket(self, ticket_description: str, ticket_subject: str = "") -> Dict[str, Any]:
        """Classifies ticket into category, priority, urgency."""
        system_prompt = """
        You are an expert IT triage specialist. Classify the following support ticket.
        You MUST respond in valid JSON format only.
        Categories: security, telecom, it.
        Priorities: critical, high, medium, low.
        Urgency: 1 (lowest) to 5 (highest).
        
        Example Output:
        {
            "category": "security",
            "priority": "high",
            "urgency": 4,
            "subcategory": "Account Lockout",
            "confidence": 0.95,
            "reasoning": "User specifically mentioned being locked out of their domain account."
        }
        """
        user_prompt = f"Subject: {ticket_subject}\nDescription: {ticket_description}"
        return self._call_groq(system_prompt, user_prompt, temperature=0.3)

    def analyze_issue(self, category: str, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
        """Performs deep analysis based on category."""
        system_prompt = f"""
        You are a senior {category} specialist. Perform a deep analysis of this ticket.
        You MUST respond in valid JSON format only.
        
        Example Output:
        {{
            "root_cause": "brief explanation",
            "affected_components": ["component1", "component2"],
            "impact_assessment": "description of impact",
            "recommended_actions": ["action1", "action2"],
            "keywords": ["keyword1", "keyword2"],
            "complexity": "simple|moderate|complex"
        }}
        """
        user_prompt = f"Ticket Data: {json.dumps(dict(ticket_data))}"
        return self._call_groq(system_prompt, user_prompt, temperature=0.4)

    def search_knowledge_base(self, query: str, category: str, kb_entries: List[Dict]) -> List[Dict]:
        """AI-powered semantic search of KB entries."""
        system_prompt = """
        You are an AI search assistant. Evaluate the relevance of the following knowledge base entries to the user's query.
        You MUST respond in valid JSON format only as an array of objects.
        Format: {"results": [{"kb_id": "id", "relevance": 0.0-1.0, "reason": "why relevant"}]}
        """
        user_prompt = f"Query: {query}\nCategory: {category}\nKB Entries: {json.dumps(kb_entries)}"
        response = self._call_groq(system_prompt, user_prompt, temperature=0.2)
        return response.get("results", [])

    def generate_solution(self, ticket_data: Dict, analysis: Dict, kb_results: List[Dict]) -> Dict[str, Any]:
        """Generates comprehensive solution."""
        system_prompt = """
        You are an expert tech support engineer. Generate a comprehensive solution for the ticket based on the analysis and knowledge base results.
        You MUST respond in valid JSON format only.
        
        Example Output:
        {
            "solution_summary": "summary",
            "detailed_steps": ["step 1", "step 2"],
            "estimated_time": "30 minutes",
            "confidence": 0.9,
            "requires_human": false,
            "additional_resources": ["link1"],
            "preventive_measures": ["measure1"]
        }
        """
        context = {
            "ticket": dict(ticket_data),
            "analysis": analysis,
            "kb_results": kb_results
        }
        user_prompt = f"Context: {json.dumps(context)}"
        return self._call_groq(system_prompt, user_prompt, temperature=0.5)
