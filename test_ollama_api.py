#!/usr/bin/env python3
"""
Quick test script to verify Ollama API is working correctly.
Run this before the full test suite to verify Ollama connection.
"""

import asyncio
import sys
sys.path.append('.')

from chatbot_testing_framework.automation.ollama_api_automator import OllamaApiAutomator


async def test_ollama():
    """Test if Ollama API is accessible and working."""
    
    print("🚀 Testing Ollama API Connection")
    print("=" * 60)
    
    api_url = "http://localhost:11434/api/chat"
    model = "llama3"
    
    print(f"📍 API URL: {api_url}")
    print(f"🤖 Model: {model}")
    print()
    
    try:
        async with OllamaApiAutomator(api_url=api_url, model=model) as automator:
            print("✅ Connection established")
            print()
            
            # Get model info
            print("📊 Getting model info...")
            model_info = await automator.get_model_info()
            print(f"   Model: {model_info.get('model', 'N/A')}")
            if 'error' in model_info:
                print(f"   ⚠️ {model_info['error']}")
            print()
            
            # Test 1: Simple greeting
            print("💬 Test 1: Simple Greeting")
            print("-" * 60)
            question1 = "Hello!"
            print(f"   Question: {question1}")
            
            response1, time1 = await automator.send_message(question1)
            print(f"   Response: {response1[:150]}...")
            print(f"   Time: {time1:.2f}s")
            print()
            
            # Test 2: Follow-up question
            print("💬 Test 2: Follow-up Question")
            print("-" * 60)
            question2 = "What is 2+2?"
            print(f"   Question: {question2}")
            
            response2, time2 = await automator.send_message(question2)
            print(f"   Response: {response2[:150]}...")
            print(f"   Time: {time2:.2f}s")
            print()
            
            # Test 3: Technical question
            print("💬 Test 3: Technical Question")
            print("-" * 60)
            question3 = "What is artificial intelligence?"
            print(f"   Question: {question3}")
            
            response3, time3 = await automator.send_message(question3)
            print(f"   Response: {response3[:150]}...")
            print(f"   Time: {time3:.2f}s")
            print()
            
            # Show conversation history
            print("📝 Conversation History")
            print("-" * 60)
            history = await automator.get_conversation_history()
            print(f"   Total messages: {len(history)}")
            for i, msg in enumerate(history):
                role_emoji = "👤" if msg.role == "user" else "🤖"
                print(f"   {role_emoji} {msg.role}: {msg.content[:80]}...")
            print()
            
            # Performance summary
            print("⚡ Performance Summary")
            print("-" * 60)
            avg_time = (time1 + time2 + time3) / 3
            print(f"   Average Response Time: {avg_time:.2f}s")
            print(f"   Min: {min(time1, time2, time3):.2f}s")
            print(f"   Max: {max(time1, time2, time3):.2f}s")
            print()
            
            print("=" * 60)
            print("✅ All Ollama API tests passed successfully!")
            print()
            print("🎯 You can now run the full test suite:")
            print("   python run_simple_tests.py --verbose")
            
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Error: {e}")
        print()
        print("💡 Troubleshooting:")
        print("   1. Make sure Ollama is running:")
        print("      - Check if service is running")
        print("      - Try: curl http://localhost:11434/api/tags")
        print()
        print("   2. Make sure llama3 model is installed:")
        print("      - Run: ollama pull llama3")
        print()
        print("   3. Check if port 11434 is accessible")
        print("=" * 60)
        return False
    
    return True


if __name__ == "__main__":
    success = asyncio.run(test_ollama())
    sys.exit(0 if success else 1)

