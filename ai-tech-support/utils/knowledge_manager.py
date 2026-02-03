import json
import os
from typing import List, Dict, Optional
from loguru import logger

class KnowledgeManager:
    def __init__(self, kb_directory="knowledge_base"):
        self.kb_directory = kb_directory
        self.kb_data = {
            "security": [],
            "telecom": [],
            "it": []
        }
        self.load_all()

    def load_all(self) -> None:
        """Loads all KB JSON files from the directory."""
        categories = ["security", "telecom", "it"]
        for cat in categories:
            file_path = os.path.join(self.kb_directory, f"{cat}_kb.json")
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r') as f:
                        self.kb_data[cat] = json.load(f)
                    logger.info(f"Loaded {len(self.kb_data[cat])} entries for {cat}")
                except Exception as e:
                    logger.error(f"Failed to load {file_path}: {e}")
            else:
                logger.warning(f"KB file not found: {file_path}")

    def search(self, category: str, keywords: List[str]) -> List[Dict]:
        """Simple keyword-based search (fallback if AI is not used directly here)."""
        if category not in self.kb_data:
            return []
        
        results = []
        for entry in self.kb_data[category]:
            match_count = sum(1 for kw in keywords if kw.lower() in [e_kw.lower() for e_kw in entry.get("keywords", [])])
            if match_count > 0:
                results.append(entry)
        
        return results

    def add_entry(self, category: str, entry: Dict) -> bool:
        """Adds a new entry to the specific category file."""
        if category not in self.kb_data:
            return False
        
        self.kb_data[category].append(entry)
        file_path = os.path.join(self.kb_directory, f"{category}_kb.json")
        try:
            with open(file_path, 'w') as f:
                json.dump(self.kb_data[category], f, indent=2)
            logger.success(f"Added new entry to {category}_kb.json")
            return True
        except Exception as e:
            logger.error(f"Failed to save {file_path}: {e}")
            return False

    def get_by_id(self, entry_id: str) -> Optional[Dict]:
        """Gets a KB entry by its ID."""
        for cat in self.kb_data:
            for entry in self.kb_data[cat]:
                if entry.get("id") == entry_id:
                    return entry
        return None
    
    def get_all_by_category(self, category: str) -> List[Dict]:
        """Returns all entries for a category."""
        return self.kb_data.get(category, [])
