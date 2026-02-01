"""
AIFlowDiagram - LLM-based codebase to Mermaid diagram generator
Now using FREE Groq models!
"""

__version__ = "1.0.0"
__author__ = "AIFlowDiagram Team"

from .orchestrator import AIFlowDiagram, AnalysisMode
from .code_analyzer import CodeAnalyzer, FileAnalysis
from .mermaid_generator import MermaidGenerator, DiagramType
from .llm_integration import GroqProvider, OpenAIProvider, AnthropicProvider
from .comprehensive_analyzer import ComprehensiveAnalyzer
from .advanced_code_analyzer import AdvancedCodeAnalyzer, APIRoute, DatabaseOperation

__all__ = [
    "AIFlowDiagram",
    "AnalysisMode",
    "CodeAnalyzer",
    "FileAnalysis",
    "MermaidGenerator",
    "DiagramType",
    "ComprehensiveAnalyzer",
    "AdvancedCodeAnalyzer",
    "APIRoute",
    "DatabaseOperation",
    "GroqProvider",
    "OpenAIProvider",
    "AnthropicProvider"
]
