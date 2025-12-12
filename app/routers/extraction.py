"""
Extraction Router - Handle field extraction from documents
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.services.extraction_engine import ExtractionEngine
from app.core import log_info, log_error

router = APIRouter()


class ExtractionRequest(BaseModel):
    """Request model for extraction."""
    files: List[Dict[str, str]]  # List of file metadata from upload
    auto_generate: bool = True
    custom_fields: Optional[List[str]] = None
    target_field_count: int = 12
    user_guidance: Optional[str] = None
    enable_web_search: bool = False


@router.post("/extract")
async def extract_fields(request: ExtractionRequest):
    """
    Extract fields from uploaded documents using AI agents.
    
    This endpoint processes documents and returns an extraction grid.
    """
    try:
        log_info(
            "Starting extraction",
            files_count=len(request.files),
            auto_generate=request.auto_generate
        )
        
        # Initialize extraction engine
        engine = ExtractionEngine()
        
        # Prepare document list
        documents = [
            {
                "id": f["id"],
                "name": f["name"],
                "file_path": f["file_path"]
            }
            for f in request.files
        ]
        
        # Perform extraction
        if request.auto_generate:
            result = await engine.generate_fields_auto(
                documents=documents,
                target_field_count=request.target_field_count,
                user_guidance=request.user_guidance
            )
        else:
            if not request.custom_fields:
                raise HTTPException(
                    status_code=400,
                    detail="custom_fields required when auto_generate is False"
                )
            result = await engine.generate_fields_manual(
                documents=documents,
                custom_fields=request.custom_fields
            )
        
        log_info(
            "Extraction completed",
            fields_count=len(result.get('final_fields', [])),
            documents_count=len(documents)
        )
        
        return JSONResponse({
            "success": True,
            "data": {
                "fields": result['final_fields'],
                "quantitative_fields": result.get('quantitative_fields', []),
                "qualitative_fields": result.get('qualitative_fields', []),
                "documents": documents,
                "cells": {},  # Will be populated with actual extraction
                "total_fields": len(result['final_fields']),
                "total_documents": len(documents),
                "processing_time": result.get('processing_time', 0)
            }
        })
        
    except Exception as e:
        log_error("Extraction failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Extraction failed: {str(e)}"
        )


@router.post("/chat")
async def chat_with_data(
    question: str,
    grid_data: Dict[str, Any],
    enable_web_search: bool = False
):
    """
    Chat with extraction grid data.
    
    Ask questions about extracted documents.
    """
    try:
        from app.agents.chat_agent import GridChatAgent
        
        log_info("Processing chat query", question=question[:100])
        
        chat_agent = GridChatAgent()
        response = await chat_agent.chat(
            user_question=question,
            grid_data=grid_data,
            chat_history=None
        )
        
        return JSONResponse({
            "success": True,
            "answer": response.answer,
            "confidence": response.confidence,
            "sources": response.sources,
            "requires_web_search": response.requires_web_search
        })
        
    except Exception as e:
        log_error("Chat query failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )
