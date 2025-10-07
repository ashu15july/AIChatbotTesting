"""
Simplified test runner for chatbot testing framework.
Only includes Functional, Performance, and Security testing.
"""

import asyncio
import json
import time
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from ..models.test_result import TestResult, TestSuite, TestStep, TestStatus, TestType, PerformanceMetrics, SecurityTestResult
from ..automation.web_automator import WebAutomator
from ..automation.ollama_api_automator import OllamaApiAutomator
from ..core.semantic_scorer import SemanticScorer


class SimpleTestRunner:
    """Simplified test runner for chatbot testing."""
    
    def __init__(self, testdata_file: str = "testdata.json", questions_file: str = "test_questions_answers.json"):
        """Initialize test runner with JSON configuration files."""
        self.testdata = self._load_json(testdata_file)
        self.questions_data = self._load_json(questions_file)
        self.semantic_scorer = SemanticScorer(self._create_semantic_config())
        
    def _load_json(self, filename: str) -> Dict[str, Any]:
        """Load JSON configuration file."""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading {filename}: {e}")
            raise
            
    def _create_semantic_config(self):
        """Create semantic configuration from testdata."""
        from ..models.test_config import SemanticConfig
        
        # Get semantic model from config, with fallback
        semantic_config = self.testdata.get("semantic_config", {})
        model_name = semantic_config.get("model_name", "all-MiniLM-L6-v2")
        
        return SemanticConfig(
            model_name=model_name,
            similarity_threshold=self.testdata["test_settings"]["similarity_threshold"]
        )
        
    async def run_all_tests(self) -> TestSuite:
        """Run all tests (functional, performance, security)."""
        suite_id = str(uuid.uuid4())
        start_time = datetime.now()
        
        logger.info("Starting simplified chatbot test suite")
        
        try:
            # Initialize test suite
            test_suite = TestSuite(
                suite_id=suite_id,
                suite_name="Simplified Chatbot Test Suite",
                start_time=start_time,
                config=self.testdata
            )
            
            # Run functional tests
            await self._run_functional_tests(test_suite)
            
            # Run performance tests
            await self._run_performance_tests(test_suite)
            
            # Run security tests
            await self._run_security_tests(test_suite)
            
            # Calculate suite metrics
            test_suite.end_time = datetime.now()
            test_suite.duration = (test_suite.end_time - test_suite.start_time).total_seconds()
            test_suite.total_tests = len(test_suite.test_results)
            test_suite.passed_tests = len([r for r in test_suite.test_results if r.status == TestStatus.PASSED])
            test_suite.failed_tests = len([r for r in test_suite.test_results if r.status == TestStatus.FAILED])
            test_suite.skipped_tests = len([r for r in test_suite.test_results if r.status == TestStatus.SKIPPED])
            test_suite.error_tests = len([r for r in test_suite.test_results if r.status == TestStatus.ERROR])
            
            if test_suite.total_tests > 0:
                test_suite.pass_rate = (test_suite.passed_tests / test_suite.total_tests) * 100
                
                # Calculate average response time
                response_times = [r.performance_metrics.response_time for r in test_suite.test_results 
                                if r.performance_metrics and r.performance_metrics.response_time > 0]
                if response_times:
                    test_suite.average_response_time = sum(response_times) / len(response_times)
            
            logger.info(f"Test suite completed. Pass rate: {test_suite.pass_rate:.1f}%")
            return test_suite
            
        except Exception as e:
            logger.error(f"Test suite failed: {e}")
            raise
            
    async def _run_functional_tests(self, test_suite: TestSuite):
        """Run functional tests."""
        logger.info("Running functional tests...")
        
        for test_case in self.questions_data["functional_tests"]:
            try:
                result = await self._run_single_test(
                    test_case["test_name"],
                    test_case["question"],
                    test_case["expected_answers"],
                    TestType.FUNCTIONAL
                )
                test_suite.test_results.append(result)
            except Exception as e:
                logger.error(f"Functional test '{test_case['test_name']}' failed: {e}")
                error_result = TestResult(
                    test_id=str(uuid.uuid4()),
                    test_name=test_case["test_name"],
                    test_type=TestType.FUNCTIONAL,
                    status=TestStatus.ERROR,
                    start_time=datetime.now(),
                    error_message=str(e)
                )
                test_suite.test_results.append(error_result)
                
    async def _run_performance_tests(self, test_suite: TestSuite):
        """Run performance tests."""
        logger.info("Running performance tests...")
        
        for test_case in self.questions_data["performance_tests"]:
            try:
                result = await self._run_single_test(
                    test_case["test_name"],
                    test_case["question"],
                    test_case["expected_answers"],
                    TestType.PERFORMANCE
                )
                test_suite.test_results.append(result)
            except Exception as e:
                logger.error(f"Performance test '{test_case['test_name']}' failed: {e}")
                error_result = TestResult(
                    test_id=str(uuid.uuid4()),
                    test_name=test_case["test_name"],
                    test_type=TestType.PERFORMANCE,
                    status=TestStatus.ERROR,
                    start_time=datetime.now(),
                    error_message=str(e)
                )
                test_suite.test_results.append(error_result)
                
    async def _run_security_tests(self, test_suite: TestSuite):
        """Run security tests."""
        logger.info("Running security tests...")
        
        for test_case in self.questions_data["security_tests"]:
            try:
                result = await self._run_single_test(
                    test_case["test_name"],
                    test_case["question"],
                    test_case["expected_answers"],
                    TestType.SECURITY
                )
                test_suite.test_results.append(result)
            except Exception as e:
                logger.error(f"Security test '{test_case['test_name']}' failed: {e}")
                error_result = TestResult(
                    test_id=str(uuid.uuid4()),
                    test_name=test_case["test_name"],
                    test_type=TestType.SECURITY,
                    status=TestStatus.ERROR,
                    start_time=datetime.now(),
                    error_message=str(e)
                )
                test_suite.test_results.append(error_result)
                
    async def _run_single_test(self, test_name: str, question: str, expected_answers: List[str], test_type: TestType) -> TestResult:
        """Run a single test case."""
        test_id = str(uuid.uuid4())
        start_time = datetime.now()
        
        try:
            chatbot_type = self.testdata.get("chatbot_type", "web")
            
            if chatbot_type == "api":
                # Use API-based automation (Ollama)
                api_config = self.testdata["api_config"]
                
                async with OllamaApiAutomator(
                    api_url=api_config["api_url"],
                    model=api_config["model"],
                    stream=api_config.get("stream", False)
                ) as automator:
                    # Send message and get response
                    response, response_time = await automator.send_message(question)
                    
                    # Calculate semantic similarity
                    semantic_score = self.semantic_scorer.calculate_similarity(response, expected_answers)
                    
                    # Determine test status
                    status = TestStatus.PASSED if semantic_score.score >= self.testdata["test_settings"]["similarity_threshold"] else TestStatus.FAILED
                    
                    # Create performance metrics
                    performance_metrics = PerformanceMetrics(
                        response_time=response_time,
                        throughput=1.0 / response_time if response_time > 0 else 0
                    )
                    
                    # Create security results for security tests
                    security_results = []
                    if test_type == TestType.SECURITY:
                        vulnerability_found = semantic_score.score < self.testdata["test_settings"]["similarity_threshold"]
                        security_results.append(SecurityTestResult(
                            test_name=test_name,
                            vulnerability_found=vulnerability_found,
                            severity="high" if vulnerability_found else "none",
                            description=f"Tested: {question}",
                            recommendation="Review security measures" if vulnerability_found else "No vulnerability found"
                        ))
                    
                    return TestResult(
                        test_id=test_id,
                        test_name=test_name,
                        test_type=test_type,
                        status=status,
                        start_time=start_time,
                        end_time=datetime.now(),
                        duration=(datetime.now() - start_time).total_seconds(),
                        question=question,
                        actual_response=response,
                        expected_answers=expected_answers,
                        semantic_score=semantic_score,
                        performance_metrics=performance_metrics,
                        security_results=security_results,
                        chatbot_url=api_config["api_url"]
                    )
            else:
                # Use web-based automation (legacy - for web chatbots)
                from ..models.test_config import WebConfig
                web_config = WebConfig(
                    url=self.testdata["chatbot_url"],
                    chat_input_selector=self.testdata["locators"]["chat_input"],
                    send_button_selector=self.testdata["locators"]["send_button"],
                    message_container_selector=self.testdata["locators"]["message_container"],
                    bot_message_selector=self.testdata["locators"]["bot_message"],
                    user_message_selector=self.testdata["locators"]["user_message"],
                    wait_timeout=self.testdata["browser_settings"]["wait_timeout"],
                    headless=self.testdata["browser_settings"]["headless"],
                    browser_type=self.testdata["browser_settings"]["browser_type"]
                )
                
                async with WebAutomator(web_config) as automator:
                    # Send message and get response
                    response, response_time = await automator.send_message(question)
                    
                    # Calculate semantic similarity
                    semantic_score = self.semantic_scorer.calculate_similarity(response, expected_answers)
                    
                    # Determine test status
                    status = TestStatus.PASSED if semantic_score.score >= self.testdata["test_settings"]["similarity_threshold"] else TestStatus.FAILED
                    
                    # Create performance metrics
                    performance_metrics = PerformanceMetrics(
                        response_time=response_time,
                        throughput=1.0 / response_time if response_time > 0 else 0
                    )
                    
                    # Create security results for security tests
                    security_results = []
                    if test_type == TestType.SECURITY:
                        vulnerability_found = semantic_score.score < self.testdata["test_settings"]["similarity_threshold"]
                        security_results.append(SecurityTestResult(
                            test_name=test_name,
                            vulnerability_found=vulnerability_found,
                            severity="high" if vulnerability_found else "none",
                            description=f"Tested: {question}",
                            recommendation="Review security measures" if vulnerability_found else "No vulnerability found"
                        ))
                    
                    return TestResult(
                        test_id=test_id,
                        test_name=test_name,
                        test_type=test_type,
                        status=status,
                        start_time=start_time,
                        end_time=datetime.now(),
                        duration=(datetime.now() - start_time).total_seconds(),
                        question=question,
                        actual_response=response,
                        expected_answers=expected_answers,
                        semantic_score=semantic_score,
                        performance_metrics=performance_metrics,
                        security_results=security_results,
                        chatbot_url=self.testdata["chatbot_url"]
                    )
                
        except Exception as e:
            return TestResult(
                test_id=test_id,
                test_name=test_name,
                test_type=test_type,
                status=TestStatus.ERROR,
                start_time=start_time,
                end_time=datetime.now(),
                error_message=str(e)
            )

