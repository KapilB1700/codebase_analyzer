"""LangGraph orchestrator for multi-agent workflow."""

from langgraph.graph import StateGraph, END
from typing import Dict, Any, TypedDict
from agents.repository_structure_agent import RepositoryStructureAgent
from agents.api_extraction_agent import APIExtractionAgent
from agents.dependency_agent import DependencyAgent
from agents.web_research_agent import WebResearchAgent
from agents.sde_documentation_agent import SDEDocumentationAgent
from agents.pm_documentation_agent import PMDocumentationAgent
from app.models.project import PersonaType
import time, os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Create OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class AnalysisState(TypedDict):
    """State for analysis workflow."""
    project: Any
    db: Any
    persona: str
    user_context: str
    structure: Dict[str, Any]
    apis: Dict[str, Any]
    dependencies: Dict[str, Any]
    web_research: Dict[str, Any]
    sde_documentation: Dict[str, Any]
    pm_documentation: Dict[str, Any]
    progress_callback: Any
    current_stage: str


class AnalysisOrchestrator:
    """Orchestrates multi-agent analysis using LangGraph."""
    
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(AnalysisState)
        
        # Add nodes - FIXED: Use unique names that don't conflict with state attributes
        workflow.add_node("analyze_structure", self._structure_node)
        workflow.add_node("extract_apis", self._api_node)
        workflow.add_node("analyze_dependencies", self._dependency_node)
        workflow.add_node("research_web", self._web_research_node)
        workflow.add_node("generate_sde_docs", self._sde_docs_node)
        workflow.add_node("generate_pm_docs", self._pm_docs_node)
        
        # Set entry point
        workflow.set_entry_point("analyze_structure")
        
        # Add edges (sequential execution)
        workflow.add_edge("analyze_structure", "extract_apis")
        workflow.add_edge("extract_apis", "analyze_dependencies")
        workflow.add_edge("analyze_dependencies", "research_web")
        workflow.add_edge("research_web", "generate_sde_docs")
        
        # Conditional routing based on persona
        workflow.add_conditional_edges(
            "generate_sde_docs",
            self._should_generate_pm_docs,
            {
                True: "generate_pm_docs",
                False: END
            }
        )
        workflow.add_edge("generate_pm_docs", END)
        
        return workflow.compile()
    
    async def _structure_node(self, state: AnalysisState) -> Dict[str, Any]:
        """Execute structure analysis."""
        await state['progress_callback']("structure", "Analyzing repository structure...")
        start = time.time()
        
        agent = RepositoryStructureAgent(client)
        result = await agent.execute(state)
        
        execution_time = time.time() - start
        state['structure'] = result.get('structure', {})
        state['current_stage'] = "structure"
        
        await state['progress_callback']("structure", "Repository structure analyzed", "success")
        return state
    
    async def _api_node(self, state: AnalysisState) -> Dict[str, Any]:
        """Execute API extraction."""
        await state['progress_callback']("api_extraction", "Extracting API endpoints...")
        start = time.time()
        
        agent = APIExtractionAgent(client)
        result = await agent.execute(state)
        
        execution_time = time.time() - start
        state['apis'] = result.get('apis', {})
        state['current_stage'] = "api_extraction"
        
        await state['progress_callback']("api_extraction", f"Found {result.get('apis', {}).get('count', 0)} API endpoints", "success")
        return state
    
    async def _dependency_node(self, state: AnalysisState) -> Dict[str, Any]:
        """Execute dependency analysis."""
        await state['progress_callback']("dependencies", "Analyzing dependencies...")
        start = time.time()
        
        agent = DependencyAgent(client)
        result = await agent.execute(state)
        
        execution_time = time.time() - start
        state['dependencies'] = result.get('dependencies', {})
        state['current_stage'] = "dependencies"
        
        await state['progress_callback']("dependencies", "Dependencies analyzed", "success")
        return state
    
    async def _web_research_node(self, state: AnalysisState) -> Dict[str, Any]:
        """Execute web research."""
        await state['progress_callback']("web_research", "Performing web research...")
        start = time.time()
        
        agent = WebResearchAgent(client)
        result = await agent.execute(state)
        
        execution_time = time.time() - start
        state['web_research'] = result.get('web_research', {})
        state['current_stage'] = "web_research"
        
        await state['progress_callback']("web_research", "Web research completed", "success")
        return state
    
    async def _sde_docs_node(self, state: AnalysisState) -> Dict[str, Any]:
        """Generate SDE documentation."""
        if state['persona'] in [PersonaType.SDE.value, PersonaType.BOTH.value]:
            await state['progress_callback']("sde_documentation", "Generating SDE documentation...")
            start = time.time()
            
            agent = SDEDocumentationAgent(client)
            result = await agent.execute(state)
            
            execution_time = time.time() - start
            state['sde_documentation'] = result.get('sde_documentation', {})
            state['current_stage'] = "sde_documentation"
            
            await state['progress_callback']("sde_documentation", "SDE documentation generated", "success")
        
        return state
    
    async def _pm_docs_node(self, state: AnalysisState) -> Dict[str, Any]:
        """Generate PM documentation."""
        await state['progress_callback']("pm_documentation", "Generating PM documentation...")
        start = time.time()
        
        agent = PMDocumentationAgent(client)
        result = await agent.execute(state)
        
        execution_time = time.time() - start
        state['pm_documentation'] = result.get('pm_documentation', {})
        state['current_stage'] = "pm_documentation"
        
        await state['progress_callback']("pm_documentation", "PM documentation generated", "success")
        return state
    
    def _should_generate_pm_docs(self, state: AnalysisState) -> bool:
        """Determine if PM docs should be generated."""
        return state['persona'] in [PersonaType.PM.value, PersonaType.BOTH.value]
    
    async def run(self, initial_state: AnalysisState) -> Dict[str, Any]:
        """Run the workflow."""
        return await self.graph.ainvoke(initial_state)