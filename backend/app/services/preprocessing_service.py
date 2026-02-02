"""Preprocessing service for code analysis."""

from sqlalchemy.ext.asyncio import AsyncSession
from app.models.project import Project
from app.models.code_chunk import CodeChunk
from app.models.analysis import AnalysisProgress
from app.services.openai_service import OpenAIService
from typing import List, Dict, Any
import os
import ast
import re
from pathlib import Path


class PreprocessingService:
    """Preprocessing service."""
    
    # Language detection patterns
    LANGUAGE_PATTERNS = {
        'python': ['.py'],
        'javascript': ['.js', '.jsx', '.mjs'],
        'typescript': ['.ts', '.tsx'],
        'java': ['.java'],
        'cpp': ['.cpp', '.cc', '.cxx', '.hpp', '.h'],
        'csharp': ['.cs'],
        'go': ['.go'],
        'rust': ['.rs'],
        'ruby': ['.rb'],
        'php': ['.php'],
    }
    
    # Framework detection patterns
    FRAMEWORK_PATTERNS = {
        'django': ['manage.py', 'settings.py', 'wsgi.py'],
        'flask': ['app.py', 'flask', 'from flask import'],
        'fastapi': ['fastapi', 'from fastapi import'],
        'react': ['package.json', 'react', 'node_modules/react'],
        'angular': ['angular.json', '@angular'],
        'vue': ['vue.config.js', 'vue'],
        'spring': ['pom.xml', 'build.gradle', '@SpringBootApplication'],
        'express': ['express', 'const express'],
        'nextjs': ['next.config.js', 'next'],
    }
    
    # Directories to skip
    SKIP_DIRS = {
        'node_modules', 'venv', 'env', '.env', '__pycache__', '.git',
        'dist', 'build', 'target', '.idea', '.vscode', 'vendor'
    }
    
    @staticmethod
    async def detect_language_and_framework(project: Project) -> Dict[str, Any]:
        """Detect repository language and framework."""
        if not project.source_path:
            return {}
        
        file_extensions = {}
        framework_indicators = {}
        
        for root, dirs, files in os.walk(project.source_path):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if d not in PreprocessingService.SKIP_DIRS]
            
            for file in files:
                # Count extensions
                _, ext = os.path.splitext(file)
                if ext:
                    file_extensions[ext] = file_extensions.get(ext, 0) + 1
                
                # Check framework patterns
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(5000)  # Read first 5KB
                        for framework, patterns in PreprocessingService.FRAMEWORK_PATTERNS.items():
                            if any(pattern in content or pattern == file for pattern in patterns):
                                framework_indicators[framework] = framework_indicators.get(framework, 0) + 1
                except Exception:
                    continue
        
        # Determine primary language
        language = None
        max_count = 0
        for lang, extensions in PreprocessingService.LANGUAGE_PATTERNS.items():
            count = sum(file_extensions.get(ext, 0) for ext in extensions)
            if count > max_count:
                max_count = count
                language = lang
        
        # Determine primary framework
        framework = None
        if framework_indicators:
            framework = max(framework_indicators.items(), key=lambda x: x[1])[0]
        
        return {
            'language': language,
            'framework': framework,
            'file_extensions': file_extensions,
            'framework_indicators': framework_indicators,
        }
    
    @staticmethod
    async def identify_entry_points(project: Project) -> List[str]:
        """Identify repository entry points."""
        if not project.source_path:
            return []
        
        entry_points = []
        entry_point_patterns = [
            'main.py', 'app.py', '__main__.py', 'manage.py',
            'index.js', 'index.ts', 'server.js', 'app.js',
            'Main.java', 'Application.java',
            'main.go', 'main.rs', 'main.cpp',
            'Program.cs', 'Startup.cs',
        ]
        
        for root, dirs, files in os.walk(project.source_path):
            dirs[:] = [d for d in dirs if d not in PreprocessingService.SKIP_DIRS]
            
            for file in files:
                if file in entry_point_patterns:
                    rel_path = os.path.relpath(os.path.join(root, file), project.source_path)
                    entry_points.append(rel_path)
        
        return entry_points
    
    @staticmethod
    async def chunk_python_code(file_path: str, content: str) -> List[Dict[str, Any]]:
        """Chunk Python code by functions and classes."""
        chunks = []
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    start_line = node.lineno
                    end_line = node.end_lineno or start_line
                    chunk_content = '\n'.join(content.split('\n')[start_line-1:end_line])
                    
                    chunks.append({
                        'file_path': file_path,
                        'chunk_type': 'function',
                        'chunk_content': chunk_content,
                        'start_line': start_line,
                        'end_line': end_line,
                        'function_name': node.name,
                        'class_name': None,
                    })
                
                elif isinstance(node, ast.ClassDef):
                    start_line = node.lineno
                    end_line = node.end_lineno or start_line
                    chunk_content = '\n'.join(content.split('\n')[start_line-1:end_line])
                    
                    chunks.append({
                        'file_path': file_path,
                        'chunk_type': 'class',
                        'chunk_content': chunk_content,
                        'start_line': start_line,
                        'end_line': end_line,
                        'function_name': None,
                        'class_name': node.name,
                    })
        
        except Exception:
            # If parsing fails, create a single chunk for the whole file
            chunks.append({
                'file_path': file_path,
                'chunk_type': 'module',
                'chunk_content': content,
                'start_line': 1,
                'end_line': len(content.split('\n')),
                'function_name': None,
                'class_name': None,
            })
        
        return chunks
    
    @staticmethod
    async def chunk_generic_code(file_path: str, content: str, language: str) -> List[Dict[str, Any]]:
        """Chunk generic code by detecting functions/classes with regex."""
        chunks = []
        lines = content.split('\n')
        
        # Simple function/class detection patterns
        function_patterns = {
            'javascript': r'(function\s+\w+|const\s+\w+\s*=\s*{{{{{{{{\(.*\)}}}}}}}}\s*=>|\w+\s*:\s*function)',
            'typescript': r'(function\s+\w+|const\s+\w+\s*=\s*{{{{{{{{\(.*\)}}}}}}}}\s*=>|\w+\s*{{{{{{{{\(.*\)}}}}}}}}\s*:\s*\w+)',
            'java': r'(public|private|protected)?\s*(static)?\s*\w+\s+\w+\s*\(',
            'go': r'func\s+\w+\s*\(',
            'rust': r'fn\s+\w+\s*\(',
        }
        
        class_patterns = {
            'javascript': r'class\s+\w+',
            'typescript': r'class\s+\w+',
            'java': r'(public|private|protected)?\s*class\s+\w+',
        }
        
        # If we have patterns for this language, try to detect
        if language in function_patterns or language in class_patterns:
            # For simplicity, chunk by every 100 lines
            chunk_size = 100
            for i in range(0, len(lines), chunk_size):
                chunk_lines = lines[i:i+chunk_size]
                chunk_content = '\n'.join(chunk_lines)
                
                chunks.append({
                    'file_path': file_path,
                    'chunk_type': 'code_block',
                    'chunk_content': chunk_content,
                    'start_line': i + 1,
                    'end_line': min(i + chunk_size, len(lines)),
                    'function_name': None,
                    'class_name': None,
                })
        else:
            # Single chunk for unknown languages
            chunks.append({
                'file_path': file_path,
                'chunk_type': 'module',
                'chunk_content': content,
                'start_line': 1,
                'end_line': len(lines),
                'function_name': None,
                'class_name': None,
            })
        
        return chunks
    
    @staticmethod
    async def process_and_chunk_code(
        db: AsyncSession,
        project: Project,
        progress_callback=None
    ) -> int:
        """Process and chunk all code files."""
        if not project.source_path:
            return 0
        
        chunk_count = 0
        code_extensions = [ext for exts in PreprocessingService.LANGUAGE_PATTERNS.values() for ext in exts]
        
        for root, dirs, files in os.walk(project.source_path):
            dirs[:] = [d for d in dirs if d not in PreprocessingService.SKIP_DIRS]
            
            for file in files:
                _, ext = os.path.splitext(file)
                if ext not in code_extensions:
                    continue
                
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, project.source_path)
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    if len(content.strip()) == 0:
                        continue
                    
                    # Chunk based on language
                    if ext == '.py':
                        chunks = await PreprocessingService.chunk_python_code(rel_path, content)
                    else:
                        language = project.language or 'generic'
                        chunks = await PreprocessingService.chunk_generic_code(rel_path, content, language)
                    
                    # Create embeddings and store chunks
                    for chunk_data in chunks:
                        embedding = await OpenAIService.create_embedding(chunk_data['chunk_content'])
                        
                        code_chunk = CodeChunk(
                            project_id=project.id,
                            file_path=chunk_data['file_path'],
                            chunk_type=chunk_data['chunk_type'],
                            chunk_content=chunk_data['chunk_content'],
                            start_line=chunk_data['start_line'],
                            end_line=chunk_data['end_line'],
                            language=project.language,
                            function_name=chunk_data['function_name'],
                            class_name=chunk_data['class_name'],
                            embedding=embedding,
                        )
                        db.add(code_chunk)
                        chunk_count += 1
                    
                    # FIXED: Changed from (message) to (stage, message)
                    if progress_callback:
                        await progress_callback("preprocessing", f"Processed file: {rel_path}")
                    
                    # Commit in batches
                    if chunk_count % 50 == 0:
                        await db.flush()
                
                except Exception as e:
                    # FIXED: Changed from (message, level="warning") to (stage, message, "warning")
                    if progress_callback:
                        await progress_callback("preprocessing", f"Error processing {rel_path}: {str(e)}", "warning")
                    continue
        
        await db.flush()
        return chunk_count