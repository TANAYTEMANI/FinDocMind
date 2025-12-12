"""Simple test to verify agents work correctly."""

import pytest
from app.agents import PageAnalyzerAgent, DocumentConsolidatorAgent, MultiDocOrchestratorAgent
from app.agents.models import PageAnalysisResult, DocumentConsolidationResult


@pytest.mark.asyncio
async def test_page_analyzer_basic():
    """Test page analyzer with sample content."""
    agent = PageAnalyzerAgent()
    
    sample_content = """
    Company: TechCorp Inc.
    CEO: Jane Smith
    Q4 2023 Financial Results
    Revenue: $10.5M
    Net Income: $2.3M
    Employees: 150
    """
    
    result = await agent.analyze_page(
        page_number=1,
        page_content=sample_content,
        document_name="test_report.pdf"
    )
    
    assert isinstance(result, PageAnalysisResult)
    assert result.page_number == 1
    assert len(result.extracted_fields) > 0
    assert result.confidence > 0


@pytest.mark.asyncio
async def test_document_consolidator():
    """Test document consolidator with mock page results."""
    agent = DocumentConsolidatorAgent()
    
    # Mock page results
    page_results = [
        PageAnalysisResult(
            page_number=1,
            context="Title page with company info",
            extracted_fields=["Company Name", "CEO", "Industry"],
            has_relevant_data=True,
            confidence=0.9
        ),
        PageAnalysisResult(
            page_number=2,
            context="Financial data",
            extracted_fields=["Revenue", "Net Income", "Company Name"],
            has_relevant_data=True,
            confidence=0.85
        )
    ]
    
    result = await agent.consolidate_fields(
        page_results=page_results,
        document_id="doc1",
        document_name="test.pdf"
    )
    
    assert isinstance(result, DocumentConsolidationResult)
    assert result.document_id == "doc1"
    assert len(result.consolidated_fields) > 0
    # Should have removed duplicate "Company Name"
    assert result.consolidated_fields.count("Company Name") <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
