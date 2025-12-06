"""
Main Application - CSV-based
Processes LinkedIn exported CSV data instead of scraping
"""
import asyncio
import sys
import os
from csv_reader import CSVDataReader
from csv_email_extractor import CSVEmailExtractor
from relevance_scorer import RelevanceScorer
from email_sender import EmailSender
from data_exporter import DataExporter
from linkedin_login import LinkedInLogin
import config


class LinkedInReacherCSV:
    """Main application class for CSV-based processing"""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.contacts = []
        self.relevant_contacts = []
        self.login_handler = None
        self.page = None
    
    async def run(self, extract_emails: bool = False, send_emails: bool = False, 
                 use_browser: bool = False):
        """
        Run the complete process from CSV data
        
        Args:
            extract_emails: Whether to try extracting emails for contacts without them
            send_emails: Whether to send promotional emails
            use_browser: Whether to use browser for profile visits (only for Dante Powell)
        """
        try:
            print("=" * 60)
            print("LinkedIn Contact Reacher - CSV Mode")
            print("=" * 60)
            print()
            
            # Step 1: Load CSV data
            print("STEP 1: Load Connections from CSV")
            print("-" * 60)
            reader = CSVDataReader(self.csv_path)
            self.contacts = reader.load_connections()
            print()
            
            # Step 2: Extract Emails (optional)
            if extract_emails:
                print("STEP 2: Extract Emails")
                print("-" * 60)
                
                # Setup browser if needed (only for Dante Powell profile visit)
                if use_browser:
                    print("Setting up browser for profile visits...")
                    self.login_handler = LinkedInLogin()
                    login_success = await self.login_handler.login()
                    if login_success:
                        self.page = await self.login_handler.get_page()
                    else:
                        print("Browser login failed. Continuing without browser...")
                        self.page = None
                else:
                    self.page = None
                
                email_extractor = CSVEmailExtractor(self.page)
                self.contacts = await email_extractor.extract_emails_from_contacts(self.contacts)
                print()
            else:
                print("STEP 2: Email Extraction")
                print("-" * 60)
                print("Skipped. Use --extract-emails to enable.")
                print()
            
            # Step 3: Score Relevance
            print("STEP 3: Score Relevance")
            print("-" * 60)
            scorer = RelevanceScorer()
            self.contacts = scorer.score_contacts(self.contacts)
            self.relevant_contacts = scorer.get_relevant_contacts(self.contacts)
            print(f"Found {len(self.relevant_contacts)} relevant contacts")
            print()
            
            # Step 4: Export Data
            print("STEP 4: Export Data")
            print("-" * 60)
            exporter = DataExporter()
            excel_path = exporter.export_to_excel(self.contacts)
            relevant_path = exporter.export_relevant_only(self.contacts)
            print()
            
            # Step 5: Send Emails (if requested)
            if send_emails and self.relevant_contacts:
                print("STEP 5: Send Promotional Emails")
                print("-" * 60)
                
                # Confirm before sending
                print(f"\nReady to send emails to {len(self.relevant_contacts)} relevant contacts.")
                response = input("Do you want to proceed? (yes/no): ")
                
                if response.lower() == 'yes':
                    sender = EmailSender()
                    stats = sender.send_bulk_emails(
                        self.relevant_contacts,
                        max_emails=100,  # Limit to avoid spam
                        delay_range=(3, 7)  # Conservative rate limiting
                    )
                    print(f"\nEmail sending statistics: {stats}")
                else:
                    print("Email sending cancelled.")
            else:
                print("STEP 5: Email Sending")
                print("-" * 60)
                print("Skipped. Use --send-emails flag to enable.")
            
            print()
            print("=" * 60)
            print("Process Complete!")
            print("=" * 60)
            print(f"Total contacts loaded: {len(self.contacts)}")
            print(f"Relevant contacts: {len(self.relevant_contacts)}")
            print(f"Data exported to: {excel_path}")
            
        except KeyboardInterrupt:
            print("\n\nProcess interrupted by user.")
        except Exception as e:
            print(f"\nError: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            # Cleanup
            if self.login_handler:
                await self.login_handler.close()


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='LinkedIn Contact Reacher - CSV Mode')
    parser.add_argument('--csv-path', type=str, 
                       default='1/Connections.csv',
                       help='Path to Connections.csv file')
    parser.add_argument('--extract-emails', action='store_true',
                       help='Try to extract emails for contacts without them')
    parser.add_argument('--use-browser', action='store_true',
                       help='Use browser for profile visits (only for Dante Powell)')
    parser.add_argument('--send-emails', action='store_true',
                       help='Send promotional emails to relevant contacts')
    
    args = parser.parse_args()
    
    # Check if CSV file exists
    if not os.path.exists(args.csv_path):
        print(f"Error: CSV file not found: {args.csv_path}")
        print(f"Please provide the path to your LinkedIn Connections.csv export")
        sys.exit(1)
    
    app = LinkedInReacherCSV(args.csv_path)
    await app.run(
        extract_emails=args.extract_emails,
        send_emails=args.send_emails,
        use_browser=args.use_browser
    )


if __name__ == "__main__":
    asyncio.run(main())

