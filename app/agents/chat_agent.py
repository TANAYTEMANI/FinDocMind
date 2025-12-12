"""
Chat Agent for querying extraction grids.

Allows users to ask questions about their extracted data using natural language.
"""

from typing import List, Dict, Any, Optional
from pydantic_ai import Agent
from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.core import log_info, log_error, settings


class ChatResponse(BaseModel):
    """Response from chat agent."""
    answer: str
    confidence: float
    sources: List[str]
    requires_web_search: bool = False


class GridChatAgent(BaseAgent):
    """
    Agent for chatting about extraction grid data.
    
    Allows users to ask questions about their extracted documents
    and get intelligent responses based on the grid data.
    """
    
    def __init__(self):
        """Initialize the chat agent."""
        system_prompt = """You are an intelligent financial data analyst assistant.
        
You help users understand and analyze data from their extraction grids.
The extraction grid contains documents (rows) and fields (columns) with extracted values.

When answering questions:
1. Be precise and cite specific documents/values
2. Provide quantitative insights when possible
3. If data is insufficient, suggest what additional data would help
4. If the question cannot be answered from the grid, set requires_web_search=True

Always provide clear, professional responses."""

        super().__init__(
            agent_name="GridChatAgent",
            system_prompt=system_prompt,
            output_model=ChatResponse
        )
    
    async def chat(
        self,
        user_question: str,
        grid_data: Dict[str, Any],
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> ChatResponse:
        """
        Answer a user question about the extraction grid.
        
        Args:
            user_question: The user's question
            grid_data: The extraction grid data (fields, documents, cells)
            chat_history: Optional previous chat messages
            
        Returns:
            ChatResponse with answer and metadata
        """
        try:
            log_info(
                "Processing chat query",
                question=user_question[:100],
                documents_count=len(grid_data.get('documents', []))
            )
            
            # Build context from grid data
            context = self._build_grid_context(grid_data)
            
            # Build chat history context
            history_context = ""
            if chat_history:
                history_context = "\n\nPrevious conversation:\n"
                for msg in chat_history[-5:]:  # Last 5 messages
                    history_context += f"{msg['role']}: {msg['content']}\n"
            
            # Create the full prompt
            prompt = f"""Extraction Grid Data:
{context}

{history_context}

User Question: {user_question}

Please analyze the data and provide a helpful answer. If the data is insufficient to answer the question, set requires_web_search to true."""

            result = await self.run_agent(prompt)
            
            log_info(
                "Chat query processed",
                confidence=result.confidence,
                requires_search=result.requires_web_search
            )
            
            return result
            
        except Exception as e:
            log_error("Chat query failed", error=str(e))
            return ChatResponse(
                answer=f"I apologize, but I encountered an error processing your question: {str(e)}",
                confidence=0.0,
                sources=[],
                requires_web_search=False
            )
    
    def _build_grid_context(self, grid_data: Dict[str, Any]) -> str:
        """Build a text context from grid data."""
        context_parts = []
        
        # Add fields
        fields = grid_data.get('fields', [])
        context_parts.append(f"Available Fields: {', '.join(fields)}")
        
        # Add document summaries
        documents = grid_data.get('documents', [])
        cells = grid_data.get('cells', {})
        
        context_parts.append(f"\nTotal Documents: {len(documents)}")
        context_parts.append("\nDocument Data:")
        
        # Limit to first 10 documents for context
        for i, doc in enumerate(documents[:10]):
            doc_id = doc['id']
            doc_name = doc['name']
            
            doc_data = []
            for field in fields[:15]:  # Limit fields too
                cell_value = cells.get(doc_id, {}).get(field, {})
                if isinstance(cell_value, dict):
                    value = cell_value.get('extracted_value', 'N/A')
                else:
                    value = cell_value
                    
                doc_data.append(f"{field}: {value}")
            
            context_parts.append(f"\n{i+1}. {doc_name}")
            context_parts.append("   " + " | ".join(doc_data[:8]))
        
        if len(documents) > 10:
            context_parts.append(f"\n... and {len(documents) - 10} more documents")
        
        return "\n".join(context_parts)
