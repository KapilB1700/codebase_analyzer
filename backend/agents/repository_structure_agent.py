"""Repository Structure Agent."""
from agents.base_agent import BaseAgent
from typing import Dict, Any
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class RepositoryStructureAgent(BaseAgent):
    """Analyzes repository structure."""
    
    def __init__(self, client):
        super().__init__(client)
    
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze repository structure."""
        project = state.get('project')
        if not project or not project.source_path:
            return {'structure': {}}
        
        # Build directory tree
        tree = self._build_tree(project.source_path)
        
        # Use OpenAI to analyze structure
        messages = [
            {
                "role": "system",
                "content": "You are an expert software architect analyzing repository structure."
            },
            {
                "role": "user",
                "content": f"""Analyze this repository structure and provide insights:

Language: {project.language}
Framework: {project.framework}

Directory Structure:
{tree}

Provide:
1. Architecture pattern (MVC, layered, microservices, etc.)
2. Key directories and their purposes
3. Notable patterns or conventions
4. Potential structural issues"""
            }
        ]
        
        analysis = await self.call_openai(messages, temperature=0.5)
        
        return {
            'structure': {
                'tree': tree,
                'analysis': analysis,
                'architecture_pattern': self._extract_architecture(analysis),
            }
        }
    
    def _build_tree(self, root_path: str, prefix: str = "", max_depth: int = 4, current_depth: int = 0) -> str:
        """Build directory tree string."""
        if current_depth >= max_depth:
            return ""
        
        skip_dirs = {'node_modules', 'venv', 'env', '__pycache__', '.git', 'dist', 'build'}
        tree = []
        
        try:
            items = sorted(os.listdir(root_path))
            dirs = [i for i in items if os.path.isdir(os.path.join(root_path, i)) and i not in skip_dirs]
            files = [i for i in items if os.path.isfile(os.path.join(root_path, i))]
            
            for i, d in enumerate(dirs[:10]):  # Limit to 10 dirs
                is_last = (i == len(dirs) - 1) and len(files) == 0
                tree.append(f"{prefix}{'└── ' if is_last else '├── '}{d}/")
                subtree = self._build_tree(
                    os.path.join(root_path, d),
                    prefix + ("    " if is_last else "│   "),
                    max_depth,
                    current_depth + 1
                )
                tree.append(subtree)
            
            for i, f in enumerate(files[:20]):  # Limit to 20 files
                is_last = i == len(files) - 1
                tree.append(f"{prefix}{'└── ' if is_last else '├── '}{f}")
        
        except PermissionError:
            pass
        
        return '\n'.join(tree)
    
    def _extract_architecture(self, analysis: str) -> str:
        """Extract architecture pattern from analysis."""
        patterns = ['MVC', 'MVP', 'MVVM', 'Layered', 'Microservices', 'Monolithic', 'Clean Architecture']
        for pattern in patterns:
            if pattern.lower() in analysis.lower():
                return pattern
        return "Unknown"
