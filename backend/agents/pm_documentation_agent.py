"""PM Documentation Agent."""
from agents.base_agent import BaseAgent
from typing import Dict, Any, List
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class PMDocumentationAgent(BaseAgent):
    """Generates PM-focused documentation."""
    
    def __init__(self, client):
        super().__init__(client)
    
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate PM documentation."""
        project = state.get('project')
        structure = state.get('structure', {})
        apis = state.get('apis', {})
        user_context = state.get('user_context', '')
        
        # Generate PM-focused documentation
        messages = [
            {
                "role": "system",
                "content": """You are a product manager creating business-focused documentation.
Focus on: features, user flows, business rules, integrations, and non-technical explanations."""
            },
            {
                "role": "user",
                "content": f"""Create product/business documentation for this project:

PROJECT INFO:
- Name: {project.name}
- Framework: {project.framework}

SYSTEM OVERVIEW:
{structure.get('analysis', 'Not available')}

AVAILABLE APIS/FEATURES:
{apis.get('documentation', 'No APIs found')}

USER CONTEXT:
{user_context or 'None provided'}

Generate documentation with these sections:
1. Product Overview
2. Key Features
3. User Flows
4. Business Rules
5. Integration Points
6. Data Model (business perspective)
7. Reporting & Analytics
8. Future Considerations

Use clear, non-technical language. Focus on business value and user experience."""
            }
        ]
        
        documentation = await self.call_openai(messages, temperature=0.6, model="chatgpt-4o-latest")
        
        # Generate PM-focused diagrams
        diagrams = await self._generate_diagrams(project, apis)
        
        return {
            'pm_documentation': {
                'content': documentation,
                'diagrams': diagrams,
            }
        }
    
    async def _generate_diagrams(self, project, apis) -> List[Dict[str, str]]:
        """Generate PM-focused Mermaid diagrams."""
        diagrams = []
        
        # User flow diagram
        flow_prompt = f"""Generate a Mermaid flowchart showing typical user journey through this system:

Project: {project.name}
Available features: {apis.get('count', 0)} API endpoints

Show: User entry -> Authentication -> Main features -> Data operations -> Exit

Return ONLY the Mermaid code."""
        
        flow_diagram = await self.call_openai([
            {"role": "system", "content": "You are a diagram expert. Return only Mermaid code."},
            {"role": "user", "content": flow_prompt}
        ], temperature=0.3)
        
        diagrams.append({
            'type': 'flowchart',
            'title': 'User Journey',
            'mermaid': self._extract_mermaid(flow_diagram),
        })
        
        # Entity relationship (business view)
        er_prompt = f"""Generate a Mermaid ER diagram showing business entities in this system:

Project: {project.name}
Framework: {project.framework}

Show main business entities (Users, Products, Orders, etc.) and their relationships.

Return ONLY the Mermaid code."""
        
        er_diagram = await self.call_openai([
            {"role": "system", "content": "You are a diagram expert. Return only Mermaid code."},
            {"role": "user", "content": er_prompt}
        ], temperature=0.3)
        
        diagrams.append({
            'type': 'erDiagram',
            'title': 'Data Model',
            'mermaid': self._extract_mermaid(er_diagram),
        })
        
        return diagrams
    
    def _extract_mermaid(self, text: str) -> str:
        """Extract Mermaid code from response."""
        if '```mermaid' in text:
            start = text.find('```mermaid') + 10
            end = text.find('```', start)
            return text[start:end].strip()
        return text.strip()
