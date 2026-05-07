"""
Unit tests for the RAG system components.
Tests core functionality of RAGSystem and its components.
"""
import pytest
from unittest.mock import MagicMock, patch, Mock
from typing import List, Dict, Any


class TestRAGSystemInitialization:
    """Tests for RAGSystem initialization."""

    def test_rag_system_init_with_mock_config(self, mock_config):
        """Test RAGSystem initializes with config."""
        with patch("backend.rag_system.DocumentProcessor") as mock_doc, \
             patch("backend.rag_system.VectorStore") as mock_vs, \
             patch("backend.rag_system.AIGenerator") as mock_ai, \
             patch("backend.rag_system.SessionManager") as mock_sm, \
             patch("backend.rag_system.ToolManager") as mock_tm, \
             patch("backend.rag_system.CourseSearchTool"), \
             patch("backend.rag_system.CourseOutlineTool"):

            from backend.rag_system import RAGSystem

            rag = RAGSystem(mock_config)

            assert rag.config == mock_config
            mock_doc.assert_called_once()
            mock_vs.assert_called_once()
            mock_ai.assert_called_once()
            mock_sm.assert_called_once()

    def test_rag_system_tool_manager_initialized(self, mock_config):
        """Test RAGSystem initializes tool manager with tools."""
        with patch("backend.rag_system.DocumentProcessor"), \
             patch("backend.rag_system.VectorStore"), \
             patch("backend.rag_system.AIGenerator"), \
             patch("backend.rag_system.SessionManager"), \
             patch("backend.rag_system.ToolManager") as mock_tm, \
             patch("backend.rag_system.CourseSearchTool"), \
             patch("backend.rag_system.CourseOutlineTool"):

            from backend.rag_system import RAGSystem

            rag = RAGSystem(mock_config)

            assert rag.tool_manager is not None
            assert mock_tm.return_value.register_tool.call_count == 2


class TestRAGSystemQuery:
    """Tests for RAGSystem.query() method."""

    def test_query_calls_ai_generator(self, mock_rag_system, mock_ai_generator):
        """Test query processes through AI generator."""
        mock_rag_system.query("What is Python?", "session_1")

        mock_rag_system._mock_ai_generator.generate_response.assert_called_once()

    def test_query_returns_response_and_sources(self, mock_rag_system):
        """Test query returns tuple of response and sources."""
        mock_rag_system._mock_ai_generator.generate_response.return_value = "Test response"
        mock_rag_system._mock_tool_manager.get_last_sources.return_value = ["source1"]

        response, sources = mock_rag_system.query("What is Python?", "session_1")

        assert response == "Test response"
        assert sources == ["source1"]

    def test_query_without_session_id(self, mock_rag_system):
        """Test query works without session_id."""
        mock_rag_system.query("What is Python?")

        # Should still call AI generator
        mock_rag_system._mock_ai_generator.generate_response.assert_called()

    def test_query_updates_conversation_history(self, mock_rag_system):
        """Test query updates session conversation history."""
        mock_rag_system.query("What is Python?", "session_1")

        mock_rag_system._mock_session_manager.add_exchange.assert_called_once()

    def test_query_handles_ai_error(self, mock_rag_system):
        """Test query handles AI generator errors gracefully."""
        mock_rag_system._mock_ai_generator.generate_response.side_effect = Exception("API Error")

        response, sources = mock_rag_system.query("What is Python?", "session_1")

        assert "查询失败" in response
        assert sources == []

    def test_query_resets_sources_after_retrieval(self, mock_rag_system):
        """Test sources are reset after being retrieved."""
        mock_rag_system.query("What is Python?", "session_1")

        mock_rag_system._mock_tool_manager.reset_sources.assert_called_once()


class TestRAGSystemCourseAnalytics:
    """Tests for RAGSystem.get_course_analytics() method."""

    def test_get_course_analytics_returns_dict(self, mock_rag_system):
        """Test analytics returns expected dictionary structure."""
        mock_rag_system._mock_vector_store.get_course_count.return_value = 5
        mock_rag_system._mock_vector_store.get_existing_course_titles.return_value = ["Course A", "Course B"]

        analytics = mock_rag_system.get_course_analytics()

        assert "total_courses" in analytics
        assert "course_titles" in analytics
        assert analytics["total_courses"] == 5
        assert len(analytics["course_titles"]) == 2


class TestSessionManager:
    """Tests for SessionManager component."""

    def test_create_session_returns_session_id(self):
        """Test create_session returns a session ID."""
        from backend.session_manager import SessionManager

        sm = SessionManager()
        session_id = sm.create_session()

        assert session_id is not None
        assert isinstance(session_id, str)
        assert session_id.startswith("session_")

    def test_add_exchange_stores_messages(self):
        """Test add_exchange stores user and assistant messages."""
        from backend.session_manager import SessionManager

        sm = SessionManager()
        session_id = sm.create_session()

        sm.add_exchange(session_id, "Hello", "Hi there!")

        history = sm.get_conversation_history(session_id)
        assert "User: Hello" in history
        assert "Assistant: Hi there!" in history

    def test_get_conversation_history_nonexistent_session(self):
        """Test getting history for nonexistent session returns None."""
        from backend.session_manager import SessionManager

        sm = SessionManager()

        history = sm.get_conversation_history("nonexistent")

        assert history is None

    def test_clear_session_removes_messages(self):
        """Test clear_session removes session messages."""
        from backend.session_manager import SessionManager

        sm = SessionManager()
        session_id = sm.create_session()
        sm.add_exchange(session_id, "Hello", "Hi!")

        sm.clear_session(session_id)

        history = sm.get_conversation_history(session_id)
        assert history == ""

    def test_conversation_history_respects_max_history(self):
        """Test conversation history is limited by max_history."""
        from backend.session_manager import SessionManager

        sm = SessionManager(max_history=2)
        session_id = sm.create_session()

        # Add 4 exchanges (8 messages)
        for i in range(4):
            sm.add_exchange(session_id, f"Q{i}", f"A{i}")

        history = sm.get_conversation_history(session_id)

        # Should only have last 2 exchanges due to max_history limit
        assert "Q2" in history
        assert "Q3" in history
        assert "Q0" not in history


class TestCourseModels:
    """Tests for Pydantic course models."""

    def test_lesson_model(self):
        """Test Lesson model creation."""
        from backend.models import Lesson

        lesson = Lesson(lesson_number=1, title="Introduction", lesson_link="https://example.com")

        assert lesson.lesson_number == 1
        assert lesson.title == "Introduction"
        assert lesson.lesson_link == "https://example.com"

    def test_course_model(self):
        """Test Course model with lessons."""
        from backend.models import Course, Lesson

        course = Course(
            title="Python Basics",
            course_link="https://example.com/python",
            instructor="Dr. Smith",
            lessons=[
                Lesson(lesson_number=1, title="Intro"),
                Lesson(lesson_number=2, title="Variables")
            ]
        )

        assert course.title == "Python Basics"
        assert len(course.lessons) == 2

    def test_course_chunk_model(self):
        """Test CourseChunk model."""
        from backend.models import CourseChunk

        chunk = CourseChunk(
            content="Python is a programming language.",
            course_title="Python Basics",
            lesson_number=1,
            chunk_index=0
        )

        assert chunk.content == "Python is a programming language."
        assert chunk.course_title == "Python Basics"
