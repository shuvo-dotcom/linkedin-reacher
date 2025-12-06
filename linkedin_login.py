"""
LinkedIn Login Handler with Stealth Browser Automation
Uses Playwright with stealth techniques to avoid bot detection
"""
import asyncio
import random
import time
from playwright.async_api import async_playwright, Browser, Page
from typing import Optional
import config


class LinkedInLogin:
    """Handles LinkedIn login with anti-bot measures"""
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
        
    async def _random_delay(self, min_delay: float = None, max_delay: float = None):
        """Add random delay to simulate human behavior"""
        min_delay = min_delay or config.MIN_DELAY
        max_delay = max_delay or config.MAX_DELAY
        delay = random.uniform(min_delay, max_delay)
        await asyncio.sleep(delay)
        
    async def _human_like_scroll(self, page: Page):
        """Scroll page in a human-like manner"""
        viewport_height = page.viewport_size['height']
        scroll_amount = random.randint(300, 600)
        
        for _ in range(random.randint(2, 4)):
            await page.evaluate(f"window.scrollBy(0, {scroll_amount})")
            await self._random_delay(0.5, 1.5)
            
    async def _setup_stealth_browser(self):
        """Setup browser with stealth configurations"""
        self.playwright = await async_playwright().start()
        
        # Launch browser with stealth settings
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Keep visible to avoid detection
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
            ]
        )
        
        # Create context with realistic settings
        context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['geolocation'],
            geolocation={'latitude': 40.7128, 'longitude': -74.0060},
            color_scheme='light',
        )
        
        # Add stealth scripts
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
            
            window.chrome = {
                runtime: {}
            };
            
            Object.defineProperty(navigator, 'permissions', {
                get: () => ({
                    query: async () => ({ state: 'granted' })
                })
            });
        """)
        
        self.page = await context.new_page()
        
    async def login(self, email: str = None, password: str = None) -> bool:
        """
        Login to LinkedIn
        If credentials provided, auto-login. Otherwise, manual login.
        """
        try:
            await self._setup_stealth_browser()
            
            # Navigate to LinkedIn
            print("Navigating to LinkedIn...")
            await self.page.goto(config.LINKEDIN_BASE_URL, wait_until='networkidle')
            await self._random_delay(2, 4)
            
            # Check if already logged in
            if await self._is_logged_in():
                print("Already logged in to LinkedIn!")
                return True
            
            if email and password:
                # Auto-login
                print("Attempting auto-login...")
                await self._auto_login(email, password)
            else:
                # Manual login
                print("Please login manually in the browser window...")
                print("Waiting for manual login...")
                
                # Wait for login to complete
                max_wait = 300  # 5 minutes
                start_time = time.time()
                
                while not await self._is_logged_in():
                    if time.time() - start_time > max_wait:
                        print("Login timeout. Please try again.")
                        return False
                    await asyncio.sleep(2)
                
                print("Login successful!")
            
            # Verify login
            if await self._is_logged_in():
                await self._random_delay(2, 3)
                return True
            else:
                print("Login verification failed.")
                return False
                
        except Exception as e:
            print(f"Login error: {str(e)}")
            return False
    
    async def _auto_login(self, email: str, password: str):
        """Attempt automatic login"""
        try:
            # Wait for login form
            await self.page.wait_for_selector('input[name="session_key"]', timeout=10000)
            await self._random_delay(1, 2)
            
            # Fill email
            await self.page.fill('input[name="session_key"]', email)
            await self._random_delay(0.5, 1)
            
            # Fill password
            await self.page.fill('input[name="session_password"]', password)
            await self._random_delay(1, 2)
            
            # Click login button
            await self.page.click('button[type="submit"]')
            await self._random_delay(3, 5)
            
            # Handle potential security check
            if "challenge" in self.page.url or "checkpoint" in self.page.url:
                print("Security check detected. Please complete manually.")
                while "challenge" in self.page.url or "checkpoint" in self.page.url:
                    await asyncio.sleep(2)
                    
        except Exception as e:
            print(f"Auto-login error: {str(e)}")
            raise
    
    async def _is_logged_in(self) -> bool:
        """Check if user is logged in"""
        try:
            # Check for common logged-in indicators
            current_url = self.page.url
            
            # Check URL patterns
            if "login" in current_url.lower() and "feed" not in current_url.lower():
                return False
            
            # Check for profile/feed elements
            try:
                await self.page.wait_for_selector('nav[aria-label="Main navigation"]', timeout=3000)
                return True
            except:
                # Check for feed
                try:
                    await self.page.wait_for_selector('div[data-test-id="feed-container"]', timeout=3000)
                    return True
                except:
                    return False
        except:
            return False
    
    async def get_page(self) -> Optional[Page]:
        """Get the current page instance"""
        return self.page
    
    async def close(self):
        """Close browser and cleanup"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

