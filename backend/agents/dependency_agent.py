"""Dependency & Framework Agent."""
from agents.base_agent import BaseAgent
from typing import Dict, Any, List
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class DependencyAgent(BaseAgent):
    """Analyzes dependencies and frameworks."""
    
    def __init__(self, client):
        super().__init__(client)
    
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze dependencies."""
        project = state.get('project')
        if not project or not project.source_path:
            return {'dependencies': {}}
        
        # Extract dependencies from config files
        dependencies = self._extract_dependencies(project.source_path)
        
        if not dependencies:
            return {'dependencies': {}}
        
        # Use OpenAI to analyze dependencies
        messages = [
            {
                "role": "system",
                "content": "You are a software dependency expert."
            },
            {
                "role": "user",
                "content": f"""Analyze these project dependencies:

Language: {project.language}
Framework: {project.framework}

Dependencies:
{json.dumps(dependencies, indent=2)}

Provide:
1. Key dependencies and their purposes
2. Security considerations
3. Potential version conflicts
4. Recommendations for updates"""
            }
        ]
        
        analysis = await self.call_openai(messages, temperature=0.5)
        
        return {
            'dependencies': {
                'raw': dependencies,
                'analysis': analysis,
                'count': sum(len(v) if isinstance(v, list) else 1 for v in dependencies.values()),
            }
        }
    
    def _extract_dependencies(self, root_path: str) -> Dict[str, Any]:
        """Extract dependencies from config files."""
        dependencies = {}
        
        # Python
        requirements_path = os.path.join(root_path, 'requirements.txt')
        if os.path.exists(requirements_path):
            try:
                with open(requirements_path, 'r') as f:
                    dependencies['python'] = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            except Exception:
                pass
        
        # Node.js
        package_json_path = os.path.join(root_path, 'package.json')
        if os.path.exists(package_json_path):
            try:
                with open(package_json_path, 'r') as f:
                    data = json.load(f)
                    dependencies['node_dependencies'] = data.get('dependencies', {})
                    dependencies['node_dev_dependencies'] = data.get('devDependencies', {})
            except Exception:
                pass
        
        # Java (Maven)
        pom_xml_path = os.path.join(root_path, 'pom.xml')
        if os.path.exists(pom_xml_path):
            dependencies['java_maven'] = ['Found pom.xml - Maven project']
        
        # Java (Gradle)
        build_gradle_path = os.path.join(root_path, 'build.gradle')
        if os.path.exists(build_gradle_path):
            dependencies['java_gradle'] = ['Found build.gradle - Gradle project']
        
        return dependencies
