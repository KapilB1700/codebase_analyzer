"""Semantic search service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.code_chunk import CodeChunk
from app.services.openai_service import OpenAIService
from typing import List, Dict, Any
from uuid import UUID


class SemanticSearchService:
    """Semantic search service."""
    
    @staticmethod
    async def search_code(
        db: AsyncSession,
        project_id: UUID,
        query: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Search code using semantic similarity."""
        # Create query embedding
        query_embedding = await OpenAIService.create_embedding(query)
        
        # Perform vector similarity search
        result = await db.execute(
            select(
                CodeChunk,
                CodeChunk.embedding.cosine_distance(query_embedding).label('distance')
            )
            .where(CodeChunk.project_id == project_id)
            .order_by('distance')
            .limit(limit)
        )
        
        results = []
        for chunk, distance in result.all():
            results.append({
                'file_path': chunk.file_path,
                'chunk_type': chunk.chunk_type,
                'chunk_content': chunk.chunk_content,
                'start_line': chunk.start_line,
                'end_line': chunk.end_line,
                'function_name': chunk.function_name,
                'class_name': chunk.class_name,
                'similarity_score': 1 - distance,
            })
        
        return results
