"""API Extraction Agent."""
from agents.base_agent import BaseAgent
from typing import Dict, Any, List
import os
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class APIExtractionAgent(BaseAgent):
    """Extracts API endpoints and routes."""
    
    def __init__(self, client):
        super().__init__(client)
    
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Extract API endpoints."""
        project = state.get('project')
        if not project or not project.source_path:
            return {'apis': []}
        
        # Extract routes from code
        routes = self._extract_routes(project.source_path, project.language, project.framework)
        
        if not routes:
            return {'apis': {'endpoints': [], 'documentation': '', 'count': 0}}  
        
        # Use OpenAI to analyze and document APIs
        messages = [
            {
                "role": "system",
                "content": "You are an API documentation expert."
            },
            {
                "role": "user",
                "content": f"""Analyze these API endpoints and provide documentation:

Framework: {project.framework}
Language: {project.language}

Extracted Routes:
{chr(10).join(routes)}

For each endpoint, provide:
1. HTTP method and path
2. Purpose
3. Expected request format
4. Expected response format
5. Authentication requirements (if any)"""
            }
        ]
        
        documentation = await self.call_openai(messages, temperature=0.3)
        
        return {
            'apis': {
                'endpoints': routes,
                'documentation': documentation,
                'count': len(routes),
            }
        }
    
    def _extract_routes(self, root_path: str, language: str, framework: str) -> List[str]:
        """Extract routes from code files."""
        routes = []
        
        # Framework-specific patterns
        patterns = {
            'fastapi': [
                r'@app\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',
                r'@router\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',
            ],
            'flask': [
                r'@app\.route\(["\']([^"\']+)["\'].*methods={{{{\[([^\]}}}}]+)\]',
                r'@blueprint\.route\(["\']([^"\']+)["\']',
            ],
            'django': [
                r'path\(["\']([^"\']+)["\']',
                r'url\(r\'^([^\']+)',
            ],
            'express': [
                r'app\.(get|post|put|delete)\(["\']([^"\']+)["\']',
                r'router\.(get|post|put|delete)\(["\']([^"\']+)["\']',
            ],
            'spring': [
                r'@(Get|Post|Put|Delete)Mapping\(["\']([^"\']+)["\']',
                r'@RequestMapping\(["\']([^"\']+)["\']',
            ],
        }
        
        framework_patterns = patterns.get(framework, [])
        if not framework_patterns:
            return routes
        
        skip_dirs = {'node_modules', 'venv', 'env', '__pycache__', '.git'}
        
        for root, dirs, files in os.walk(root_path):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    for pattern in framework_patterns:
                        matches = re.findall(pattern, content)
                        for match in matches:
                            if isinstance(match, tuple):
                                routes.append(' '.join(match))
                            else:
                                routes.append(match)
                
                except Exception:
                    continue
        
        return list(set(routes))[:50]  # Limit to 50 unique routes
