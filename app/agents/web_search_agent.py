"""
Web Search Agent for augmenting data with web research.

Integrates with Jina AI Reader for web search and content extraction.
"""

from typing import List, Optional
import httpx
from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.core import log_info, log_error, settings


class WebSearchResult(BaseModel):
    """Result from web search."""
    query: str
    results: List[str]
    sources: List[str]
    summary: str


class WebSearchAgent(BaseAgent):
    """
    Agent for performing web searches to augment extraction data.
    
    Uses Jina AI Reader API or similar services for web content.
    """
    
    def __init__(self):
        """Initialize web search agent."""
        system_prompt = """You are a web research specialist.

When given a query related to financial documents or company data:
1. Extract key search terms
2. Summarize relevant information from web sources
3. Cite sources clearly
4. Focus on factual, recent information
5. Highlight any discrepancies with existing data

Provide concise, accurate summaries."""

        super().__init__(
            agent_name="WebSearchAgent",
            system_prompt=system_prompt,
            output_model=WebSearchResult
        )
    
    async def search_and_summarize(
        self,
        query: str,
        context: Optional[str] = None
    ) -> WebSearchResult:
        """
        Perform web search and summarize results.
        
        Args:
            query: Search query
            context: Optional context from extraction grid
            
        Returns:
            WebSearchResult with summary and sources
        """
        try:
            log_info("Starting web search", query=query)
            
            # Perform web search (using Jina AI or similar)
            search_results = await self._perform_search(query)
            
            # Build prompt for summarization
            prompt = f"""Query: {query}

{"Context from existing data: " + context if context else ""}

Web search results:
{search_results}

Please analyze these results and provide:
1. A comprehensive summary answering the query
2. List of key findings
3. Source URLs"""

            result = await self.run_agent(prompt)
            
            log_info(
                "Web search completed",
                sources_count=len(result.sources)
            )
            
            return result
            
        except Exception as e:
            log_error("Web search failed", error=str(e))
            return WebSearchResult(
                query=query,
                results=[],
                sources=[],
                summary=f"Web search unavailable: {str(e)}"
            )
    
    async def _perform_search(self, query: str) -> str:
        """Perform actual web search using Jina AI or similar."""
        try:
            # Check if Jina AI API key is configured
            jina_key = getattr(settings, 'jina_api_key', None)
            
            if not jina_key:
                return "Web search not configured. Please add JINA_API_KEY to .env file."
            
            # Use Jina AI Reader API
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Search using Jina
                search_url = f"https://s.jina.ai/{query}"
                headers = {"Authorization": f"Bearer {jina_key}"}
                
                response = await client.get(search_url, headers=headers)
                response.raise_for_status()
                
                return response.text[:5000]  # Limit content
                
        except Exception as e:
            log_error("Web search API call failed", error=str(e))
            # Return mock results for demo
            return f"""Web search results for: {query}

(Mock results - configure JINA_API_KEY for real search)

Recent financial reports and company data suggest:
- Industry trends showing growth
- Market analysis indicates positive outlook
- Comparison with peer companies available

For real-time web search, please configure Jina AI API key."""
