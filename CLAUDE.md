# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Course Materials RAG (Retrieval-Augmented Generation) System** - a full-stack web application that enables users to query course documents and receive AI-powered, context-aware responses using semantic search.

## Dependency Management

**IMPORTANT: Always use `uv` for all Python package management and execution.**
- Do NOT use pip, conda, or other package managers
- Use `uv sync` to install, `uv add` to add packages, `uv run` to execute

## Development Commands

### Running the Application
```bash
# Start the server from project root (NOT from backend directory)
uv run uvicorn backend.app:app --reload --port 8001

# Or use the shell script
./run.sh
```

### Environment Setup
```bash
# Install dependencies
uv sync

# Add new dependencies (use uv instead of pip)
uv add package_name

# Environment variables required in .env file:
ANTHROPIC_API_KEY=your_api_key_here
```

### Python Execution
Always use `uv` for running Python files and commands:
```bash
uv run python script.py
```

### Code Quality Tools
```bash
# Install dev dependencies
uv sync --group dev

# Format and lint
./scripts/format.sh    # Modifies files
./scripts/lint.sh      # Read-only checks
```

### Network Notes
If Hugging Face models fail to download (common in China), set the mirror:
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

## Architecture Overview

### Core Flow
```
User Query → FastAPI (/api/query) → RAGSystem → AIGenerator (MiniMax)
                                               ↓
                                     ToolManager (search_course_content)
                                               ↓
                                       VectorStore (ChromaDB)
                                               ↓
                                     Search Results → AI → Response
```

### Key Components

**RAGSystem (backend/rag_system.py)**: Main orchestrator coordinating all components
- Initializes document processing, vector storage, AI generation, and search tools
- Handles query processing with tool-based search

**VectorStore (backend/vector_store.py)**: ChromaDB with dual collections
- `course_catalog`: Course metadata (title, instructor, lessons) for name resolution
- `course_content`: Text chunks (800 chars) for semantic search
- Supports filtered search by course name and lesson number

**AIGenerator (backend/ai_generator.py)**: AI API integration
- Uses MiniMax-M2.7 via `https://api.minimaxi.com/anthropic`
- Supports tool calling for search functionality
- Handles `ThinkingBlock` responses from MiniMax

**Search Tools (backend/search_tools.py)**
- CourseSearchTool: Semantic search with course name matching
- ToolManager: Manages tool registration and execution

**DocumentProcessor (backend/document_processor.py)**
- Parses course documents (Course Title, Course Link, Course Instructor headers)
- Chunks text by sentences with 100 char overlap
- Extracts lessons marked as "Lesson N: Title"

### Data Model
- Documents stored in `docs/` as TXT files with format:
  ```
  Course Title: [title]
  Course Link: [url]
  Course Instructor: [name]

  Lesson 1: [title]
  Lesson Link: [url]

  [Content...]

  Lesson 2: [title]
  [Content...]
  ```

### Key Configuration (backend/config.py)
- Chunk size: 800 characters with 100 character overlap
- Embedding model: all-MiniLM-L6-v2 (SentenceTransformers)
- Max search results: 5 per query
- Conversation history: 2 message pairs

## Development Notes

- System loads documents from `docs/` on startup automatically
- ChromaDB data persists in `backend/chroma_db/`
- FastAPI mounts both API (`/api/*`) and static frontend (`/`)
- CORS is enabled for all origins (development configuration)
- Frontend is vanilla JS with marked.js for Markdown rendering
