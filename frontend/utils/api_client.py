"""API client for backend communication."""
import requests
from typing import Optional, Dict, Any
import os


class APIClient:
    """Backend API client."""
    
    def __init__(self, base_url: str, token: Optional[str] = None):
        self.base_url = base_url
        self.token = token
        self.headers = {}
        if token:
            self.headers['Authorization'] = f'Bearer {token}'
    
    def signup(self, email: str, password: str, full_name: str) -> Dict[str, Any]:
        """Sign up new user."""
        response = requests.post(
            f'{self.base_url}/auth/signup',
            json={'email': email, 'password': password, 'full_name': full_name}
        )
        response.raise_for_status()
        return response.json()
    
    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Login user."""
        response = requests.post(
            f'{self.base_url}/auth/login',
            json={'email': email, 'password': password}
        )
        response.raise_for_status()
        return response.json()
    
    def create_project(self, name: str, description: str, source_type: str, 
                      persona: str, github_url: Optional[str] = None, 
                      file_path: Optional[str] = None) -> Dict[str, Any]:
        """Create new project."""
        data = {
            'name': name,
            'description': description,
            'source_type': source_type,
            'persona': persona,
        }
        
        if github_url:
            data['github_url'] = github_url
        
        files = {}
        if file_path:
            files['file'] = open(file_path, 'rb')
        
        response = requests.post(
            f'{self.base_url}/projects',
            data=data,
            files=files if files else None,
            headers=self.headers
        )
        
        if files:
            files['file'].close()
        
        response.raise_for_status()
        return response.json()
    
    def list_projects(self) -> list:
        """List user projects."""
        response = requests.get(
            f'{self.base_url}/projects',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_project(self, project_id: str) -> Dict[str, Any]:
        """Get project details."""
        response = requests.get(
            f'{self.base_url}/projects/{project_id}',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def start_analysis(self, project_id: str, analysis_depth: str = 'standard',
                      verbosity: str = 'normal', user_context: str = '') -> Dict[str, Any]:
        """Start analysis."""
        response = requests.post(
            f'{self.base_url}/analysis/{project_id}/start',
            json={
                'analysis_depth': analysis_depth,
                'verbosity': verbosity,
                'user_context': user_context
            },
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_analysis_status(self, project_id: str) -> Dict[str, Any]:
        """Get analysis status."""
        response = requests.get(
            f'{self.base_url}/analysis/{project_id}/status',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_progress(self, project_id: str) -> list:
        """Get analysis progress."""
        response = requests.get(
            f'{self.base_url}/analysis/{project_id}/progress',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def pause_analysis(self, project_id: str) -> Dict[str, Any]:
        """Pause analysis."""
        response = requests.post(
            f'{self.base_url}/analysis/{project_id}/pause',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def resume_analysis(self, project_id: str) -> Dict[str, Any]:
        """Resume analysis."""
        response = requests.post(
            f'{self.base_url}/analysis/{project_id}/resume',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def inject_context(self, project_id: str, context: str) -> Dict[str, Any]:
        """Inject user context."""
        response = requests.post(
            f'{self.base_url}/analysis/{project_id}/context',
            json={'context': context},
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def ask_question(self, project_id: str, question: str) -> Dict[str, Any]:
        """Ask question."""
        response = requests.post(
            f'{self.base_url}/analysis/{project_id}/question',
            json={'question': question},
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_documentation(self, project_id: str, persona: str) -> Dict[str, Any]:
        """Get documentation."""
        response = requests.get(
            f'{self.base_url}/analysis/{project_id}/documentation/{persona}',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def list_all_users(self) -> list:
        """List all users (admin only)."""
        response = requests.get(
            f'{self.base_url}/admin/users',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()

    def update_user_role(self, user_id: str, role: str) -> Dict[str, Any]:
        """Update user role (admin only)."""
        response = requests.patch(
            f'{self.base_url}/admin/users/{user_id}/role',
            json={'role': role},
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def toggle_user_active(self, user_id: str) -> Dict[str, Any]:
        """Toggle user active status (admin only)."""
        response = requests.patch(
            f'{self.base_url}/admin/users/{user_id}/toggle-active',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()