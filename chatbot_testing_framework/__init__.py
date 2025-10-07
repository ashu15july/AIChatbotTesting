"""
Simplified AI Chatbot Testing Framework

A streamlined framework for testing AI chatbots with support for:
- Functional testing (conversation flow, intent recognition)
- Performance testing (response time, concurrent users)
- Security testing (prompt injection, data leakage)
- Web automation using Playwright
- JSON-based configuration
- Comprehensive reporting
"""

__version__ = "2.0.0"
__author__ = "Simplified AI Chatbot Testing Framework"

from .core.simple_test_runner import SimpleTestRunner
from .core.semantic_scorer import SemanticScorer
from .automation.web_automator import WebAutomator
from .models.test_result import TestResult
from .reporting.report_generator import ReportGenerator

__all__ = [
    "SimpleTestRunner",
    "SemanticScorer", 
    "WebAutomator",
    "TestResult",
    "ReportGenerator"
]
