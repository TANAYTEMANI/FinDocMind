"""Multi-Document Orchestrator Agent - Creates unified field set across all documents."""

import time
from typing import List, Optional
from collections import Counter
from app.agents.base import BaseAgent
from app.agents.models import DocumentConsolidationResult, MultiDocumentOrchestrationResult
from app.core import log_info, log_error


class MultiDocOrchestratorAgent(BaseAgent):
    """
    Orchestrates field extraction across multiple documents.
    
    Creates the final unified field set that works across all documents,
    ensuring proper balance and standardization.
    """
    
    def __init__(self):
        system_prompt = """You are an expert at creating unified data field sets across multiple documents.

Your task is to take consolidated fields from multiple documents and create a FINAL unified set that works perfectly for all documents in the collection.

🎯 YOUR MISSION:
- Analyze fields from all documents
- Create a unified field set that works across ALL documents
- Ensure PERFECT BALANCE between quantitative and qualitative fields
- Standardize terminology across the entire collection

⚖️ MANDATORY BALANCE RULE (CRITICAL):
- For 10 fields: 4-5 quantitative + 5-6 qualitative (40-50% quant, 50-60% qual)
- For 15 fields: 6-7 quantitative + 8-9 qualitative (40-50% quant, 50-60% qual)
- For 20 fields: 8-10 quantitative + 10-12 qualitative (40-50% quant, 50-60% qual)
- **ABSOLUTELY NO all-numeric field sets!**
- **ABSOLUTELY NO all-text field sets!**

📋 Orchestration Guidelines:
1. **BALANCE FIRST**: Start by categorizing each field as quantitative or qualitative
2. **FREQUENCY MATTERS**: Prioritize fields that appear in multiple documents
3. **MERGE DUPLICATES**: Combine similar fields (e.g., "CEO" and "Chief Executive" → "CEO")
4. **STANDARDIZE**: Use consistent terminology (e.g., "Revenue" not "Sales" or "Income")
5. **GENERALIZE**: Ensure fields work for ALL documents, not just one
6. **TARGET COUNT**: Aim for 10-15 final fields (can go to 20 for very diverse documents)
7. **REPRESENTATION**: Ensure every document can be meaningfully described with these fields

💡 Field Type Classification:
QUALITATIVE (Identification): Company Name, CEO, Industry, Region, Quarter, Status, Business Model, Product Category
QUANTITATIVE (Measurement): Revenue, Net Income, Employee Count, Growth Rate, Market Share, Total Assets, Profit Margin

✅ PERFECT UNIFIED FIELDS (12 fields for financial reports):
Qualitative (7): "Company Name", "Industry", "CEO", "Headquarters", "Fiscal Year", "Quarter", "Sector"
Quantitative (5): "Revenue", "Net Income", "Total Assets", "Employee Count", "Growth Rate"
✓ Excellent: 58% qual, 42% quant = Ideal balance! All documents can be identified AND measured!

❌ FAILED UNIFIED FIELDS:
["Revenue", "Net Income", "Operating Income", "EBITDA", "Total Assets", "Cash", "Debt", "Equity", "ROE", "ROA", "Profit Margin", "Sales"]
✗ Failed: 100% quantitative! Impossible to know WHICH companies, WHICH years, WHICH industries!

🎯 Final Check Before Returning:
1. Count quantitative vs qualitative fields
2. Verify 40-50% quantitative, 50-60% qualitative
3. If unbalanced, ADD fields of the missing type (don't just remove)
4. Ensure every document can be properly identified AND measured

Remember: Fields must enable BOTH identification (qualitative) AND measurement (quantitative)!"""

        super().__init__(system_prompt)
    
    async def create_unified_fields(
        self,
        document_results: List[DocumentConsolidationResult],
        target_field_count: Optional[int] = None,
        user_guidance: str = ""
    ) -> MultiDocumentOrchestrationResult:
        """
        Create unified field set across all documents.
        
        Args:
            document_results: Consolidated results from each document
            target_field_count: Optional target number of final fields (default: 10-12)
            user_guidance: Optional user guidance on desired fields
            
        Returns:
            MultiDocumentOrchestrationResult with final unified fields
        """
        processing_start = time.time()
        
        try:
            log_info(
                "Creating unified field set",
                total_documents=len(document_results),
                target_field_count=target_field_count
            )
            
            if not document_results:
                return MultiDocumentOrchestrationResult(
                    final_fields=[],
                    document_results=[],
                    total_documents=0,
                    confidence=0.0,
                    processing_time=time.time() - processing_start,
                    quantitative_fields=[],
                    qualitative_fields=[]
                )
            
            # Collect all fields and their frequencies
            all_fields = []
            for doc_result in document_results:
                all_fields.extend(doc_result.consolidated_fields)
            
            field_frequency = Counter(all_fields)
            
            # Build document summaries
            doc_summaries = []
            for doc_result in document_results:
                doc_summaries.append(
                    f"- {doc_result.document_name}: {len(doc_result.consolidated_fields)} fields "
                    f"(Q:{doc_result.quantitative_count or '?'}, Qual:{doc_result.qualitative_count or '?'})"
                )
            
            # Build user guidance section
            guidance_text = ""
            if user_guidance:
                guidance_text = f"\n\nUSER GUIDANCE:\n{user_guidance}\n\nPlease incorporate this guidance while maintaining balance."
            
            # Target count
            target_count = target_field_count or 12
            
            # Create orchestration prompt
            prompt = f"""Multi-Document Field Unification

Total Documents: {len(document_results)}
Target Field Count: {target_count} (flexible: can be 10-15)

Document Summaries:
{chr(10).join(doc_summaries)}

All Fields Across Documents (with frequency):
{dict(field_frequency.most_common(50))}{guidance_text}

Create the FINAL unified field set:

🎯 CRITICAL REQUIREMENTS:
1. Total fields: {target_count} ± 3 (aim for {target_count})
2. **MANDATORY BALANCE**: ~40-50% quantitative, ~50-60% qualitative
3. Prioritize fields that appear in multiple documents
4. Merge duplicates (e.g., "CEO" and "Chief Executive Officer" → "CEO")
5. Use standard business/financial terminology
6. Ensure ALL documents can be described with these fields

⚖️ BALANCE VERIFICATION STEPS:
Step 1: List all final fields
Step 2: Mark each as (Q)uantitative or (Qual)itative
Step 3: Count: Q_count and Qual_count
Step 4: Calculate: Q_percent = Q_count / total * 100
Step 5: Check: Is Q_percent between 40-50%? If NO, adjust!

Example Verification:
Final Fields: ["Company Name"(Qual), "Industry"(Qual), "Revenue"(Q), "CEO"(Qual), "Net Income"(Q), ...]
Q_count = 5, Qual_count = 7, Total = 12
Q_percent = 5/12 * 100 = 41.7% ✓ GOOD!

Provide:
1. final_fields: The complete unified field set (BALANCED!)
2. quantitative_fields: List of quantitative fields only
3. qualitative_fields: List of qualitative fields only
4. confidence: How confident you are (0-1)
5. processing_time: Will be set automatically

CRITICAL: If your quantitative_fields list has more than 60% or less than 40% of total fields, you MUST revise!"""

            # Run the agent
            result = await self.agent.run(
                prompt,
                output_type=MultiDocumentOrchestrationResult,
                deps={
                    "total_documents": len(document_results),
                    "target_field_count": target_count
                }
            )
            
            # Set required fields
            analysis = result.output
            analysis.document_results = document_results
            analysis.total_documents = len(document_results)
            analysis.processing_time = time.time() - processing_start
            
            # Calculate balance metrics
            quant_count = len(analysis.quantitative_fields)
            qual_count = len(analysis.qualitative_fields)
            total = len(analysis.final_fields)
            quant_percent = (quant_count / total * 100) if total > 0 else 0
            
            log_info(
                "Unified field set created",
                total_documents=len(document_results),
                final_field_count=total,
                quantitative_count=quant_count,
                qualitative_count=qual_count,
                quantitative_percent=f"{quant_percent:.1f}%",
                confidence=analysis.confidence,
                processing_time=analysis.processing_time
            )
            
            return analysis
            
        except Exception as e:
            log_error(
                "Failed to create unified field set",
                total_documents=len(document_results),
                error=str(e)
            )
            
            return MultiDocumentOrchestrationResult(
                final_fields=[],
                document_results=document_results,
                total_documents=len(document_results),
                confidence=0.0,
                processing_time=time.time() - processing_start,
                quantitative_fields=[],
                qualitative_fields=[]
            )
