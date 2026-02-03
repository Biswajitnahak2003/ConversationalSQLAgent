"""Embedding generation using sentence-transformers (local) or Google Gemini."""

import os
from typing import Optional

from app.config import settings


def get_embeddings():
    """
    Get embedding model instance.
    
    Uses Google Gemini if API key is available, 
    otherwise falls back to local sentence-transformers.
    """
    api_key = settings.google_api_key
    
    if api_key and len(api_key) > 10:
        # Use Gemini embeddings
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        return GoogleGenerativeAIEmbeddings(
            model=settings.embedding_model,
            google_api_key=api_key
        )
    else:
        # Fallback to local embeddings (no API key required)
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )
