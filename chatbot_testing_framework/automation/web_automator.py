"""
Web automation module for chatbot testing using Playwright.
"""

import asyncio
import time
from typing import List, Dict, Any, Optional, Tuple
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from loguru import logger

from ..models.test_config import WebConfig
from ..models.test_result import Message, Conversation


class WebAutomator:
    """Web automation class for chatbot testing."""
    
    def __init__(self, config: WebConfig):
        """Initialize web automator with configuration."""
        self.config = config
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
        
    async def start(self):
        """Start browser and navigate to chatbot."""
        try:
            self.playwright = await async_playwright().start()
            
            # Select browser type
            if self.config.browser_type == "firefox":
                browser_type = self.playwright.firefox
            elif self.config.browser_type == "webkit":
                browser_type = self.playwright.webkit
            else:
                browser_type = self.playwright.chromium
                
            # Launch browser
            self.browser = await browser_type.launch(
                headless=self.config.headless,
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )
            
            # Create context
            self.context = await self.browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            # Create page
            self.page = await self.context.new_page()
            
            # Navigate to chatbot URL
            await self.page.goto(self.config.url, wait_until='networkidle')
            await self.page.wait_for_load_state('domcontentloaded')
            
            logger.info(f"Successfully navigated to {self.config.url}")
            
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            raise
            
    async def close(self):
        """Close browser and cleanup."""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {e}")
            
    async def send_message(self, message: str) -> Tuple[str, float]:
        """
        Send a message to the chatbot and get response.
        
        Args:
            message: Message to send
            
        Returns:
            Tuple of (response_text, response_time)
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
            
        try:
            # Count existing bot messages before sending
            initial_bot_count = await self.page.locator(self.config.bot_message_selector).count()
            logger.debug(f"Initial bot message count: {initial_bot_count}")
            
            # Wait for input to be available and visible
            await self.page.wait_for_selector(self.config.chat_input_selector, state="visible", timeout=10000)
            
            # Clear input field and type message
            await self.page.fill(self.config.chat_input_selector, "")
            await self.page.type(self.config.chat_input_selector, message, delay=50)
            
            # Small delay to ensure text is in the field
            await asyncio.sleep(0.5)
            
            # Try to click send button, fallback to Enter key
            start_time = time.time()
            try:
                await self.page.click(self.config.send_button_selector, timeout=5000)
            except Exception as e:
                logger.warning(f"Send button not found, using Enter key: {e}")
                await self.page.press(self.config.chat_input_selector, "Enter")
            
            # Wait for response - wait for bot message count to increase
            await self._wait_for_new_response(initial_bot_count)
            
            # Get the latest bot response
            response_text = await self._get_latest_bot_response()
            response_time = time.time() - start_time
            
            logger.info(f"Sent: {message[:50]}... | Response: {response_text[:50]}... | Time: {response_time:.2f}s")
            
            return response_text, response_time
            
        except Exception as e:
            logger.error(f"Error sending message '{message}': {e}")
            raise
            
    async def _wait_for_new_response(self, initial_bot_count: int):
        """Wait for a new bot response to appear by checking message count increase."""
        try:
            max_wait = self.config.wait_timeout
            wait_interval = 0.5
            elapsed = 0
            
            while elapsed < max_wait:
                current_bot_count = await self.page.locator(self.config.bot_message_selector).count()
                
                if current_bot_count > initial_bot_count:
                    logger.debug(f"New bot message detected! Count: {initial_bot_count} -> {current_bot_count}")
                    # Wait a bit more for the message to fully render
                    await asyncio.sleep(2)
                    return
                
                await asyncio.sleep(wait_interval)
                elapsed += wait_interval
            
            raise TimeoutError(f"No new bot response after {max_wait} seconds")
            
        except Exception as e:
            logger.warning(f"Timeout waiting for response: {e}")
            raise
            
    async def _wait_for_response(self):
        """Wait for bot response to appear (legacy method)."""
        try:
            # Wait for new bot message to appear
            await self.page.wait_for_selector(
                self.config.bot_message_selector,
                timeout=self.config.wait_timeout * 1000
            )
            
            # Additional wait for message content to load
            await asyncio.sleep(1)
            
        except Exception as e:
            logger.warning(f"Timeout waiting for response: {e}")
            
    async def _get_latest_bot_response(self) -> str:
        """Get the latest bot response from the conversation."""
        try:
            # Get all bot message divs
            bot_messages = await self.page.locator(self.config.bot_message_selector).all()
            
            if not bot_messages:
                logger.warning("No bot messages found")
                return ""
                
            # Get the last (most recent) bot message
            latest_message = bot_messages[-1]
            
            # Try to get text from markdown content first (ChatGPT structure)
            markdown_selector = ".markdown p, .markdown"
            markdown_elem = latest_message.locator(markdown_selector).first
            
            try:
                response_text = await markdown_elem.inner_text(timeout=5000)
                if response_text.strip():
                    return response_text.strip()
            except:
                pass
            
            # Fallback: get all text from the message div
            response_text = await latest_message.inner_text()
            return response_text.strip()
            
        except Exception as e:
            logger.error(f"Error getting bot response: {e}")
            return ""
            
    async def get_conversation_history(self) -> List[Message]:
        """Get the entire conversation history."""
        try:
            messages = []
            
            # Get all messages (both user and bot)
            all_messages = await self.page.query_selector_all(
                f"{self.config.message_container_selector} > *"
            )
            
            for msg_element in all_messages:
                # Determine if it's a user or bot message
                is_bot = await msg_element.query_selector(self.config.bot_message_selector)
                role = "bot" if is_bot else "user"
                
                # Get message content
                content = await msg_element.inner_text()
                
                if content.strip():
                    message = Message(
                        role=role,
                        content=content.strip(),
                        timestamp=time.time()
                    )
                    messages.append(message)
                    
            return messages
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
            
    async def clear_conversation(self):
        """Clear the conversation (if supported by the chatbot)."""
        try:
            # Look for clear/reset button
            clear_selectors = [
                "[data-testid='clear-chat']",
                "[aria-label*='clear']",
                "[aria-label*='reset']",
                "button[title*='clear']",
                "button:has-text('Clear')",
                "button:has-text('Reset')"
            ]
            
            for selector in clear_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        await element.click()
                        await asyncio.sleep(1)
                        logger.info("Conversation cleared")
                        return
                except:
                    continue
                    
            logger.warning("No clear conversation button found")
            
        except Exception as e:
            logger.warning(f"Could not clear conversation: {e}")
            
    async def take_screenshot(self, filename: str = None) -> str:
        """Take a screenshot of the current page."""
        try:
            if not filename:
                timestamp = int(time.time())
                filename = f"screenshot_{timestamp}.png"
                
            await self.page.screenshot(path=filename, full_page=True)
            logger.info(f"Screenshot saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return ""
            
    async def check_page_loaded(self) -> bool:
        """Check if the chatbot page is properly loaded."""
        try:
            # Check if input field is present and enabled
            input_field = await self.page.query_selector(self.config.chat_input_selector)
            if not input_field:
                return False
                
            is_enabled = await input_field.is_enabled()
            return is_enabled
            
        except Exception as e:
            logger.error(f"Error checking page load: {e}")
            return False
            
    async def get_page_info(self) -> Dict[str, Any]:
        """Get information about the current page."""
        try:
            return {
                "url": self.page.url,
                "title": await self.page.title(),
                "viewport": await self.page.viewport_size(),
                "user_agent": await self.page.evaluate("navigator.userAgent"),
                "timestamp": time.time()
            }
        except Exception as e:
            logger.error(f"Error getting page info: {e}")
            return {}
            
    async def run_conversation(self, messages: List[str]) -> Conversation:
        """
        Run a full conversation with multiple messages.
        
        Args:
            messages: List of messages to send
            
        Returns:
            Conversation object with all messages and metadata
        """
        conversation = Conversation()
        start_time = time.time()
        
        try:
            for i, message in enumerate(messages):
                logger.info(f"Sending message {i+1}/{len(messages)}: {message[:50]}...")
                
                # Send message and get response
                response, response_time = await self.send_message(message)
                
                # Add user message
                user_msg = Message(
                    role="user",
                    content=message,
                    timestamp=time.time()
                )
                conversation.messages.append(user_msg)
                
                # Add bot response
                bot_msg = Message(
                    role="bot",
                    content=response,
                    timestamp=time.time(),
                    metadata={"response_time": response_time}
                )
                conversation.messages.append(bot_msg)
                
                # Small delay between messages
                await asyncio.sleep(0.5)
                
            conversation.duration = time.time() - start_time
            logger.info(f"Conversation completed in {conversation.duration:.2f}s")
            
        except Exception as e:
            logger.error(f"Error in conversation: {e}")
            conversation.messages.append(Message(
                role="system",
                content=f"Error: {str(e)}",
                timestamp=time.time()
            ))
            
        return conversation
