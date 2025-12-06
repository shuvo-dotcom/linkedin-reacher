#!/usr/bin/env python3
"""
Simple runner script for LinkedIn Contact Reacher - CSV Mode
"""
import asyncio
import os
import sys
from main import LinkedInReacherCSV

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║    LinkedIn Contact Reacher - CSV Mode - Quick Start     ║
    ╚══════════════════════════════════════════════════════════╝
    
    This tool will:
    1. Load contacts from your LinkedIn Connections.csv export
    2. Extract emails for contacts without them (optional)
    3. Score contacts for relevance
    4. Export data to Excel
    5. Optionally send promotional emails
    
    ⚠️  WARNING: Use responsibly. Ensure compliance with email regulations.
    """)
    
    # Default CSV path
    default_csv = "1/Connections.csv"
    
    # Get CSV path
    csv_path = input(f"Path to Connections.csv (default: {default_csv}): ").strip()
    if not csv_path:
        csv_path = default_csv
    
    if not os.path.exists(csv_path):
        print(f"\nError: CSV file not found: {csv_path}")
        print("Please export your LinkedIn connections and provide the correct path.")
        sys.exit(1)
    
    # Get user preferences
    print("\nConfiguration:")
    extract_emails = input("Extract emails for contacts without them? (yes/no, default: no): ").strip().lower()
    extract_emails = extract_emails == 'yes'
    
    use_browser = False
    if extract_emails:
        use_browser = input("Use browser for profile visits? (only for Dante Powell) (yes/no, default: no): ").strip().lower()
        use_browser = use_browser == 'yes'
    
    send_emails = input("Send promotional emails? (yes/no, default: no): ").strip().lower()
    send_emails = send_emails == 'yes'
    
    print("\nStarting process...\n")
    
    app = LinkedInReacherCSV(csv_path)
    asyncio.run(app.run(
        extract_emails=extract_emails,
        send_emails=send_emails,
        use_browser=use_browser
    ))

