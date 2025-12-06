"""
Relevance Scorer
Determines which contacts are relevant for promotional emails
Includes industry/keyword matching for Joule energy system webinar
"""
from typing import List, Dict
import re
import config


class RelevanceScorer:
    """Scores contacts for relevance"""
    
    def __init__(self, weights: Dict = None):
        self.weights = weights or config.RELEVANCE_WEIGHTS
        # Keywords related to Joule energy system webinar
        self.energy_keywords = {
            'renewable': ['renewable', 'renewables', 'wind', 'solar', 'offshore', 'clean energy'],
            'nuclear': ['nuclear', 'smr', 'smrs', 'reactor', 'atomic'],
            'hydrogen': ['hydrogen', 'h2', 'electrolyser', 'electrolyzer', 'fuel cell'],
            'energy_storage': ['storage', 'battery', 'grid', 'energy storage', 'battery storage'],
            'sustainability': ['sustainability', 'sustainable', 'climate', 'carbon', 'emissions', 'net zero', 'neutrality'],
            'energy_systems': ['energy', 'power', 'electricity', 'utility', 'utilities', 'energy system'],
            'ev': ['electric vehicle', 'ev', 'electric car', 'vehicle-to-grid', 'v2g'],
            'policy': ['policy', 'regulation', 'eu', 'european', 'energy policy']
        }
        
        # Energy-related company keywords
        self.energy_company_keywords = [
            'energy', 'power', 'electric', 'utility', 'renewable', 'solar', 'wind', 
            'nuclear', 'hydrogen', 'sustainability', 'climate', 'green', 'clean',
            'grid', 'storage', 'battery', 'ev', 'electric vehicle', 'energy system'
        ]
    
    def score_contacts(self, contacts: List[Dict]) -> List[Dict]:
        """
        Score all contacts for relevance
        Returns contacts with relevance_score added
        """
        print(f"Scoring {len(contacts)} contacts for relevance...")
        
        scored_contacts = []
        
        for contact in contacts:
            score = self._calculate_relevance_score(contact)
            contact['relevance_score'] = score
            contact['is_relevant'] = score >= 50  # Threshold for relevance
            scored_contacts.append(contact)
        
        # Sort by relevance score
        scored_contacts.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        relevant_count = sum(1 for c in scored_contacts if c.get('is_relevant'))
        print(f"Found {relevant_count} relevant contacts out of {len(scored_contacts)}")
        
        return scored_contacts
    
    def _calculate_relevance_score(self, contact: Dict) -> float:
        """Calculate relevance score for a single contact"""
        score = 0.0
        
        # Has email (critical for sending emails)
        if contact.get('email') and contact.get('email_validated'):
            score += self.weights['has_email']
        
        # Has company information
        if contact.get('company'):
            score += self.weights['has_company']
        
        # Has position/title
        if contact.get('title'):
            score += self.weights['has_position']
        
        # Recent activity (if we had this data)
        # For now, we'll use connection recency as proxy
        if contact.get('connection_date'):
            score += self.weights['recent_activity']
        
        # Mutual connections (indicates stronger relationship)
        mutual = contact.get('mutual_connections', 0)
        if mutual > 0:
            if mutual >= 10:
                score += self.weights['mutual_connections']
            elif mutual >= 5:
                score += self.weights['mutual_connections'] * 0.7
            else:
                score += self.weights['mutual_connections'] * 0.4
        
        # Industry match (would need to define target industries)
        # For now, we'll give points if industry is specified
        if contact.get('industry'):
            score += self.weights['industry_match']
        
        # ENERGY/SUSTAINABILITY MATCHING (for Joule webinar)
        energy_match_score = self._calculate_energy_relevance(contact)
        score += energy_match_score
        
        # Additional scoring factors
        # Complete profile (has multiple fields filled)
        filled_fields = sum([
            1 if contact.get('name') else 0,
            1 if contact.get('title') else 0,
            1 if contact.get('company') else 0,
            1 if contact.get('location') else 0,
        ])
        if filled_fields >= 3:
            score += 5
        
        return min(score, 100)  # Cap at 100
    
    def _calculate_energy_relevance(self, contact: Dict) -> float:
        """Calculate relevance score based on energy/sustainability keywords"""
        energy_score = 0.0
        text_to_search = ""
        
        # Combine all text fields for keyword search
        title = contact.get('title', '').lower()
        company = contact.get('company', '').lower()
        name = contact.get('name', '').lower()
        
        text_to_search = f"{title} {company} {name}"
        
        # Check for energy-related keywords in title (most important)
        title_matches = 0
        for category, keywords in self.energy_keywords.items():
            for keyword in keywords:
                if keyword.lower() in title:
                    title_matches += 1
                    energy_score += 5  # Strong match in title
                    break
        
        # Check for energy-related keywords in company name
        company_matches = 0
        for keyword in self.energy_company_keywords:
            if keyword.lower() in company:
                company_matches += 1
                energy_score += 8  # Very strong match - energy company
                break
        
        # Check for multiple keyword categories (shows broader interest)
        categories_found = 0
        for category, keywords in self.energy_keywords.items():
            for keyword in keywords:
                if keyword.lower() in text_to_search:
                    categories_found += 1
                    break
        
        # Bonus for multiple energy-related interests
        if categories_found >= 3:
            energy_score += 10
        elif categories_found >= 2:
            energy_score += 5
        
        # Strong matches get additional boost
        if title_matches >= 2 or company_matches >= 1:
            energy_score += 5
        
        return min(energy_score, 30)  # Cap energy relevance at 30 points
    
    def get_relevant_contacts(self, contacts: List[Dict], min_score: int = 50) -> List[Dict]:
        """Get contacts that meet relevance threshold"""
        return [
            contact for contact in contacts
            if contact.get('relevance_score', 0) >= min_score
            and contact.get('email')
            and contact.get('email_validated')
        ]
    
    def get_top_contacts(self, contacts: List[Dict], top_n: int = 100) -> List[Dict]:
        """Get top N most relevant contacts"""
        sorted_contacts = sorted(
            contacts,
            key=lambda x: x.get('relevance_score', 0),
            reverse=True
        )
        return sorted_contacts[:top_n]

