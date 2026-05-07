"""
API endpoint tests for the RAG system.
Tests FastAPI endpoints for proper request/response handling.
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from fastapi import FastAPI, HTTPException
from typing import List, Any, Optional


# Create a minimal app for testing without startup events
def create_test_app(mock_rag_system):
    """Create a test FastAPI app with mocked RAG system."""
    from backend.app import QueryRequest, QueryResponse, CourseStats

    test_app = FastAPI()

    @test_app.post("/api/query", response_model=QueryResponse)
    async def query_documents(request: QueryRequest):
        try:
            session_id = request.session_id
            if not session_id:
                session_id = mock_rag_system.session_manager.create_session()

            answer, sources = mock_rag_system.query(request.query, session_id)

            return QueryResponse(
                answer=answer,
                sources=sources,
                session_id=session_id
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @test_app.get("/api/courses", response_model=CourseStats)
    async def get_course_stats():
        try:
            analytics = mock_rag_system.get_course_analytics()
            return CourseStats(
                total_courses=analytics["total_courses"],
                course_titles=analytics["course_titles"]
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @test_app.delete("/api/session/{session_id}")
    async def clear_session(session_id: str):
        mock_rag_system.session_manager.clear_session(session_id)
        return {"status": "cleared"}

    return test_app


class TestQueryEndpoint:
    """Tests for /api/query endpoint."""

    def test_query_endpoint_success(self, mock_rag_system):
        """Test successful query processing."""
        mock_rag_system.query.return_value = (
            "Python is a high-level programming language.",
            ["source1", "source2"]
        )

        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.post(
            "/api/query",
            json={"query": "What is Python?", "session_id": "test_session"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "sources" in data
        assert "session_id" in data
        assert data["answer"] == "Python is a high-level programming language."

    def test_query_endpoint_without_session_id(self, mock_rag_system):
        """Test query without session_id creates new session."""
        mock_rag_system.query.return_value = ("Test answer", [])
        mock_rag_system.session_manager.create_session.return_value = "new_session_123"

        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.post(
            "/api/query",
            json={"query": "What is Python?"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == "new_session_123"

    def test_query_endpoint_empty_query(self, mock_rag_system):
        """Test query with empty query string."""
        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.post(
            "/api/query",
            json={"query": ""}
        )

        # Should still process, RAG system handles empty queries
        assert response.status_code == 200

    def test_query_endpoint_rag_system_error(self, mock_rag_system):
        """Test query handles RAG system errors."""
        mock_rag_system.query.side_effect = Exception("RAG system failure")

        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.post(
            "/api/query",
            json={"query": "What is Python?"}
        )

        assert response.status_code == 500
        assert "RAG system failure" in response.json()["detail"]


class TestCoursesEndpoint:
    """Tests for /api/courses endpoint."""

    def test_courses_endpoint_success(self, mock_rag_system):
        """Test successful course statistics retrieval."""
        mock_rag_system.get_course_analytics.return_value = {
            "total_courses": 3,
            "course_titles": [
                "Python Programming Basics",
                "Advanced Machine Learning",
                "Data Structures"
            ]
        }

        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.get("/api/courses")

        assert response.status_code == 200
        data = response.json()
        assert data["total_courses"] == 3
        assert len(data["course_titles"]) == 3
        assert "Python Programming Basics" in data["course_titles"]

    def test_courses_endpoint_empty(self, mock_rag_system):
        """Test course stats when no courses loaded."""
        mock_rag_system.get_course_analytics.return_value = {
            "total_courses": 0,
            "course_titles": []
        }

        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.get("/api/courses")

        assert response.status_code == 200
        data = response.json()
        assert data["total_courses"] == 0
        assert data["course_titles"] == []

    def test_courses_endpoint_error(self, mock_rag_system):
        """Test courses endpoint handles errors."""
        mock_rag_system.get_course_analytics.side_effect = Exception("Analytics error")

        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.get("/api/courses")

        assert response.status_code == 500
        assert "Analytics error" in response.json()["detail"]


class TestSessionEndpoint:
    """Tests for /api/session/{session_id} endpoint."""

    def test_clear_session_success(self, mock_rag_system):
        """Test successful session clearing."""
        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.delete("/api/session/test_session_123")

        assert response.status_code == 200
        assert response.json()["status"] == "cleared"
        mock_rag_system.session_manager.clear_session.assert_called_once_with("test_session_123")

    def test_clear_nonexistent_session(self, mock_rag_system):
        """Test clearing a session that doesn't exist."""
        app = create_test_app(mock_rag_system)
        client = TestClient(app)

        response = client.delete("/api/session/nonexistent")

        # Should not raise error, just clear
        assert response.status_code == 200
        assert response.json()["status"] == "cleared"


class TestAPIRequestValidation:
    """Tests for API request validation."""

    def test_query_missing_query_field(self, mock_rag_system):
        """Test query request without query field."""
        from backend.app import QueryRequest

        test_app = FastAPI()

        @test_app.post("/api/query", response_model=QueryResponse)
        async def query_documents(request: QueryRequest):
            return QueryResponse(answer="", sources=[], session_id="")

        client = TestClient(test_app)

        response = client.post(
            "/api/query",
            json={"session_id": "test"}
        )

        assert response.status_code == 422  # Validation error

    def test_query_invalid_session_id_type(self, mock_rag_system):
        """Test query request with invalid session_id type."""
        from backend.app import QueryRequest

        test_app = FastAPI()

        @test_app.post("/api/query", response_model=QueryResponse)
        async def query_documents(request: QueryRequest):
            return QueryResponse(answer="", sources=[], session_id="")

        client = TestClient(test_app)

        response = client.post(
            "/api/query",
            json={"query": "What is Python?", "session_id": 123}
        )

        assert response.status_code == 422  # Validation error
