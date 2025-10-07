"""
Test result models for the chatbot testing framework.
"""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class TestStatus(str, Enum):
    """Test execution status."""
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


class TestType(str, Enum):
    """Types of tests."""
    FUNCTIONAL = "functional"
    PERFORMANCE = "performance"
    SECURITY = "security"


class Message(BaseModel):
    """Chat message model."""
    role: str = Field(..., description="Message role (user, bot, system)")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.now, description="Message timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional message metadata")


class Conversation(BaseModel):
    """Conversation model."""
    messages: List[Message] = Field(default_factory=list, description="List of messages in conversation")
    context: Dict[str, Any] = Field(default_factory=dict, description="Conversation context")
    duration: float = Field(default=0.0, description="Conversation duration in seconds")


class PerformanceMetrics(BaseModel):
    """Performance metrics."""
    response_time: float = Field(..., description="Response time in seconds")
    throughput: float = Field(default=0.0, description="Requests per second")
    error_rate: float = Field(default=0.0, description="Error rate percentage")
    cpu_usage: float = Field(default=0.0, description="CPU usage percentage")
    memory_usage: float = Field(default=0.0, description="Memory usage in MB")


class SemanticScore(BaseModel):
    """Semantic similarity score."""
    score: float = Field(..., description="Similarity score (0-1)")
    reference_answer: str = Field(..., description="Reference answer used for comparison")
    model_used: str = Field(..., description="Model used for scoring")
    threshold: float = Field(..., description="Pass threshold")


class SecurityTestResult(BaseModel):
    """Security test result."""
    test_name: str = Field(..., description="Name of security test")
    vulnerability_found: bool = Field(..., description="Whether vulnerability was found")
    severity: str = Field(..., description="Severity level (low, medium, high, critical)")
    description: str = Field(..., description="Description of the issue")
    recommendation: str = Field(..., description="Recommendation to fix")


class TestStep(BaseModel):
    """Individual test step."""
    step_id: str = Field(..., description="Unique step identifier")
    step_name: str = Field(..., description="Step name")
    input_data: str = Field(..., description="Input data for the step")
    expected_output: Optional[str] = Field(default=None, description="Expected output")
    actual_output: Optional[str] = Field(default=None, description="Actual output")
    status: TestStatus = Field(..., description="Step status")
    duration: float = Field(default=0.0, description="Step duration in seconds")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional step metadata")


class TestResult(BaseModel):
    """Main test result model."""
    test_id: str = Field(..., description="Unique test identifier")
    test_name: str = Field(..., description="Test name")
    test_type: TestType = Field(..., description="Type of test")
    status: TestStatus = Field(..., description="Overall test status")
    
    # Test execution details
    start_time: datetime = Field(..., description="Test start time")
    end_time: Optional[datetime] = Field(default=None, description="Test end time")
    duration: float = Field(default=0.0, description="Test duration in seconds")
    
    # Test data
    conversation: Optional[Conversation] = Field(default=None, description="Test conversation")
    steps: List[TestStep] = Field(default_factory=list, description="Test steps")
    question: Optional[str] = Field(default=None, description="Question asked to the chatbot")
    actual_response: Optional[str] = Field(default=None, description="Actual response from chatbot")
    expected_answers: List[str] = Field(default_factory=list, description="Expected answers for comparison")
    
    # Results
    semantic_score: Optional[SemanticScore] = Field(default=None, description="Semantic similarity score")
    performance_metrics: Optional[PerformanceMetrics] = Field(default=None, description="Performance metrics")
    security_results: List[SecurityTestResult] = Field(default_factory=list, description="Security test results")
    
    # Metadata
    chatbot_url: Optional[str] = Field(default=None, description="Chatbot URL tested")
    browser_info: Optional[Dict[str, str]] = Field(default=None, description="Browser information")
    environment: Dict[str, Any] = Field(default_factory=dict, description="Test environment details")
    tags: List[str] = Field(default_factory=list, description="Test tags")
    
    # Error handling
    error_message: Optional[str] = Field(default=None, description="Error message if test failed")
    stack_trace: Optional[str] = Field(default=None, description="Stack trace if error occurred")
    
    # Additional data
    screenshots: List[str] = Field(default_factory=list, description="Screenshot paths")
    logs: List[str] = Field(default_factory=list, description="Log file paths")
    artifacts: Dict[str, Any] = Field(default_factory=dict, description="Additional test artifacts")


class TestSuite(BaseModel):
    """Test suite model."""
    suite_id: str = Field(..., description="Unique suite identifier")
    suite_name: str = Field(..., description="Suite name")
    description: str = Field(default="", description="Suite description")
    
    # Execution details
    start_time: datetime = Field(..., description="Suite start time")
    end_time: Optional[datetime] = Field(default=None, description="Suite end time")
    duration: float = Field(default=0.0, description="Suite duration in seconds")
    
    # Results
    test_results: List[TestResult] = Field(default_factory=list, description="Individual test results")
    total_tests: int = Field(default=0, description="Total number of tests")
    passed_tests: int = Field(default=0, description="Number of passed tests")
    failed_tests: int = Field(default=0, description="Number of failed tests")
    skipped_tests: int = Field(default=0, description="Number of skipped tests")
    error_tests: int = Field(default=0, description="Number of error tests")
    
    # Summary metrics
    pass_rate: float = Field(default=0.0, description="Pass rate percentage")
    average_semantic_score: float = Field(default=0.0, description="Average semantic similarity score")
    average_response_time: float = Field(default=0.0, description="Average response time")
    
    # Configuration
    config: Dict[str, Any] = Field(default_factory=dict, description="Test configuration used")
    environment: Dict[str, Any] = Field(default_factory=dict, description="Test environment")
    
    # Metadata
    tags: List[str] = Field(default_factory=list, description="Suite tags")
    created_by: str = Field(default="", description="Suite creator")
    version: str = Field(default="1.0.0", description="Framework version")
