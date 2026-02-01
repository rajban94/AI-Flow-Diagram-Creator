"""
Main orchestration module for AIFlowDiagram.
Coordinates code analysis, LLM processing, and diagram generation.
"""

import logging
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from enum import Enum

from .code_analyzer import CodeAnalyzer, FileAnalysis
from .llm_integration import GroqProvider, OpenAIProvider, AnthropicProvider, CachedLLMProvider, LLMProvider
from .mermaid_generator import MermaidGenerator, MermaidFormatter, DiagramType, DiagramDirection

logger = logging.getLogger(__name__)


class AnalysisMode(Enum):
    """Different analysis modes"""
    AUTOMATIC = "auto"  # LLM decides diagram type
    FLOWCHART = "flow"
    CLASS_DIAGRAM = "class"
    SEQUENCE = "sequence"
    DEPENDENCY = "dependency"


class AIFlowDiagram:
    """Main class coordinating the entire pipeline"""

    def __init__(self,
                 llm_provider: str = "groq",
                 llm_model: Optional[str] = None,
                 use_cache: bool = True,
                 cache_ttl_hours: int = 24):
        """
        Initialize AIFlowDiagram

        Args:
            llm_provider: "groq" (free), "openai", or "anthropic"
            llm_model: Specific model to use (optional)
            use_cache: Whether to cache LLM responses
            cache_ttl_hours: Cache time-to-live in hours
        """
        self.llm_provider_name = llm_provider
        self._initialize_llm(llm_provider, llm_model, use_cache, cache_ttl_hours)
        self.code_analyzer = CodeAnalyzer(
            include_docstrings=True,
            include_type_hints=True
        )

    def _initialize_llm(self, provider: str, model: Optional[str], use_cache: bool, ttl: int):
        """Initialize LLM provider"""
        try:
            if provider.lower() == "groq":
                base_provider = GroqProvider(model=model or "llama-3.3-70b-versatile")
            elif provider.lower() == "openai":
                base_provider = OpenAIProvider(model=model or "gpt-4-turbo")
            elif provider.lower() == "anthropic":
                base_provider = AnthropicProvider(model=model or "claude-3-sonnet-20240229")
            else:
                raise ValueError(f"Unknown LLM provider: {provider}. Use 'groq' (free), 'openai', or 'anthropic'")

            self.llm = CachedLLMProvider(base_provider, ttl_hours=ttl) if use_cache else base_provider
            logger.info(f"LLM initialized: {provider}")

        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            raise

    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single Python file"""
        logger.info(f"Analyzing file: {file_path}")

        try:
            # Step 1: Code analysis
            file_analysis = self.code_analyzer.analyze_file(file_path)
            logger.debug(f"Code analysis complete: {len(file_analysis.classes)} classes, "
                        f"{len(file_analysis.functions)} functions")

            result = {
                "file_path": file_path,
                "code_analysis": {
                    "filename": file_analysis.filename,
                    "classes": len(file_analysis.classes),
                    "functions": len(file_analysis.functions),
                    "imports": len(file_analysis.imports),
                    "complexity": file_analysis.complexity_score
                },
                "diagrams": {}
            }

            return result

        except Exception as e:
            logger.error(f"Error analyzing file: {e}")
            raise

    def analyze_directory(self, directory_path: str, recursive: bool = True) -> Dict[str, Any]:
        """Analyze all Python files in a directory"""
        logger.info(f"Analyzing directory: {directory_path}")

        try:
            analyses = self.code_analyzer.analyze_directory(directory_path, recursive)
            logger.info(f"Analyzed {len(analyses)} files")

            return {
                "directory": directory_path,
                "total_files": len(analyses),
                "files": {str(path): {
                    "classes": len(analysis.classes),
                    "functions": len(analysis.functions),
                    "imports": len(analysis.imports),
                    "complexity": analysis.complexity_score
                } for path, analysis in analyses.items()}
            }

        except Exception as e:
            logger.error(f"Error analyzing directory: {e}")
            raise

    def generate_diagram(self,
                        file_path: str,
                        diagram_type: AnalysisMode = AnalysisMode.AUTOMATIC,
                        use_llm: bool = True) -> Dict[str, Any]:
        """Generate diagram(s) for a Python file"""
        logger.info(f"Generating diagram for: {file_path}")

        try:
            # Analyze code
            file_analysis = self.code_analyzer.analyze_file(file_path)

            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                code_content = f.read()

            result = {
                "file": file_analysis.filename,
                "diagrams": {}
            }

            if use_llm and diagram_type == AnalysisMode.AUTOMATIC:
                # Let LLM choose best diagram type based on code
                logger.info("Using LLM to analyze and generate diagram")

                try:
                    llm_output = self.llm.analyze_code(code_content, "flow")
                    cleaned_diagram = MermaidFormatter.to_markdown(llm_output)

                    result["diagrams"]["llm_flowchart"] = {
                        "type": "flowchart",
                        "diagram": cleaned_diagram,
                        "source": "llm"
                    }

                    is_valid, msg = MermaidFormatter.validate_syntax(llm_output)
                    result["diagrams"]["llm_flowchart"]["valid"] = is_valid

                except Exception as e:
                    logger.warning(f"LLM analysis failed: {e}")
                    result["diagrams"]["llm_flowchart"] = {"error": str(e)}

            # Generate static diagrams
            static_diagrams = self._generate_static_diagrams(file_analysis, diagram_type)
            result["diagrams"].update(static_diagrams)

            return result

        except Exception as e:
            logger.error(f"Error generating diagram: {e}")
            raise

    def _generate_static_diagrams(self,
                                  analysis: FileAnalysis,
                                  diagram_type: AnalysisMode) -> Dict[str, Any]:
        """Generate static diagrams without LLM"""
        diagrams = {}

        diagram_types_to_generate = []
        if diagram_type == AnalysisMode.AUTOMATIC:
            diagram_types_to_generate = [DiagramType.FLOWCHART, DiagramType.CLASS_DIAGRAM, DiagramType.GRAPH]
        elif diagram_type == AnalysisMode.FLOWCHART:
            diagram_types_to_generate = [DiagramType.FLOWCHART]
        elif diagram_type == AnalysisMode.CLASS_DIAGRAM:
            diagram_types_to_generate = [DiagramType.CLASS_DIAGRAM]
        elif diagram_type == AnalysisMode.DEPENDENCY:
            diagram_types_to_generate = [DiagramType.GRAPH]

        for diagram_type in diagram_types_to_generate:
            try:
                generator = MermaidGenerator(diagram_type=diagram_type)
                diagram = generator.generate_from_analysis(analysis)
                is_valid, msg = MermaidFormatter.validate_syntax(diagram)

                diagrams[diagram_type.value] = {
                    "type": diagram_type.value,
                    "diagram": diagram,
                    "valid": is_valid,
                    "source": "static"
                }

            except Exception as e:
                logger.warning(f"Failed to generate {diagram_type.value}: {e}")
                diagrams[diagram_type.value] = {"error": str(e)}

        return diagrams

    def generate_project_overview(self, directory_path: str) -> Dict[str, Any]:
        """Generate architecture overview for entire project"""
        logger.info(f"Generating project overview for: {directory_path}")

        try:
            # Analyze all files
            analyses = self.code_analyzer.analyze_directory(directory_path)

            # Generate architecture diagram
            generator = MermaidGenerator(diagram_type=DiagramType.GRAPH)
            architecture_diagram = generator.generate_architecture_overview(analyses)

            # Generate summary using LLM
            summary = ""
            try:
                summary_data = {
                    "total_files": len(analyses),
                    "total_classes": sum(len(a.classes) for a in analyses.values()),
                    "total_functions": sum(len(a.functions) for a in analyses.values()),
                    "top_complexity": max((a.complexity_score for a in analyses.values()), default=0),
                    "dependencies": set()
                }

                for analysis in analyses.values():
                    summary_data["dependencies"].update(analysis.imports[:5])

                summary = self.llm.generate_summary(summary_data)

            except Exception as e:
                logger.warning(f"LLM summary generation failed: {e}")
                summary = "Could not generate LLM summary"

            return {
                "project_path": directory_path,
                "analysis": {
                    "total_files": len(analyses),
                    "total_classes": sum(len(a.classes) for a in analyses.values()),
                    "total_functions": sum(len(a.functions) for a in analyses.values()),
                },
                "architecture_diagram": architecture_diagram,
                "summary": summary
            }

        except Exception as e:
            logger.error(f"Error generating project overview: {e}")
            raise

    def export_diagrams(self, diagrams: Dict[str, Any],
                       output_dir: str,
                       format_type: str = "markdown") -> List[str]:
        """Export diagrams to files"""
        logger.info(f"Exporting diagrams to {output_dir}")

        os.makedirs(output_dir, exist_ok=True)
        exported_files = []

        for name, diagram_data in diagrams.items():
            if isinstance(diagram_data, dict) and "diagram" in diagram_data:
                try:
                    filename = f"{name}.{format_type}"
                    filepath = os.path.join(output_dir, filename)

                    if format_type == "markdown":
                        content = diagram_data["diagram"]
                    elif format_type == "html":
                        content = MermaidFormatter.to_html(
                            diagram_data["diagram"],
                            title=name
                        )
                    else:
                        content = str(diagram_data["diagram"])

                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)

                    exported_files.append(filepath)
                    logger.info(f"Exported: {filepath}")

                except Exception as e:
                    logger.error(f"Error exporting {name}: {e}")

        return exported_files

    def batch_process(self, directory_path: str, pattern: str = "*.py") -> Dict[str, Any]:
        """Process all Python files in a directory"""
        logger.info(f"Batch processing: {directory_path}")

        results = {
            "total_files": 0,
            "processed": 0,
            "failed": 0,
            "diagrams": []
        }

        py_files = list(Path(directory_path).rglob(pattern))
        results["total_files"] = len(py_files)

        for py_file in py_files:
            if '__pycache__' in str(py_file):
                continue

            try:
                diagram_result = self.generate_diagram(str(py_file))
                results["diagrams"].append(diagram_result)
                results["processed"] += 1

            except Exception as e:
                logger.error(f"Failed to process {py_file}: {e}")
                results["failed"] += 1

        return results
