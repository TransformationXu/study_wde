"""
Shared test fixtures for the RAG system tests.
"""
import pytest
from unittest.mock import MagicMock, Mock, patch
from typing import List, Dict, Any


@pytest.fixture
def mock_config():
    """Mock configuration for testing."""
    config = MagicMock()
    config.CHUNK_SIZE = 800
    config.CHUNK_OVERLAP = 100
    config.EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    config.MAX_RESULTS = 5
    config.MAX_HISTORY = 2
    config.CHROMA_PATH = "./test_chroma_db"
    config.ANTHROPIC_API_KEY = "test_api_key"
    config.ANTHROPIC_MODEL = "MiniMax-M2.7"
    config.ANTHROPIC_BASE_URL = "https://api.minimaxi.com/anthropic"
    return config


@pytest.fixture
def mock_vector_store():
    """Mock VectorStore for testing."""
    vector_store = MagicMock()
    vector_store.get_course_count.return_value = 3
    vector_store.get_existing_course_titles.return_value = [
        "Python Programming Basics",
        "Advanced Machine Learning",
        "Data Structures and Algorithms"
    ]
    vector_store.search.return_value = [
        {
            "content": "Python is a high-level programming language.",
            "course_title": "Python Programming Basics",
            "lesson_number": 1,
            "chunk_index": 0
        }
    ]
    vector_store.add_course_metadata.return_value = None
    vector_store.add_course_content.return_value = None
    return vector_store


@pytest.fixture
def mock_ai_generator():
    """Mock AIGenerator for testing."""
    ai_generator = MagicMock()
    ai_generator.generate_response.return_value = (
        "Python is a high-level programming language created by Guido van Rossum. "
        "It emphasizes code readability with its notable use of significant whitespace."
    )
    return ai_generator


@pytest.fixture
def mock_session_manager():
    """Mock SessionManager for testing."""
    session_manager = MagicMock()
    session_manager.create_session.return_value = "test_session_1"
    session_manager.get_conversation_history.return_value = None
    session_manager.add_exchange.return_value = None
    session_manager.clear_session.return_value = None
    return session_manager


@pytest.fixture
def mock_rag_system(mock_config, mock_vector_store, mock_ai_generator, mock_session_manager):
    """Mock RAGSystem for testing."""
    with patch("backend.rag_system.DocumentProcessor") as mock_doc_proc, \
         patch("backend.rag_system.VectorStore", return_value=mock_vector_store), \
         patch("backend.rag_system.AIGenerator", return_value=mock_ai_generator), \
         patch("backend.rag_system.SessionManager", return_value=mock_session_manager), \
         patch("backend.rag_system.ToolManager") as mock_tool_mgr, \
         patch("backend.rag_system.CourseSearchTool"), \
         patch("backend.rag_system.CourseOutlineTool"):

        mock_tool_mgr.return_value.get_tool_definitions.return_value = []
        mock_tool_mgr.return_value.get_last_sources.return_value = []
        mock_tool_mgr.return_value.reset_sources.return_value = None

        from backend.rag_system import RAGSystem
        rag_system = RAGSystem(mock_config)

        # Replace real methods with mocks
        rag_system.query = MagicMock(return_value=(
            "Mocked response",
            ["source1", "source2"]
        ))
        rag_system.get_course_analytics = MagicMock(return_value={
            "total_courses": 3,
            "course_titles": ["Course A", "Course B"]
        })

        # Attach mocks to access them in tests
        rag_system._mock_vector_store = mock_vector_store
        rag_system._mock_ai_generator = mock_ai_generator
        rag_system._mock_session_manager = mock_session_manager
        rag_system._mock_tool_manager = mock_tool_mgr.return_value

        return rag_system


@pytest.fixture
def sample_query_request():
    """Sample query request data."""
    return {
        "query": "What is Python?",
        "session_id": "test_session_1"
    }


@pytest.fixture
def sample_course_stats():
    """Expected course statistics response."""
    return {
        "total_courses": 3,
        "course_titles": [
            "Python Programming Basics",
            "Advanced Machine Learning",
            "Data Structures and Algorithms"
        ]
    }


@pytest.fixture
def app_with_mock_rag(mock_rag_system):
    """FastAPI test client with mocked RAG system."""
    from fastapi.testclient import TestClient
    from backend.app import app

    # Override the rag_system dependency
    app.dependency_overrides = {}

    with patch("backend.app.rag_system", mock_rag_system):
        client = TestClient(app)
        yield client


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    from fastapi.testclient import TestClient
    from backend.app import app
    return TestClient(app)


@pytest.fixture
def mock_course_data():
    """Sample course data for testing."""
    return {
        "title": "Python Programming Basics",
        "course_link": "https://example.com/python-basics",
        "instructor": "Dr. John Smith",
        "lessons": [
            {"lesson_number": 1, "title": "Introduction to Python", "lesson_link": "https://example.com/lesson1"},
            {"lesson_number": 2, "title": "Variables and Data Types", "lesson_link": "https://example.com/lesson2"},
            {"lesson_number": 3, "title": "Control Flow", "lesson_link": "https://example.com/lesson3"},
        ]
    }


@pytest.fixture
def mock_search_results():
    """Sample search results for testing."""
    return [
        {
            "content": "Python is a high-level, interpreted programming language.",
            "course_title": "Python Programming Basics",
            "lesson_number": 1,
            "chunk_index": 0
        },
        {
            "content": "Python supports multiple programming paradigms including procedural.",
            "course_title": "Python Programming Basics",
            "lesson_number": 1,
            "chunk_index": 1
        }
    ]
