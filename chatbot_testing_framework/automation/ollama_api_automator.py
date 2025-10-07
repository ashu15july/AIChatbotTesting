import time
import json
from typing import List, Dict, Any, Optional, Tuple
import aiohttp
from loguru import logger

from ..models.test_result import Message, Conversation


class OllamaApiAutomator:
    """Ollama API automation class for chatbot testing via HTTP."""
    
    def __init__(self, api_url: str, model: str = "llama3", stream: bool = False):
        """
        Initialize Ollama API automator.
        
        Args:
            api_url: Ollama API endpoint (e.g., http://localhost:11434/api/chat)
            model: Model name to use (e.g., llama3)
            stream: Whether to use streaming responses
        """
        self.api_url = api_url
        self.model = model
        self.stream = stream
        self.session: Optional[aiohttp.ClientSession] = None
        self.conversation_history: List[Dict[str, str]] = []
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
        
    async def start(self):
        """Start HTTP session."""
        try:
            self.session = aiohttp.ClientSession()
            logger.info(f"Ollama API session started: {self.api_url}")
            
            # Test connection
            await self._test_connection()
            
        except Exception as e:
            logger.error(f"Failed to start Ollama API session: {e}")
            raise
            
    async def close(self):
        """Close HTTP session."""
        try:
            if self.session:
                await self.session.close()
            logger.info("Ollama API session closed")
        except Exception as e:
            logger.error(f"Error closing session: {e}")
            
    async def _test_connection(self):
        """Test if Ollama API is accessible."""
        try:
            # Try to get model list or send a minimal request
            test_url = self.api_url.replace("/api/chat", "/api/tags")
            async with self.session.get(test_url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                if response.status == 200:
                    logger.info("✅ Ollama API connection successful")
                else:
                    logger.warning(f"Ollama API returned status {response.status}")
        except Exception as e:
            logger.warning(f"Could not verify Ollama connection: {e}")
            
    async def send_message(self, message: str, context: Optional[List[Dict]] = None) -> Tuple[str, float]:
        """
        Send a message to Ollama and get response.
        
        Args:
            message: Message to send
            context: Optional conversation context (list of previous messages)
            
        Returns:
            Tuple of (response_text, response_time)
        """
        if not self.session:
            raise RuntimeError("Session not started. Call start() first.")
            
        try:
            # Prepare messages
            messages = context if context else []
            messages.append({"role": "user", "content": message})
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "stream": self.stream,
                "messages": messages
            }
            
            logger.debug(f"Sending request to Ollama: {message[:50]}...")
            
            # Send request and measure time
            start_time = time.time()
            
            async with self.session.post(
                self.api_url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=120)  # 2 minutes max
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Ollama API error {response.status}: {error_text}")
                
                # Parse response
                response_data = await response.json()
                response_time = time.time() - start_time
                
                # Extract response text
                response_text = response_data.get("message", {}).get("content", "")
                
                if not response_text:
                    raise Exception("Empty response from Ollama")
                
                # Store in conversation history
                self.conversation_history.append({"role": "user", "content": message})
                self.conversation_history.append({"role": "assistant", "content": response_text})
                
                # Log metrics
                total_duration = response_data.get("total_duration", 0) / 1e9  # Convert to seconds
                eval_count = response_data.get("eval_count", 0)
                
                logger.info(
                    f"Response received | Time: {response_time:.2f}s | "
                    f"Total: {total_duration:.2f}s | Tokens: {eval_count}"
                )
                logger.debug(f"Response: {response_text[:100]}...")
                
                return response_text, response_time
                
        except Exception as e:
            logger.error(f"Error sending message to Ollama: {e}")
            raise
            
    async def get_conversation_history(self) -> List[Message]:
        """Get the entire conversation history."""
        try:
            messages = []
            
            for msg in self.conversation_history:
                message = Message(
                    role=msg["role"],
                    content=msg["content"],
                    timestamp=time.time()
                )
                messages.append(message)
                
            return messages
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
            
    async def clear_conversation(self):
        """Clear the conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
        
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
                
                # Send message with context
                response, response_time = await self.send_message(
                    message,
                    context=self.conversation_history[:-1] if self.conversation_history else None
                )
                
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
        
    async def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current Ollama model."""
        try:
            show_url = self.api_url.replace("/api/chat", "/api/show")
            
            async with self.session.post(
                show_url,
                json={"name": self.model},
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    return {
                        "model": self.model,
                        "api_url": self.api_url,
                        "modelfile": data.get("modelfile", ""),
                        "parameters": data.get("parameters", {}),
                    }
                else:
                    return {
                        "model": self.model,
                        "api_url": self.api_url,
                        "error": f"Could not get model info: {response.status}"
                    }
                    
        except Exception as e:
            logger.warning(f"Could not get model info: {e}")
            return {
                "model": self.model,
                "api_url": self.api_url,
                "error": str(e)
            }
            
    async def check_health(self) -> bool:
        """Check if Ollama API is healthy and responsive."""
        try:
            # Send a simple test message
            response, _ = await self.send_message("test")
            return bool(response)
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

