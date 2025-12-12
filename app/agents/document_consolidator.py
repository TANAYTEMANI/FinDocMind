"""Document Consolidator Agent - Consolidates data fields across all pages of a document."""

import time
from typing import List, Union
from app.agents.base import BaseAgent
from app.agents.models import (
    PageAnalysisResult,
    BatchedPageAnalysisResult,
    DocumentConsolidationResult
)
from app.core import log_info, log_error


class DocumentConsolidatorAgent(BaseAgent):
    """
    Consolidates data fields from all pages of a single document.
    
    Takes the individual page analysis results and creates a unified,
    consolidated set of fields that represent the entire document.
    """
    
    def __init__(self):
        system_prompt = """You are an expert at consolidating data fields from document analysis.

Your task is to take candidate fields extracted from individual pages of a document and create a refined, consolidated list that best represents the entire document.

🎯 YOUR MISSION:
- Take candidate fields from all pages of this document
- Merge similar fields and remove duplicates
- Create a clean, consolidated set for the whole document
- Ensure fields work well for comparing this document with others

⚖️ MANDATORY BALANCE RULE:
- Aim for 40-50% quantitative (numbers, metrics, amounts, percentages)
- Aim for 50-60% qualitative (names, categories, descriptions, identifiers)
- **NEVER create all numeric fields** - documents need context!
- **NEVER create all text fields** - documents need metrics!

📋 Consolidation Guidelines:
1. **MAINTAIN BALANCE**: Mix of BOTH quantitative AND qualitative fields
2. Merge similar or duplicate fields (e.g., "Revenue" and "Total Revenue" → "Revenue")
3. Prioritize fields that appear across multiple pages
4. Keep fields general enough to apply across documents but specific enough to be useful
5. Remove overly specific or document-unique fields
6. Standardize terminology (e.g., prefer "Net Income" over "Net Profit")
7. Maintain business/financial terminology standards
8. Aim for 5-15 final fields per document (quality over quantity)

✅ GOOD BALANCED DOCUMENT FIELDS (10 fields):
["Company Name", "Industry", "CEO", "Quarter", "Region", "Revenue", "Employee Count", "Growth Rate", "Net Income", "Market Share"]
✓ Good: 5 qualitative (identification) + 5 quantitative (measurement) = Perfect balance!

❌ BAD UNBALANCED FIELDS:
["Revenue", "Net Income", "Total Assets", "Liabilities", "Cash Flow", "EBITDA", "Profit Margin", "ROI", "Growth Rate", "Market Cap"]
✗ Wrong: ALL numbers! Cannot identify which company, when, where, or what industry!

Focus on creating fields that enable both IDENTIFICATION (who/what/when/where) and MEASUREMENT (how much)."""

        super().__init__(system_prompt)
    
    async def consolidate_fields(
        self,
        page_results: List[Union[PageAnalysisResult, BatchedPageAnalysisResult]],
        document_id: str,
        document_name: str,
        user_guidance: str = ""
    ) -> DocumentConsolidationResult:
        """
        Consolidate fields from all pages of a document.
        
        Args:
            page_results: List of analysis results from pages (can be mixed single/batched)
            document_id: Unique document identifier
            document_name: Document filename
            user_guidance: Optional user guidance on desired fields
            
        Returns:
            DocumentConsolidationResult with consolidated fields
        """
        processing_start = time.time()
        
        try:
            log_info(
                "Consolidating document fields",
                document_id=document_id,
                document_name=document_name,
                total_page_results=len(page_results)
            )
            
            # Filter relevant pages and collect all fields
            all_fields = []
            all_contexts = []
            source_pages = []
            
            for result in page_results:
                if isinstance(result, PageAnalysisResult):
                    if result.has_relevant_data and result.extracted_fields:
                        all_fields.extend(result.extracted_fields)
                        all_contexts.append(f"Page {result.page_number}: {result.context}")
                        source_pages.append(result.page_number)
                
                elif isinstance(result, BatchedPageAnalysisResult):
                    if result.has_relevant_data and result.consolidated_fields:
                        all_fields.extend(result.consolidated_fields)
                        for i, page_num in enumerate(result.batch_pages):
                            if i < len(result.page_contexts):
                                all_contexts.append(f"Pages {'-'.join(map(str, result.batch_pages))}: {result.page_contexts[i]}")
                        source_pages.extend(result.batch_pages)
            
            if not all_fields:
                log_info(
                    "No relevant fields found in document",
                    document_id=document_id,
                    document_name=document_name
                )
                return DocumentConsolidationResult(
                    document_id=document_id,
                    document_name=document_name,
                    consolidated_fields=[],
                    source_pages=[],
                    confidence=0.0,
                    processing_time=time.time() - processing_start
                )
            
            # Build user guidance section if provided
            guidance_text = ""
            if user_guidance:
                guidance_text = f"\n\nUSER GUIDANCE ON DESIRED FIELDS:\n{user_guidance}\n\nPlease prioritize fields that align with this guidance."
            
            # Create consolidation prompt
            prompt = f"""Document: {document_name} (ID: {document_id})

Page contexts:
{chr(10).join(all_contexts)}

Candidate fields from all pages ({len(all_fields)} total):
{all_fields}{guidance_text}

Consolidate these into a refined, BALANCED list:

🎯 REQUIREMENTS:
1. Aim for 5-15 high-quality fields total
2. **BALANCE**: 40-50% quantitative + 50-60% qualitative
3. Remove duplicates and merge similar fields
4. Prioritize fields useful for comparative analysis
5. Use standardized business/financial terminology
6. Make fields general enough to work across documents

⚖️ BALANCE CHECK (before finalizing):
- Count quantitative fields (numbers, metrics)
- Count qualitative fields (names, categories, dates)
- Verify ratio is roughly 40-50% quantitative, 50-60% qualitative
- If unbalanced, adjust to include more of the missing type

Provide:
1. consolidated_fields: The final BALANCED list
2. source_pages: Which pages contributed (list of page numbers)
3. confidence: How confident you are (0-1)
4. quantitative_count: Number of quantitative fields
5. qualitative_count: Number of qualitative fields

Headers must answer "WHO/WHAT is this?" (qualitative) AND "HOW MUCH?" (quantitative)!"""

            # Run the agent
            result = await self.agent.run(
                prompt,
                output_type=DocumentConsolidationResult,
                deps={
                    "document_id": document_id,
                    "document_name": document_name,
                    "total_pages": len(page_results)
                }
            )
            
            # Ensure required fields are set
            analysis = result.output
            analysis.document_id = document_id
            analysis.document_name = document_name
            analysis.processing_time = time.time() - processing_start
            
            # Set source pages if not provided
            if not analysis.source_pages:
                analysis.source_pages = list(set(source_pages))
            
            log_info(
                "Document consolidation complete",
                document_id=document_id,
                original_fields=len(all_fields),
                consolidated_fields=len(analysis.consolidated_fields),
                confidence=analysis.confidence,
                processing_time=analysis.processing_time,
                quantitative=analysis.quantitative_count,
                qualitative=analysis.qualitative_count
            )
            
            return analysis
            
        except Exception as e:
            log_error(
                "Failed to consolidate document fields",
                document_id=document_id,
                document_name=document_name,
                error=str(e)
            )
            
            # Return empty result on error
            return DocumentConsolidationResult(
                document_id=document_id,
                document_name=document_name,
                consolidated_fields=[],
                source_pages=[],
                confidence=0.0,
                processing_time=time.time() - processing_start
            )
