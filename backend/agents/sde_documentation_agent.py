"""SDE Documentation Agent."""
from agents.base_agent import BaseAgent
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class SDEDocumentationAgent(BaseAgent):
    """Generates SDE-focused documentation."""
    
    def __init__(self, client):
        super().__init__(client)
    
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SDE documentation."""
        project = state.get('project')
        structure = state.get('structure', {})
        apis = state.get('apis', {})
        dependencies = state.get('dependencies', {})
        web_research = state.get('web_research', {})
        user_context = state.get('user_context', '')
        
        # Generate comprehensive SDE documentation
        messages = [
            {
                "role": "system",
                "content": """You are a senior software engineer creating technical documentation.
Focus on: architecture, setup instructions, API details, database schema, security, and deployment."""
            },
            {
                "role": "user",
                "content": f"""Create comprehensive SDE documentation for this project:

PROJECT INFO:
- Name: {project.name}
- Language: {project.language}
- Framework: {project.framework}

ARCHITECTURE:
{structure.get('analysis', 'Not available')}

APIS:
{apis.get('documentation', 'No APIs found')}

DEPENDENCIES:
{dependencies.get('analysis', 'No dependencies found')}

WEB RESEARCH:
{self._format_research(web_research)}

USER CONTEXT:
{user_context or 'None provided'}

Generate documentation with these sections:
1. System Architecture
2. Technology Stack
3. Setup & Installation
4. API Documentation
5. Database Schema
6. Security Considerations
7. Deployment Guide
8. Development Guidelines

Use clear, technical language. Include code examples where relevant."""
            }
        ]
        
        documentation = await self.call_openai(messages, temperature=0.6, model="chatgpt-4o-latest")
        
        # Generate diagrams
        diagrams = await self._generate_diagrams(project, structure, apis)
        
        return {
            'sde_documentation': {
                'content': documentation,
                'diagrams': diagrams,
            }
        }
    
    def _format_research(self, web_research: Dict) -> str:
        """Format web research for prompt."""
        if not web_research or 'findings' not in web_research:
            return "No web research available"
        
        formatted = []
        for query, findings in web_research.get('findings', {}).items():
            formatted.append(f"**{query}**\n{findings}")
        
        return "\n\n".join(formatted)
    
    async def _generate_diagrams(self, project, structure, apis) -> List[Dict[str, str]]:
        """Generate Mermaid diagrams."""
        diagrams = []
        
        # Architecture diagram
        arch_prompt = f"""Generate a Mermaid architecture diagram for this system:

Language: {project.language}
Framework: {project.framework}
Architecture Pattern: {structure.get('architecture_pattern', 'Unknown')}

Create a graph showing:
- Client layer
- API/Controller layer
- Service/Business logic layer
- Data access layer
- Database

Return ONLY the Mermaid code, starting with ```mermaid"""
        
        arch_diagram = await self.call_openai([
            {"role": "system", "content": "You are a diagram expert. Return only Mermaid code."},
            {"role": "user", "content": arch_prompt}
        ], temperature=0.3)
        
        diagrams.append({
            'type': 'architecture',
            'title': 'System Architecture',
            'mermaid': self._extract_mermaid(arch_diagram),
        })
        
        # Sequence diagram for API flow
        if apis.get('endpoints'):
            seq_prompt = f"""Generate a Mermaid sequence diagram for a typical API request flow in this system:

Framework: {project.framework}
Sample endpoints: {', '.join(apis['endpoints'][:3])}

Show: Client -> API Gateway -> Controller -> Service -> Database -> Response

Return ONLY the Mermaid code."""
            
            seq_diagram = await self.call_openai([
                {"role": "system", "content": "You are a diagram expert. Return only Mermaid code."},
                {"role": "user", "content": seq_prompt}
            ], temperature=0.3)
            
            diagrams.append({
                'type': 'sequence',
                'title': 'API Request Flow',
                'mermaid': self._extract_mermaid(seq_diagram),
            })
        
        return diagrams
    
    def _extract_mermaid(self, text: str) -> str:
        """Extract Mermaid code from response."""
        if '```mermaid' in text:
            start = text.find('```mermaid') + 10
            end = text.find('```', start)
            return text[start:end].strip()
        return text.strip()
