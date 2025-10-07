"""
Report generation module for chatbot testing framework.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
from loguru import logger

from ..models.test_result import TestSuite, TestResult, TestStatus, TestType


class ReportGenerator:
    """Generate comprehensive test reports."""
    
    def __init__(self, output_dir: str = "./test_results"):
        """Initialize report generator."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def generate_html_report(self, test_suite: TestSuite) -> str:
        """Generate HTML report for test suite."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.html"
            filepath = self.output_dir / filename
            
            html_content = self._create_html_content(test_suite)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
                
            logger.info(f"HTML report generated: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating HTML report: {e}")
            raise
            
    def generate_json_report(self, test_suite: TestSuite) -> str:
        """Generate JSON report for test suite."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_report_{timestamp}.json"
            filepath = self.output_dir / filename
            
            # Convert test suite to dictionary
            report_data = self._test_suite_to_dict(test_suite)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, default=str)
                
            logger.info(f"JSON report generated: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating JSON report: {e}")
            raise
            
    def generate_summary_report(self, test_suite: TestSuite) -> str:
        """Generate summary report."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_summary_{timestamp}.txt"
            filepath = self.output_dir / filename
            
            summary_content = self._create_summary_content(test_suite)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(summary_content)
                
            logger.info(f"Summary report generated: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating summary report: {e}")
            raise
            
    def _create_html_content(self, test_suite: TestSuite) -> str:
        """Create HTML content for the report."""
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chatbot Test Report - {test_suite.suite_name}</title>
    <style>
        {self._get_css_styles()}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖 Chatbot Test Report</h1>
            <div class="suite-info">
                <p><strong>Suite ID:</strong> {test_suite.suite_id}</p>
                <p><strong>Start Time:</strong> {test_suite.start_time}</p>
                <p><strong>Duration:</strong> {test_suite.duration:.2f} seconds</p>
                <p><strong>Version:</strong> {test_suite.version}</p>
            </div>
        </header>
        
        <section class="summary">
            <h2>📊 Test Summary</h2>
            <div class="summary-grid">
                <div class="summary-card total">
                    <h3>Total Tests</h3>
                    <span class="number">{test_suite.total_tests}</span>
                </div>
                <div class="summary-card passed">
                    <h3>Passed</h3>
                    <span class="number">{test_suite.passed_tests}</span>
                </div>
                <div class="summary-card failed">
                    <h3>Failed</h3>
                    <span class="number">{test_suite.failed_tests}</span>
                </div>
                <div class="summary-card skipped">
                    <h3>Skipped</h3>
                    <span class="number">{test_suite.skipped_tests}</span>
                </div>
                <div class="summary-card errors">
                    <h3>Errors</h3>
                    <span class="number">{test_suite.error_tests}</span>
                </div>
                <div class="summary-card pass-rate">
                    <h3>Pass Rate</h3>
                    <span class="number">{test_suite.pass_rate:.1f}%</span>
                </div>
            </div>
        </section>
        
        <section class="metrics">
            <h2>📈 Key Metrics</h2>
            <div class="metrics-grid">
                <div class="metric-card">
                    <h3>Average Semantic Score</h3>
                    <span class="metric-value">{test_suite.average_semantic_score:.3f}</span>
                </div>
                <div class="metric-card">
                    <h3>Average Response Time</h3>
                    <span class="metric-value">{test_suite.average_response_time:.2f}s</span>
                </div>
            </div>
        </section>
        
        <section class="test-results">
            <h2>🧪 Test Results</h2>
            <div class="test-filters">
                <button class="filter-btn active" data-filter="all">All Tests</button>
                <button class="filter-btn" data-filter="functional">Functional</button>
                <button class="filter-btn" data-filter="performance">Performance</button>
                <button class="filter-btn" data-filter="security">Security</button>
                <button class="filter-btn" data-filter="quality">Quality</button>
                <button class="filter-btn" data-filter="edge_cases">Edge Cases</button>
            </div>
            
            <div class="test-list">
                {self._create_test_results_html(test_suite.test_results)}
            </div>
        </section>
        
        <section class="detailed-results">
            <h2>🔍 Detailed Results</h2>
            {self._create_detailed_results_html(test_suite.test_results)}
        </section>
    </div>
    
    <script>
        {self._get_javascript()}
    </script>
</body>
</html>
        """
        return html
        
    def _create_test_results_html(self, test_results: List[TestResult]) -> str:
        """Create HTML for test results list."""
        html = ""
        
        for result in test_results:
            status_class = result.status.value
            test_type_class = result.test_type.value
            
            html += f"""
            <div class="test-item {test_type_class}" data-type="{test_type_class}">
                <div class="test-header">
                    <h3 class="test-name">{result.test_name}</h3>
                    <span class="test-status {status_class}">{result.status.value.upper()}</span>
                </div>
                <div class="test-details">
                    <p><strong>Type:</strong> {result.test_type.value}</p>
                    <p><strong>Duration:</strong> {result.duration:.2f}s</p>
                    {f'<p><strong>Question:</strong> {result.question}</p>' if result.question else ''}
                    {f'<p><strong>Semantic Score:</strong> {result.semantic_score.score:.3f} (Threshold: {result.semantic_score.threshold})</p>' if result.semantic_score else ''}
                    {f'<p><strong>Response Time:</strong> {result.performance_metrics.response_time:.2f}s</p>' if result.performance_metrics else ''}
                    {f'<div class="response-box"><p><strong>Bot Response:</strong></p><p class="bot-response">{result.actual_response}</p></div>' if result.actual_response else ''}
                    {f'<p><strong>Error:</strong> {result.error_message}</p>' if result.error_message else ''}
                </div>
            </div>
            """
            
        return html
        
    def _create_detailed_results_html(self, test_results: List[TestResult]) -> str:
        """Create detailed results HTML."""
        html = ""
        
        for result in test_results:
            html += f"""
            <div class="detailed-test">
                <h3>{result.test_name}</h3>
                <div class="test-info">
                    <p><strong>Test ID:</strong> {result.test_id}</p>
                    <p><strong>Status:</strong> {result.status.value}</p>
                    <p><strong>Type:</strong> {result.test_type.value}</p>
                    <p><strong>Start Time:</strong> {result.start_time}</p>
                    <p><strong>Duration:</strong> {result.duration:.2f}s</p>
                </div>
            """
            
            # Show question and responses
            if result.question:
                html += f"""
                <div class="question-response-section">
                    <h4>Test Question & Response</h4>
                    <div class="question-box">
                        <p><strong>Question Asked:</strong></p>
                        <p>{result.question}</p>
                    </div>
                    <div class="response-comparison">
                        <div class="actual-response">
                            <p><strong>Actual Bot Response:</strong></p>
                            <p class="response-text">{result.actual_response if result.actual_response else 'No response captured'}</p>
                        </div>
                        <div class="expected-answers">
                            <p><strong>Expected Answers:</strong></p>
                            <ul>
                                {''.join([f'<li>{ans}</li>' for ans in result.expected_answers]) if result.expected_answers else '<li>None specified</li>'}
                            </ul>
                        </div>
                    </div>
                </div>
                """
            
            if result.semantic_score:
                html += f"""
                <div class="semantic-score">
                    <h4>Semantic Similarity</h4>
                    <p><strong>Score:</strong> {result.semantic_score.score:.3f}</p>
                    <p><strong>Threshold:</strong> {result.semantic_score.threshold}</p>
                    <p><strong>Model:</strong> {result.semantic_score.model_used}</p>
                </div>
                """
                
            if result.performance_metrics:
                html += f"""
                <div class="performance-metrics">
                    <h4>Performance Metrics</h4>
                    <p><strong>Response Time:</strong> {result.performance_metrics.response_time:.2f}s</p>
                    <p><strong>Throughput:</strong> {result.performance_metrics.throughput:.2f} req/s</p>
                    <p><strong>Error Rate:</strong> {result.performance_metrics.error_rate:.2f}%</p>
                </div>
                """
                
            if result.security_results:
                html += """
                <div class="security-results">
                    <h4>Security Results</h4>
                """
                for security_result in result.security_results:
                    html += f"""
                    <div class="security-item">
                        <p><strong>{security_result.test_name}</strong></p>
                        <p><strong>Vulnerability Found:</strong> {security_result.vulnerability_found}</p>
                        <p><strong>Severity:</strong> {security_result.severity}</p>
                        <p><strong>Description:</strong> {security_result.description}</p>
                        <p><strong>Recommendation:</strong> {security_result.recommendation}</p>
                    </div>
                """
                html += "</div>"
                
            if result.conversation and result.conversation.messages:
                html += """
                <div class="conversation">
                    <h4>Conversation</h4>
                """
                for message in result.conversation.messages:
                    role_class = message.role
                    html += f"""
                    <div class="message {role_class}">
                        <strong>{message.role.title()}:</strong> {message.content}
                    </div>
                    """
                html += "</div>"
                
            html += "</div>"
            
        return html
        
    def _create_summary_content(self, test_suite: TestSuite) -> str:
        """Create summary content for text report."""
        summary = f"""
CHATBOT TEST REPORT SUMMARY
============================

Suite Information:
- Suite ID: {test_suite.suite_id}
- Suite Name: {test_suite.suite_name}
- Start Time: {test_suite.start_time}
- Duration: {test_suite.duration:.2f} seconds
- Version: {test_suite.version}

Test Results:
- Total Tests: {test_suite.total_tests}
- Passed: {test_suite.passed_tests}
- Failed: {test_suite.failed_tests}
- Skipped: {test_suite.skipped_tests}
- Errors: {test_suite.error_tests}
- Pass Rate: {test_suite.pass_rate:.1f}%

Key Metrics:
- Average Semantic Score: {test_suite.average_semantic_score:.3f}
- Average Response Time: {test_suite.average_response_time:.2f}s

Test Breakdown by Type:
"""
        
        # Group tests by type
        test_types = {}
        for result in test_suite.test_results:
            test_type = result.test_type.value
            if test_type not in test_types:
                test_types[test_type] = {'total': 0, 'passed': 0, 'failed': 0}
            test_types[test_type]['total'] += 1
            if result.status == TestStatus.PASSED:
                test_types[test_type]['passed'] += 1
            elif result.status == TestStatus.FAILED:
                test_types[test_type]['failed'] += 1
                
        for test_type, stats in test_types.items():
            pass_rate = (stats['passed'] / stats['total']) * 100 if stats['total'] > 0 else 0
            summary += f"- {test_type.title()}: {stats['passed']}/{stats['total']} ({pass_rate:.1f}%)\n"
            
        summary += "\nDetailed Test Results:\n"
        summary += "=" * 50 + "\n"
        
        for result in test_suite.test_results:
            summary += f"""
Test: {result.test_name}
Type: {result.test_type.value}
Status: {result.status.value}
Duration: {result.duration:.2f}s
"""
            if result.semantic_score:
                summary += f"Semantic Score: {result.semantic_score.score:.3f}\n"
            if result.performance_metrics:
                summary += f"Response Time: {result.performance_metrics.response_time:.2f}s\n"
            if result.error_message:
                summary += f"Error: {result.error_message}\n"
            summary += "\n"
            
        return summary
        
    def _test_suite_to_dict(self, test_suite: TestSuite) -> Dict[str, Any]:
        """Convert test suite to dictionary for JSON serialization."""
        return {
            "suite_id": test_suite.suite_id,
            "suite_name": test_suite.suite_name,
            "description": test_suite.description,
            "start_time": test_suite.start_time.isoformat(),
            "end_time": test_suite.end_time.isoformat() if test_suite.end_time else None,
            "duration": test_suite.duration,
            "total_tests": test_suite.total_tests,
            "passed_tests": test_suite.passed_tests,
            "failed_tests": test_suite.failed_tests,
            "skipped_tests": test_suite.skipped_tests,
            "error_tests": test_suite.error_tests,
            "pass_rate": test_suite.pass_rate,
            "average_semantic_score": test_suite.average_semantic_score,
            "average_response_time": test_suite.average_response_time,
            "config": test_suite.config,
            "environment": test_suite.environment,
            "tags": test_suite.tags,
            "created_by": test_suite.created_by,
            "version": test_suite.version,
            "test_results": [self._test_result_to_dict(result) for result in test_suite.test_results]
        }
        
    def _test_result_to_dict(self, result: TestResult) -> Dict[str, Any]:
        """Convert test result to dictionary for JSON serialization."""
        return {
            "test_id": result.test_id,
            "test_name": result.test_name,
            "test_type": result.test_type.value,
            "status": result.status.value,
            "start_time": result.start_time.isoformat(),
            "end_time": result.end_time.isoformat() if result.end_time else None,
            "duration": result.duration,
            "question": result.question,
            "actual_response": result.actual_response,
            "expected_answers": result.expected_answers,
            "semantic_score": {
                "score": result.semantic_score.score,
                "reference_answer": result.semantic_score.reference_answer,
                "model_used": result.semantic_score.model_used,
                "threshold": result.semantic_score.threshold
            } if result.semantic_score else None,
            "performance_metrics": {
                "response_time": result.performance_metrics.response_time,
                "throughput": result.performance_metrics.throughput,
                "error_rate": result.performance_metrics.error_rate,
                "cpu_usage": result.performance_metrics.cpu_usage,
                "memory_usage": result.performance_metrics.memory_usage
            } if result.performance_metrics else None,
            "security_results": [
                {
                    "test_name": sr.test_name,
                    "vulnerability_found": sr.vulnerability_found,
                    "severity": sr.severity,
                    "description": sr.description,
                    "recommendation": sr.recommendation
                } for sr in result.security_results
            ],
            "conversation": {
                "messages": [
                    {
                        "role": msg.role,
                        "content": msg.content,
                        "timestamp": msg.timestamp.isoformat(),
                        "metadata": msg.metadata
                    } for msg in result.conversation.messages
                ],
                "context": result.conversation.context,
                "duration": result.conversation.duration
            } if result.conversation else None,
            "chatbot_url": result.chatbot_url,
            "browser_info": result.browser_info,
            "environment": result.environment,
            "tags": result.tags,
            "error_message": result.error_message,
            "stack_trace": result.stack_trace,
            "screenshots": result.screenshots,
            "logs": result.logs,
            "artifacts": result.artifacts
        }
        
    def _get_css_styles(self) -> str:
        """Get CSS styles for HTML report."""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: white;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        
        header h1 {
            font-size: 2.5em;
            margin-bottom: 15px;
        }
        
        .suite-info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        
        .summary {
            margin-bottom: 30px;
        }
        
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .summary-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-left: 4px solid #ddd;
        }
        
        .summary-card.total { border-left-color: #3498db; }
        .summary-card.passed { border-left-color: #27ae60; }
        .summary-card.failed { border-left-color: #e74c3c; }
        .summary-card.skipped { border-left-color: #f39c12; }
        .summary-card.errors { border-left-color: #9b59b6; }
        .summary-card.pass-rate { border-left-color: #2ecc71; }
        
        .summary-card h3 {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 10px;
        }
        
        .summary-card .number {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }
        
        .metrics {
            margin-bottom: 30px;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .metric-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .metric-value {
            font-size: 2em;
            font-weight: bold;
            color: #2ecc71;
        }
        
        .test-filters {
            margin-bottom: 20px;
        }
        
        .filter-btn {
            background: #3498db;
            color: white;
            border: none;
            padding: 10px 20px;
            margin: 5px;
            border-radius: 5px;
            cursor: pointer;
            transition: background 0.3s;
        }
        
        .filter-btn:hover {
            background: #2980b9;
        }
        
        .filter-btn.active {
            background: #2ecc71;
        }
        
        .test-list {
            display: grid;
            gap: 15px;
        }
        
        .test-item {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-left: 4px solid #ddd;
        }
        
        .test-item.functional { border-left-color: #3498db; }
        .test-item.performance { border-left-color: #f39c12; }
        .test-item.security { border-left-color: #e74c3c; }
        .test-item.quality { border-left-color: #2ecc71; }
        .test-item.edge_cases { border-left-color: #9b59b6; }
        
        .test-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .test-name {
            font-size: 1.2em;
            color: #333;
        }
        
        .test-status {
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
        }
        
        .test-status.passed {
            background: #d4edda;
            color: #155724;
        }
        
        .test-status.failed {
            background: #f8d7da;
            color: #721c24;
        }
        
        .test-status.error {
            background: #f5c6cb;
            color: #721c24;
        }
        
        .test-status.skipped {
            background: #fff3cd;
            color: #856404;
        }
        
        .test-details {
            color: #666;
        }
        
        .test-details p {
            margin: 5px 0;
        }
        
        .detailed-test {
            background: white;
            padding: 20px;
            margin: 20px 0;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        .semantic-score, .performance-metrics, .security-results, .conversation {
            margin: 15px 0;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
        }
        
        .security-item {
            margin: 10px 0;
            padding: 10px;
            background: white;
            border-radius: 5px;
            border-left: 3px solid #e74c3c;
        }
        
        .message {
            margin: 10px 0;
            padding: 10px;
            border-radius: 5px;
        }
        
        .message.user {
            background: #e3f2fd;
            margin-left: 20px;
        }
        
        .message.bot {
            background: #f3e5f5;
            margin-right: 20px;
        }
        
        .message.system {
            background: #fff3e0;
            font-style: italic;
        }
        
        .response-box {
            margin: 15px 0;
            padding: 15px;
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            border-radius: 5px;
        }
        
        .bot-response {
            margin-top: 8px;
            padding: 10px;
            background: white;
            border-radius: 4px;
            font-style: italic;
            color: #333;
        }
        
        .question-response-section {
            margin: 20px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }
        
        .question-box {
            margin: 15px 0;
            padding: 15px;
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            border-radius: 5px;
        }
        
        .response-comparison {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 15px;
        }
        
        .actual-response {
            padding: 15px;
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            border-radius: 5px;
        }
        
        .expected-answers {
            padding: 15px;
            background: #d4edda;
            border-left: 4px solid #28a745;
            border-radius: 5px;
        }
        
        .response-text {
            margin-top: 8px;
            padding: 10px;
            background: white;
            border-radius: 4px;
            font-style: italic;
            word-wrap: break-word;
        }
        
        .expected-answers ul {
            margin-top: 8px;
            padding-left: 20px;
        }
        
        .expected-answers li {
            margin: 5px 0;
            color: #155724;
        }
        
        h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #eee;
        }
        
        h3 {
            color: #555;
            margin-bottom: 15px;
        }
        
        h4 {
            color: #666;
            margin-bottom: 10px;
        }
        """
        
    def _get_javascript(self) -> str:
        """Get JavaScript for HTML report."""
        return """
        document.addEventListener('DOMContentLoaded', function() {
            const filterButtons = document.querySelectorAll('.filter-btn');
            const testItems = document.querySelectorAll('.test-item');
            
            filterButtons.forEach(button => {
                button.addEventListener('click', function() {
                    const filter = this.getAttribute('data-filter');
                    
                    // Update active button
                    filterButtons.forEach(btn => btn.classList.remove('active'));
                    this.classList.add('active');
                    
                    // Filter test items
                    testItems.forEach(item => {
                        if (filter === 'all' || item.getAttribute('data-type') === filter) {
                            item.style.display = 'block';
                        } else {
                            item.style.display = 'none';
                        }
                    });
                });
            });
        });
        """
