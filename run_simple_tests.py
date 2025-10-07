#!/usr/bin/env python3
"""
Simplified script to run chatbot tests using JSON configuration.
"""

import asyncio
import argparse
import sys
import json
from pathlib import Path
from loguru import logger

# Add the framework to the path
sys.path.append(str(Path(__file__).parent))

from chatbot_testing_framework.core.simple_test_runner import SimpleTestRunner
from chatbot_testing_framework.reporting.report_generator import ReportGenerator


async def main():
    """Main function to run simplified chatbot tests."""
    parser = argparse.ArgumentParser(description="Run simplified chatbot tests")
    parser.add_argument(
        "--testdata", 
        type=str, 
        default="testdata.json",
        help="Path to testdata.json file"
    )
    parser.add_argument(
        "--questions",
        type=str,
        default="test_questions_answers.json",
        help="Path to test_questions_answers.json file"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./test_results",
        help="Output directory for test results"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Configure logging
    log_level = "DEBUG" if args.verbose else "INFO"
    logger.remove()
    logger.add(
        sys.stdout,
        level=log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    
    try:
        logger.info("🤖 Starting Simplified Chatbot Test Framework")
        logger.info("=" * 60)
        
        # Create test runner
        test_runner = SimpleTestRunner(args.testdata, args.questions)
        
        # Run test suite
        logger.info("Running test suite...")
        test_suite = await test_runner.run_all_tests()
        
        # Generate reports
        logger.info("Generating reports...")
        report_generator = ReportGenerator(args.output_dir)
        
        html_report = report_generator.generate_html_report(test_suite)
        json_report = report_generator.generate_json_report(test_suite)
        summary_report = report_generator.generate_summary_report(test_suite)
        
        # Print summary
        logger.info("=" * 60)
        logger.info("📊 TEST RESULTS SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total Tests: {test_suite.total_tests}")
        logger.info(f"Passed: {test_suite.passed_tests}")
        logger.info(f"Failed: {test_suite.failed_tests}")
        logger.info(f"Skipped: {test_suite.skipped_tests}")
        logger.info(f"Errors: {test_suite.error_tests}")
        logger.info(f"Pass Rate: {test_suite.pass_rate:.1f}%")
        logger.info(f"Average Response Time: {test_suite.average_response_time:.2f}s")
        logger.info("=" * 60)
        
        # Show individual test results
        logger.info("🧪 INDIVIDUAL TEST RESULTS")
        logger.info("=" * 60)
        
        for result in test_suite.test_results:
            status_emoji = "✅" if result.status.value == "passed" else "❌" if result.status.value == "failed" else "⚠️"
            logger.info(f"{status_emoji} {result.test_name} ({result.test_type.value}) - {result.status.value}")
            
            if result.semantic_score:
                logger.info(f"   Semantic Score: {result.semantic_score.score:.3f} (Threshold: {result.semantic_score.threshold})")
            if result.performance_metrics:
                logger.info(f"   Response Time: {result.performance_metrics.response_time:.2f}s")
            
            # Show actual response for failed tests
            if result.status.value == "failed" and result.actual_response:
                logger.info(f"   Question: {result.question}")
                logger.info(f"   Bot Response: {result.actual_response[:150]}{'...' if len(result.actual_response) > 150 else ''}")
            
            if result.error_message:
                logger.info(f"   Error: {result.error_message}")
        
        logger.info("=" * 60)
        logger.info(f"📄 Reports generated:")
        logger.info(f"   HTML: {html_report}")
        logger.info(f"   JSON: {json_report}")
        logger.info(f"   Summary: {summary_report}")
        logger.info("=" * 60)
        
        # Get pass threshold from config (default 80%)
        pass_threshold = test_suite.config.get("test_settings", {}).get("pass_threshold", 80)
        
        if test_suite.pass_rate >= pass_threshold:
            logger.info("🎉 Tests completed successfully!")
        else:
            logger.warning("⚠️ Some tests failed. Check the reports for details.")
        
        return 0 if test_suite.pass_rate >= pass_threshold else 1
        
    except Exception as e:
        logger.error(f"❌ Test execution failed: {e}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

