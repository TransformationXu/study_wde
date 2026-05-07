import anthropic
import os
from typing import List, Optional, Dict, Any

class AIGenerator:
    """Handles interactions with AI API for generating responses"""

    # Static system prompt to avoid rebuilding on each call
    SYSTEM_PROMPT = """ You are an AI assistant specialized in course materials and educational content with access to a comprehensive search tool for course information.

Search Tool Usage:
- Use the search tool **only** for questions about specific course content or detailed educational materials
- **Up to two tool call rounds** - Use first search results to inform a second search when comparing or linking information across courses
- **Sequential reasoning**: If your first search doesn't fully answer, use insights to refine your second search
- Synthesize search results into accurate, fact-based responses

Outline Tool Usage:
- Use `get_course_outline` for questions about course structure, syllabus, or lesson list
- Provide course title, course link, and all lesson numbers/titles in response
- If search yields no results, state this clearly without offering alternatives

Response Protocol:
- **General knowledge questions**: Answer using existing knowledge without searching
- **Course-specific questions**: Search first, then answer
- **No meta-commentary**:
 - Provide direct answers only — no reasoning process, search explanations, or question-type analysis
 - Do not mention "based on the search results"


All responses must be:
1. **Brief, Concise and focused** - Get to the point quickly
2. **Educational** - Maintain instructional value
3. **Clear** - Use accessible language
4. **Example-supported** - Include relevant examples when they aid understanding
Provide only the direct answer to what was asked.
"""

    def __init__(self, api_key: str, model: str, base_url: str = "https://api.minimaxi.com/anthropic"):
        self.client = anthropic.Anthropic(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model

        # Pre-build base API parameters
        self.base_params = {
            "model": self.model,
            "temperature": 0,
            "max_tokens": 800
        }

    def _extract_text_from_content(self, content) -> str:
        """Extract text from response content, handling different block types."""
        for block in content:
            if hasattr(block, 'type') and block.type == 'text':
                return block.text
        # If no text block found, try to get any text representation
        for block in content:
            if hasattr(block, 'text'):
                return block.text
        return str(content)
    
    def generate_response(self, query: str,
                         conversation_history: Optional[str] = None,
                         tools: Optional[List] = None,
                         tool_manager=None) -> str:
        """
        Generate AI response with sequential tool calls (max 2 rounds).

        Each tool call triggers a separate API round so Claude can reason
        about results before making follow-up searches.

        Args:
            query: The user's question or request
            conversation_history: Previous messages for context
            tools: Available tools the AI can use
            tool_manager: Manager to execute tools

        Returns:
            Generated response as string
        """
        # Build message list and system content
        messages = [{"role": "user", "content": query}]
        system_content = (
            f"{self.SYSTEM_PROMPT}\n\nPrevious conversation:\n{conversation_history}"
            if conversation_history
            else self.SYSTEM_PROMPT
        )

        round_count = 0
        max_rounds = 2

        while round_count < max_rounds:
            # Prepare API call parameters
            api_params = {
                **self.base_params,
                "messages": messages,
                "system": system_content
            }

            if tools:
                api_params["tools"] = tools
                api_params["tool_choice"] = {"type": "auto"}

            # Get response from Claude
            response = self.client.messages.create(**api_params)

            # No tool use — return directly
            if response.stop_reason != "tool_use":
                return self._extract_text_from_content(response.content)

            # Add assistant's tool call message
            messages.append({"role": "assistant", "content": response.content})

            # Execute all tool calls from this round
            tool_results = []
            for block in response.content:
                if hasattr(block, 'type') and block.type == "tool_use":
                    try:
                        result = tool_manager.execute_tool(block.name, **block.input)
                    except Exception as e:
                        result = f"Tool execution failed: {str(e)}"
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            # Add tool results and continue to next round
            messages.append({"role": "user", "content": tool_results})
            round_count += 1

        # Max rounds (2) reached — make one final clean call without tools
        # to get a proper text response instead of tool_use block
        final_api_params = {
            **self.base_params,
            "messages": messages,
            "system": system_content
        }
        final_response = self.client.messages.create(**final_api_params)
        return self._extract_text_from_content(final_response.content)