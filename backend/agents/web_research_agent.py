"""Web Research Agent."""
from agents.base_agent import BaseAgent
from typing import Dict, Any, List
import httpx
from bs4 import BeautifulSoup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.code_chunk import WebResearchCache
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class WebResearchAgent(BaseAgent):
    """Performs web research for best practices."""
    
    def __init__(self, client):
        super().__init__(client)
    
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Perform web research."""
        project = state.get('project')
        db = state.get('db')
        
        if not project:
            return {'web_research': {}}
        
        # Define research queries
        queries = self._generate_queries(project)
        
        research_results = {}
        for query in queries:
            # Check cache first
            cached = await self._get_cached_result(db, project.id, query)
            if cached:
                research_results[query] = cached
            else:
                # Perform web search
                results = await self._web_search(query)
                if results:
                    # Use OpenAI to synthesize findings
                    synthesis = await self._synthesize_results(query, results)
                    research_results[query] = synthesis
                    
                    # Cache results
                    await self._cache_result(db, project.id, query, synthesis)
        
        return {
            'web_research': {
                'queries': queries,
                'findings': research_results,
            }
        }
    
    def _generate_queries(self, project) -> List[str]:
        """Generate research queries based on project."""
        queries = []
        
        if project.framework:
            queries.append(f"{project.framework} best practices")
            queries.append(f"{project.framework} security guidelines")
        
        if project.language:
            queries.append(f"{project.language} coding standards")
        
        queries.append("OWASP top 10 security risks")
        
        return queries[:4]  # Limit to 4 queries
    
    async def _web_search(self, query: str, max_results: int = 3) -> List[Dict[str, str]]:
        """Perform web search (simplified - in production use proper search API)."""
        results = []
        
        # For demo purposes, return mock results
        # In production, integrate with search API or scraping
        mock_results = [
            {
                'title': f"Best practices for {query}",
                'url': f"https://example.com/{query.replace(' ', '-')}",
                'snippet': f"Comprehensive guide to {query} including industry standards and recommendations.",
            }
        ]
        
        return mock_results[:max_results]
    
    async def _synthesize_results(self, query: str, results: List[Dict[str, str]]) -> str:
        """Synthesize web search results using OpenAI."""
        results_text = "\n\n".join([
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['snippet']}"
            for r in results
        ])
        
        messages = [
            {
                "role": "system",
                "content": "You are a technical researcher synthesizing web findings."
            },
            {
                "role": "user",
                "content": f"""Synthesize these web search results for the query: "{query}"

Results:
{results_text}

Provide a concise summary of key findings and actionable recommendations."""
            }
        ]
        
        synthesis = await self.call_openai(messages, temperature=0.5)
        return synthesis
    
    async def _get_cached_result(self, db: AsyncSession, project_id, query: str) -> str:
        """Get cached research result."""
        result = await db.execute(
            select(WebResearchCache).where(
                WebResearchCache.project_id == project_id,
                WebResearchCache.query == query
            )
        )
        cache = result.scalar_one_or_none()
        return cache.results if cache else None
    
    async def _cache_result(self, db: AsyncSession, project_id, query: str, results: str):
        """Cache research result."""
        cache = WebResearchCache(
            project_id=project_id,
            query=query,
            results=results,
        )
        db.add(cache)
        await db.flush()
