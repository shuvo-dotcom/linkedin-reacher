#!/usr/bin/env python3
"""
LLM-based Contact Analysis for Joule Energy System Webinar
Uses Groq LLM to intelligently match contacts
"""
import asyncio
import os
from csv_reader import CSVDataReader
from llm_matcher import LLMContactMatcher
from relevance_scorer import RelevanceScorer


async def main():
    print("=" * 70)
    print("LinkedIn Contacts - LLM-based Analysis")
    print("Joule Energy System Webinar - Intelligent Matching")
    print("=" * 70)
    print()
    
    # Check for API key (DeepSeek by default, can use Groq)
    provider = os.getenv('LLM_PROVIDER', 'deepseek').lower()
    
    if provider == 'deepseek':
        api_key = os.getenv('DEEPSEEK_API_KEY')
        if not api_key:
            print("ERROR: DEEPSEEK_API_KEY not found!")
            print("Please set it in your .env file or export it:")
            print("  export DEEPSEEK_API_KEY='your-key-here'")
            print()
            api_key = input("Enter your DeepSeek API key (or press Enter to exit): ").strip()
            if not api_key:
                return
            os.environ['DEEPSEEK_API_KEY'] = api_key
    else:  # groq
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key:
            print("ERROR: GROQ_API_KEY not found!")
            print("Please set it in your .env file or export it:")
            print("  export GROQ_API_KEY='your-key-here'")
            print()
            api_key = input("Enter your Groq API key (or press Enter to exit): ").strip()
            if not api_key:
                return
            os.environ['GROQ_API_KEY'] = api_key
    
    # Load contacts
    print("Loading contacts from CSV...")
    reader = CSVDataReader('1/Connections.csv')
    contacts = reader.load_connections()
    print(f"Loaded {len(contacts)} contacts\n")
    
    # Initialize LLM matcher
    print(f"Initializing LLM matcher ({provider.upper()})...")
    matcher = LLMContactMatcher(api_key=api_key, provider=provider)
    matcher.load_webinar_context('company.txt')
    print("Webinar context loaded\n")
    
    # Filter to contacts with emails first (to save API calls)
    contacts_with_emails = [c for c in contacts if c.get('email')]
    print(f"Analyzing {len(contacts_with_emails)} contacts with emails using LLM...")
    print("(This may take a few minutes)\n")
    
    # Analyze contacts with LLM
    analyzed_contacts = matcher.analyze_contacts_batch(contacts_with_emails)
    
    # Sort by LLM interest score
    analyzed_contacts.sort(key=lambda x: x.get('llm_interest_score', 0), reverse=True)
    
    # Get highly interested contacts (stricter threshold for energy sector)
    interested = matcher.get_interested_contacts(analyzed_contacts, min_score=70)
    
    print()
    print("=" * 70)
    print(f"HIGHLY INTERESTED CONTACTS (LLM Score ≥ 70)")
    print("=" * 70)
    print("STRICT MATCHING: Only energy sector + modeling/planning/engineering roles")
    print(f"Total: {len(interested)} contacts\n")
    
    # Show top contacts
    print("Top Contacts for Webinar Invitation:")
    print("-" * 70)
    
    for i, contact in enumerate(interested[:30], 1):
        name = contact.get('name', 'Unknown')
        email = contact.get('email', '')
        company = contact.get('company', '')
        title = contact.get('title', '')
        llm_score = contact.get('llm_interest_score', 0)
        reasoning = contact.get('llm_reasoning', '')
        factors = contact.get('llm_match_factors', [])
        
        print(f"\n{i}. {name} (Interest Score: {llm_score:.1f}/100)")
        print(f"   Email: {email}")
        print(f"   Title: {title}")
        print(f"   Company: {company}")
        print(f"   Why interested: {reasoning}")
        if factors:
            print(f"   Key factors: {', '.join(factors)}")
    
    print()
    print("=" * 70)
    print("SCORE DISTRIBUTION")
    print("=" * 70)
    
    score_ranges = {
        '90-100 (Excellent Match)': [c for c in analyzed_contacts if 90 <= c.get('llm_interest_score', 0) <= 100],
        '80-89 (Strong Match)': [c for c in analyzed_contacts if 80 <= c.get('llm_interest_score', 0) < 90],
        '70-79 (Good Match)': [c for c in analyzed_contacts if 70 <= c.get('llm_interest_score', 0) < 80],
        '60-69 (Partial Match)': [c for c in analyzed_contacts if 60 <= c.get('llm_interest_score', 0) < 70],
        '50-59 (Weak Match)': [c for c in analyzed_contacts if 50 <= c.get('llm_interest_score', 0) < 60],
        'Below 50 (No Match)': [c for c in analyzed_contacts if c.get('llm_interest_score', 0) < 50],
    }
    
    for range_name, contacts_in_range in score_ranges.items():
        print(f"{range_name}: {len(contacts_in_range)} contacts")
    
    # Export results
    print()
    print("=" * 70)
    print("Exporting results...")
    from data_exporter import DataExporter
    exporter = DataExporter()
    
    # Add LLM scores to all contacts (set 0 for those without emails/analysis)
    for contact in contacts:
        if 'llm_interest_score' not in contact:
            contact['llm_interest_score'] = 0
            contact['llm_reasoning'] = 'Not analyzed (no email)'
            contact['llm_match_factors'] = []
    
    excel_path = exporter.export_to_excel(contacts, 'linkedin_contacts_llm_analysis.xlsx')
    interested_path = exporter.export_to_excel(interested, 'webinar_interested_contacts_strict.xlsx')
    
    print(f"✓ All contacts exported to: {excel_path}")
    print(f"✓ Strict matches (score ≥70) exported to: {interested_path}")
    print()
    print("Note: Only contacts with score ≥70 are considered good matches.")
    print("These are contacts from energy sector with modeling/planning/engineering focus.")


if __name__ == "__main__":
    asyncio.run(main())

