"""
LLM-based Contact Matcher
Uses DeepSeek LLM to intelligently match contacts to webinar topics
"""
import os
from typing import List, Dict, Optional
from openai import OpenAI
import json


class LLMContactMatcher:
    """Uses LLM to match contacts to webinar/company context"""
    
    def __init__(self, api_key: str = None, model: str = "deepseek-chat", provider: str = "deepseek"):
        """
        Initialize LLM matcher
        
        Args:
            api_key: DeepSeek API key
            model: Model name (default: deepseek-chat)
            provider: API provider (deepseek or groq)
        """
        self.provider = provider.lower()
        
        if self.provider == "deepseek":
            self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
            if not self.api_key:
                raise ValueError("DEEPSEEK_API_KEY not found. Please set it in .env or pass as parameter")
            # DeepSeek uses OpenAI-compatible API
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.deepseek.com"
            )
            self.model = model or "deepseek-chat"
        elif self.provider == "groq":
            from groq import Groq
            self.api_key = api_key or os.getenv('GROQ_API_KEY')
            if not self.api_key:
                raise ValueError("GROQ_API_KEY not found. Please set it in .env or pass as parameter")
            self.client = Groq(api_key=self.api_key)
            self.model = model or "llama-3.1-70b-versatile"
        else:
            raise ValueError(f"Unsupported provider: {provider}. Use 'deepseek' or 'groq'")
        
        self.webinar_context = None
    
    def load_webinar_context(self, context_file: str = "company.txt"):
        """Load the webinar/company context from file"""
        try:
            with open(context_file, 'r', encoding='utf-8') as f:
                self.webinar_context = f.read().strip()
            return self.webinar_context
        except Exception as e:
            print(f"Error loading context file: {str(e)}")
            return None
    
    def set_webinar_context(self, context: str):
        """Set webinar context directly"""
        self.webinar_context = context
    
    def analyze_contact(self, contact: Dict) -> Dict:
        """
        Analyze a single contact to determine interest in webinar
        Returns: {
            'interest_score': 0-100,
            'reasoning': 'explanation',
            'match_factors': ['factor1', 'factor2']
        }
        """
        if not self.webinar_context:
            raise ValueError("Webinar context not set. Call load_webinar_context() first")
        
        # Build contact summary
        name = contact.get('name', 'Unknown')
        title = contact.get('title', '')
        company = contact.get('company', '')
        location = contact.get('location', '')
        
        contact_summary = f"""
Name: {name}
Title/Position: {title}
Company: {company}
Location: {location}
"""
        
        prompt = f"""You are analyzing LinkedIn contacts to determine their potential interest in an upcoming webinar about energy system modeling.

WEBINAR CONTEXT:
{self.webinar_context}

CONTACT INFORMATION:
{contact_summary}

STRICT MATCHING CRITERIA - Only score highly (70+) if the contact is DIRECTLY involved in:
1. Energy sector (energy companies, utilities, power generation, energy consulting)
2. Energy modeling (energy system modeling, energy forecasting, energy analytics)
3. Energy planning (energy policy, energy strategy, energy planning)
4. Energy research (energy research, energy analysis, energy studies)
5. Energy engineering (energy systems engineering, power systems, grid systems)
6. Energy economics (energy economics, energy markets, energy trading)
7. Climate/energy policy (energy policy, climate policy related to energy)
8. Renewable energy systems (renewable energy planning, renewable energy modeling)
9. Energy storage systems (battery systems, grid storage, energy storage)
10. Hydrogen/clean energy (hydrogen systems, clean energy modeling)

DO NOT score highly for:
- General sustainability roles (unless specifically energy-focused)
- General climate roles (unless energy modeling/planning)
- Software developers (unless working on energy systems)
- General business roles (unless in energy companies with energy focus)
- Marketing/sales (unless specifically for energy products/services)

Analyze this contact and determine:
1. How likely they are to be interested (0-100 score)
   - 70-100: Direct match (energy sector + modeling/planning/engineering)
   - 50-69: Partial match (energy sector but not modeling, OR modeling but not energy)
   - 0-49: Weak or no match
2. Why they would be interested (brief reasoning)
3. Key factors that indicate interest (list 2-3 specific factors)

Be STRICT - only high scores for clear energy sector + modeling/planning/engineering alignment.

Respond in JSON format:
{{
    "interest_score": <number 0-100>,
    "reasoning": "<brief explanation>",
    "match_factors": ["factor1", "factor2", "factor3"]
}}
"""
        
        try:
            # DeepSeek and Groq both support OpenAI-compatible API
            if self.provider == "deepseek":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an expert at analyzing professional profiles and matching them to relevant events and content. Always respond in valid JSON format."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
            else:  # groq
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are an expert at analyzing professional profiles and matching them to relevant events and content. Always respond in valid JSON format."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            print(f"Error analyzing contact {name}: {str(e)}")
            return {
                'interest_score': 0,
                'reasoning': f'Error: {str(e)}',
                'match_factors': []
            }
    
    def analyze_contacts_batch(self, contacts: List[Dict], batch_size: int = 10) -> List[Dict]:
        """
        Analyze multiple contacts in batches
        Adds 'llm_interest_score', 'llm_reasoning', 'llm_match_factors' to each contact
        """
        print(f"Analyzing {len(contacts)} contacts with LLM...")
        
        analyzed_contacts = []
        
        for i, contact in enumerate(contacts):
            if (i + 1) % 10 == 0:
                print(f"  Processed {i + 1}/{len(contacts)} contacts...")
            
            analysis = self.analyze_contact(contact)
            
            # Add LLM analysis to contact
            contact['llm_interest_score'] = analysis.get('interest_score', 0)
            contact['llm_reasoning'] = analysis.get('reasoning', '')
            contact['llm_match_factors'] = analysis.get('match_factors', [])
            
            analyzed_contacts.append(contact)
        
        print(f"Completed LLM analysis for {len(analyzed_contacts)} contacts")
        return analyzed_contacts
    
    def get_interested_contacts(self, contacts: List[Dict], min_score: int = 70) -> List[Dict]:
        """
        Get contacts with LLM interest score above threshold
        Default is 70 for strict matching (energy sector + modeling/planning)
        """
        return [
            c for c in contacts
            if c.get('llm_interest_score', 0) >= min_score
        ]

