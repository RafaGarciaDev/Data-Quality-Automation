"""
Bank Statement Download Bot

This RPA bot automates the process of downloading bank statements
from various banking websites.
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from datetime import datetime
import logging
import time
import os
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class BankStatementBot:
    """
    RPA Bot for downloading bank statements
    
    Supports multiple banks with configurable selectors
    """
    
    # Bank configurations
    BANK_CONFIGS = {
        "Bank of America": {
            "url": "https://www.bankofamerica.com",
            "login_url": "https://secure.bankofamerica.com/login/sign-in/signOnV2Screen.go",
            "selectors": {
                "username": "#onlineId1",
                "password": "#passcode1",
                "login_button": "#signIn",
                "statements_menu": "#statements",
                "download_button": ".download-pdf"
            }
        },
        "Chase": {
            "url": "https://www.chase.com",
            "login_url": "https://secure.chase.com/web/auth/dashboard",
            "selectors": {
                "username": "#userId-text-input-field",
                "password": "#password-text-input-field",
                "login_button": "#signin-button",
                "statements_menu": "#statements-nav",
                "download_button": ".download-statement"
            }
        },
        # Add more banks as needed
    }
    
    def __init__(self, bank_name: str, headless: bool = True, download_dir: str = "/tmp/statements"):
        """
        Initialize the bot
        
        Args:
            bank_name: Name of the bank
            headless: Run browser in headless mode
            download_dir: Directory to save downloaded statements
        """
        self.bank_name = bank_name
        self.config = self.BANK_CONFIGS.get(bank_name)
        
        if not self.config:
            raise ValueError(f"Bank {bank_name} not supported. Available: {list(self.BANK_CONFIGS.keys())}")
        
        self.headless = headless
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None
        
        logger.info(f"Initialized bot for {bank_name}")
    
    def _setup_driver(self):
        """Configure and initialize Chrome WebDriver"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless")
        
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Set download directory
        prefs = {
            "download.default_directory": str(self.download_dir),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 30)
        
        logger.info("WebDriver initialized")
    
    def _take_screenshot(self, name: str):
        """Take a screenshot for debugging"""
        if self.driver:
            screenshot_path = self.download_dir / f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self.driver.save_screenshot(str(screenshot_path))
            logger.info(f"Screenshot saved: {screenshot_path}")
    
    def login(self, username: str, password: str):
        """
        Login to the bank website
        
        Args:
            username: Bank username
            password: Bank password
        """
        logger.info(f"Logging in to {self.bank_name}")
        
        try:
            # Navigate to login page
            self.driver.get(self.config["login_url"])
            self._take_screenshot("login_page")
            
            # Wait for login form
            username_field = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.config["selectors"]["username"]))
            )
            
            # Enter credentials
            username_field.clear()
            username_field.send_keys(username)
            
            password_field = self.driver.find_element(By.CSS_SELECTOR, self.config["selectors"]["password"])
            password_field.clear()
            password_field.send_keys(password)
            
            self._take_screenshot("credentials_entered")
            
            # Click login button
            login_button = self.driver.find_element(By.CSS_SELECTOR, self.config["selectors"]["login_button"])
            login_button.click()
            
            # Wait for dashboard to load
            time.sleep(5)
            self._take_screenshot("logged_in")
            
            logger.info("Login successful")
            
        except Exception as e:
            logger.error(f"Login failed: {e}")
            self._take_screenshot("login_error")
            raise
    
    def navigate_to_statements(self):
        """Navigate to statements section"""
        logger.info("Navigating to statements")
        
        try:
            statements_menu = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, self.config["selectors"]["statements_menu"]))
            )
            statements_menu.click()
            
            time.sleep(3)
            self._take_screenshot("statements_page")
            
            logger.info("Navigated to statements")
            
        except Exception as e:
            logger.error(f"Failed to navigate to statements: {e}")
            self._take_screenshot("navigation_error")
            raise
    
    def download_statement(self, start_date: datetime, end_date: datetime) -> str:
        """
        Download bank statement for date range
        
        Args:
            start_date: Statement start date
            end_date: Statement end date
        
        Returns:
            Path to downloaded statement
        """
        logger.info(f"Downloading statement from {start_date} to {end_date}")
        
        try:
            # Setup driver if not already done
            if not self.driver:
                self._setup_driver()
            
            # Login (credentials should come from secure vault)
            # For demo purposes, using environment variables
            username = os.getenv(f"{self.bank_name.upper().replace(' ', '_')}_USERNAME")
            password = os.getenv(f"{self.bank_name.upper().replace(' ', '_')}_PASSWORD")
            
            if not username or not password:
                raise ValueError(f"Credentials not found for {self.bank_name}")
            
            self.login(username, password)
            
            # Navigate to statements
            self.navigate_to_statements()
            
            # Select date range (implementation varies by bank)
            # This is a simplified version
            self._select_date_range(start_date, end_date)
            
            # Click download button
            download_button = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, self.config["selectors"]["download_button"]))
            )
            download_button.click()
            
            # Wait for download to complete
            statement_path = self._wait_for_download()
            
            logger.info(f"Statement downloaded: {statement_path}")
            return statement_path
            
        except Exception as e:
            logger.error(f"Failed to download statement: {e}")
            self._take_screenshot("download_error")
            raise
        
        finally:
            self.cleanup()
    
    def _select_date_range(self, start_date: datetime, end_date: datetime):
        """Select date range for statement (bank-specific implementation)"""
        # This would be implemented based on specific bank's UI
        # For now, just logging
        logger.info(f"Selecting date range: {start_date} to {end_date}")
        time.sleep(2)
    
    def _wait_for_download(self, timeout: int = 60) -> str:
        """
        Wait for file download to complete
        
        Args:
            timeout: Maximum wait time in seconds
        
        Returns:
            Path to downloaded file
        """
        logger.info("Waiting for download to complete")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            # Check for new files in download directory
            files = list(self.download_dir.glob("*.pdf"))
            
            # Filter out partial downloads
            complete_files = [f for f in files if not f.name.endswith('.crdownload')]
            
            if complete_files:
                # Return most recent file
                latest_file = max(complete_files, key=lambda x: x.stat().st_mtime)
                logger.info(f"Download complete: {latest_file}")
                return str(latest_file)
            
            time.sleep(1)
        
        raise TimeoutError("Download did not complete within timeout period")
    
    def cleanup(self):
        """Cleanup browser resources"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")


# Example usage
if __name__ == "__main__":
    from datetime import timedelta
    
    logging.basicConfig(level=logging.INFO)
    
    bot = BankStatementBot("Bank of America", headless=False)
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    try:
        statement_path = bot.download_statement(start_date, end_date)
        print(f"Statement downloaded to: {statement_path}")
    except Exception as e:
        print(f"Error: {e}")
