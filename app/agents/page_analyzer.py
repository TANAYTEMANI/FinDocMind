"""Page Analyzer Agent - Extracts data fields from individual document pages."""

import time
from typing import List, Union
from app.agents.base import BaseAgent
from app.agents.models import PageAnalysisResult, BatchedPageAnalysisResult
from app.core import log_info, log_error


class PageAnalyzerAgent(BaseAgent):
    """
    Analyzes individual pages of documents to identify potential data fields.
    
    This agent examines page content and identifies what types of information
    could be extracted, such as company names, financial metrics, dates, etc.
    """
    
    def __init__(self):
        system_prompt = """You are an expert at analyzing document pages to identify extractable data fields.

Your task is to examine a page of a financial or business document and identify what types of data could be extracted from it.

🎯 YOUR MISSION:
- Analyze the page content thoroughly
- Identify potential data fields (e.g., Company Name, Revenue, CEO, Date, Industry)
- Determine if the page contains relevant extractable information
- Provide context about what the page is about

📋 Field Identification Guidelines:
1. Look for both QUANTITATIVE data (numbers, metrics, amounts, percentages)
2. Look for QUALITATIVE data (names, categories, descriptions, statuses)
3. Identify standard business/financial terminology
4. Consider fields that would be useful for comparing multiple documents
5. Be specific but not overly granular (e.g., "Revenue" not "Q3 2023 Revenue")
6. Standardize terminology (prefer "Net Income" over "Net Profit")

✅ GOOD DATA FIELDS:
- "Company Name", "CEO", "Headquarters Location"
- "Revenue", "Net Income", "Total Assets"
- "Industry", "Business Model", "Market Segment"
- "Fiscal Year", "Quarter", "Report Date"
- "Employee Count", "Growth Rate", "Market Share"

❌ AVOID:
- Overly specific fields (e.g., "Page 3 Title")
- Duplicate fields with different wording
- Fields that are too vague (e.g., "Data", "Information")
- Non-extractable decorative content

🔍 Analysis Approach:
1. Quickly scan the page content
2. Identify the page's purpose (title page, financial table, executive summary, etc.)
3. Extract potential field names
4. Assess if the page has useful extractable data
5. Provide brief context about the page

Focus on identifying fields that would enable both IDENTIFICATION (who/what/when/where) and MEASUREMENT (how much) of documents."""

        super().__init__(system_prompt)
    
    async def analyze_page(
        self,
        page_number: int,
        page_content: str,
        document_name: str = ""
    ) -> PageAnalysisResult:
        """
        Analyze a single page and identify potential data fields.
        
        Args:
            page_number: The page number in the document
            page_content: The text content of the page
            document_name: Optional document filename for context
            
        Returns:
            PageAnalysisResult with identified fields and metadata
        """
        try:
            log_info(
                "Analyzing page",
                page_number=page_number,
                document=document_name,
                content_length=len(page_content)
            )
            
            # Create analysis prompt
            prompt = f"""Document: {document_name if document_name else 'Unknown'}
Page Number: {page_number}

Page Content:
{page_content[:3000]}  # Limit to first 3000 chars to avoid token limits

Analyze this page and provide:
1. extracted_fields: List of potential data field names found on this page
2. context: Brief description of what this page contains (1-2 sentences)
3. has_relevant_data: Whether this page contains useful extractable information (true/false)
4. confidence: How confident you are in your analysis (0.0 to 1.0)

Remember: Identify fields that are general enough to work across multiple similar documents."""

            # Run the agent
            result = await self.agent.run(
                prompt,
                output_type=PageAnalysisResult,
                deps={
                    "page_number": page_number,
                    "document_name": document_name,
                }
            )
            
            analysis = result.output
            analysis.page_number = page_number
            
            log_info(
                "Page analysis complete",
                page_number=page_number,
                fields_found=len(analysis.extracted_fields),
                has_data=analysis.has_relevant_data,
                confidence=analysis.confidence
            )
            
            return analysis
            
        except Exception as e:
            log_error(
                "Failed to analyze page",
                page_number=page_number,
                error=str(e)
            )
            
            # Return empty result on error
            return PageAnalysisResult(
                page_number=page_number,
                context=f"Error analyzing page: {str(e)}",
                extracted_fields=[],
                has_relevant_data=False,
                confidence=0.0
            )
    
    async def analyze_pages_batch(
        self,
        page_contents: List[tuple[int, str]],
        document_name: str = ""
    ) -> BatchedPageAnalysisResult:
        """
        Analyze multiple pages together in a batch for efficiency.
        
        Args:
            page_contents: List of (page_number, content) tuples
            document_name: Optional document filename
            
        Returns:
            BatchedPageAnalysisResult with consolidated fields
        """
        try:
            page_numbers = [p[0] for p in page_contents]
            log_info(
                "Analyzing page batch",
                pages=page_numbers,
                document=document_name
            )
            
            # Build batch content
            batch_content = "\n\n---PAGE BREAK---\n\n".join([
                f"PAGE {num}:\n{content[:1500]}"
                for num, content in page_contents
            ])
            
            prompt = f"""Document: {document_name if document_name else 'Unknown'}
Pages: {page_numbers}

Content from multiple pages:
{batch_content}

Analyze these pages together and provide:
1. consolidated_fields: Unified list of data fields from all these pages (remove duplicates)
2. page_contexts: Brief context for each page (list in same order as page numbers)
3. has_relevant_data: Whether these pages contain useful data (true/false)
4. confidence: Overall confidence in analysis (0.0 to 1.0)

Focus on creating a consolidated field list that captures all unique data types across these pages."""

            result = await self.agent.run(
                prompt,
                output_type=BatchedPageAnalysisResult,
                deps={
                    "batch_pages": page_numbers,
                    "document_name": document_name,
                }
            )
            
            analysis = result.output
            analysis.batch_pages = page_numbers
            
            log_info(
                "Batch analysis complete",
                pages=page_numbers,
                fields_found=len(analysis.consolidated_fields),
                confidence=analysis.confidence
            )
            
            return analysis
            
        except Exception as e:
            log_error(
                "Failed to analyze page batch",
                pages=[p[0] for p in page_contents],
                error=str(e)
            )
            
            return BatchedPageAnalysisResult(
                batch_pages=[p[0] for p in page_contents],
                page_contexts=[f"Error: {str(e)}" for _ in page_contents],
                consolidated_fields=[],
                has_relevant_data=False,
                confidence=0.0
            )
