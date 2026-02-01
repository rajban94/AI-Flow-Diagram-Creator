"""
Mermaid diagram generator from code analysis.
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import asdict
from enum import Enum

from .code_analyzer import FileAnalysis, ClassInfo, FunctionInfo

logger = logging.getLogger(__name__)


class DiagramType(Enum):
    """Supported Mermaid diagram types"""
    FLOWCHART = "flowchart"
    CLASS_DIAGRAM = "classDiagram"
    SEQUENCE = "sequenceDiagram"
    GRAPH = "graph"
    STATE = "stateDiagram-v2"


class DiagramDirection(Enum):
    """Flowchart directions"""
    LEFT_RIGHT = "LR"
    RIGHT_LEFT = "RL"
    TOP_BOTTOM = "TB"
    BOTTOM_TOP = "BT"


class MermaidGenerator:
    """Generate Mermaid diagrams from code analysis"""

    def __init__(self, diagram_type: DiagramType = DiagramType.FLOWCHART,
                 direction: DiagramDirection = DiagramDirection.TOP_BOTTOM):
        self.diagram_type = diagram_type
        self.direction = direction
        self.node_counter = 0

    def generate_from_analysis(self, analysis: FileAnalysis) -> str:
        """Generate Mermaid diagram from file analysis"""

        if self.diagram_type == DiagramType.FLOWCHART:
            return self._generate_flowchart(analysis)
        elif self.diagram_type == DiagramType.CLASS_DIAGRAM:
            return self._generate_class_diagram(analysis)
        elif self.diagram_type == DiagramType.GRAPH:
            return self._generate_dependency_graph(analysis)
        else:
            return self._generate_flowchart(analysis)

    def generate_from_llm_output(self, llm_output: str) -> str:
        """Clean and validate LLM output for Mermaid"""
        lines = llm_output.strip().split('\n')

        # Remove markdown code blocks if present
        if lines and lines[0].startswith('```'):
            lines = lines[1:]
        if lines and lines[-1].startswith('```'):
            lines = lines[:-1]

        # Clean output
        cleaned = '\n'.join(line.rstrip() for line in lines).strip()

        return cleaned

    def _generate_flowchart(self, analysis: FileAnalysis) -> str:
        """Generate flowchart from analysis"""
        lines = [f"flowchart {self.direction.value}"]

        if analysis.docstring:
            lines.append(f"    A[\"\"\"<b>{analysis.filename}</b><br/>{analysis.docstring[:50]}...\"\"\"]")
        else:
            lines.append(f"    A[\"\"\"<b>{analysis.filename}</b><br/>Code Analysis\"\"\"]")

        node_id = 1

        # Add classes
        if analysis.classes:
            lines.append(f"    A --> B[Classes]")
            for i, cls in enumerate(analysis.classes[:10]):
                class_node = f"B{i + 1}"
                lines.append(f"    B --> {class_node}[\"{cls.name}\"]")

                # Add methods
                if cls.methods:
                    for j, method in enumerate(cls.methods[:5]):
                        method_node = f"B{i + 1}M{j + 1}"
                        lines.append(f"    {class_node} --> {method_node}[\"{method}()\"]")

        # Add functions
        if analysis.functions:
            lines.append(f"    A --> C[Functions]")
            for i, func in enumerate(analysis.functions[:10]):
                func_node = f"C{i + 1}"
                func_label = f"{func.name}({', '.join(func.parameters[:2])})"
                lines.append(f"    C --> {func_node}[\"{func_label}\"]")

        return '\n'.join(lines)

    def _generate_class_diagram(self, analysis: FileAnalysis) -> str:
        """Generate class diagram from analysis"""
        lines = ["classDiagram"]

        for cls in analysis.classes:
            lines.append(f"    class {cls.name} {{")

            # Add properties
            for prop in cls.properties:
                lines.append(f"        {prop}")

            # Add methods
            for method in cls.methods:
                lines.append(f"        {method}()")

            lines.append("    }")

            # Add inheritance
            for base in cls.base_classes:
                if base not in ['object', 'ABC', 'Generic']:
                    lines.append(f"    {base} <|-- {cls.name}")

        # Add relationships for functions using classes
        for func in analysis.functions:
            if func.parameters:
                lines.append(f"    class {func.name} {{")
                for param in func.parameters[:5]:
                    lines.append(f"        param: {param}")
                lines.append("    }")

        return '\n'.join(lines)

    def _generate_dependency_graph(self, analysis: FileAnalysis) -> str:
        """Generate dependency graph"""
        lines = ["graph LR"]

        # Main file node
        safe_filename = analysis.filename.replace('.', '_')
        lines.append(f"    {safe_filename}[\"\"\"<b>{analysis.filename}</b>\"\"\"]")

        # Dependencies
        for i, imp in enumerate(analysis.imports[:15]):
            safe_import = imp.replace('.', '_').replace('-', '_')[:20]
            lines.append(f"    {safe_filename} --> {safe_import}[\"{imp[:20]}\"]")

        # Classes as nodes
        for cls in analysis.classes[:5]:
            safe_cls = cls.name.replace('.', '_')
            lines.append(f"    {safe_filename} --> {safe_cls}[\"{cls.name}\"]")

            # Show inheritance
            for base in cls.base_classes:
                if base not in ['object', 'ABC']:
                    safe_base = base.replace('.', '_')
                    lines.append(f"    {safe_cls} -.inheritance.- {safe_base}[\"{base}\"]")

        return '\n'.join(lines)

    def generate_architecture_overview(self, file_analyses: Dict[str, FileAnalysis]) -> str:
        """Generate architecture overview for multiple files"""
        lines = ["graph TD"]
        lines.append("    Root[\"\"\"<b>Project Architecture</b>\"\"\"]")

        # Group by directory
        directories = {}
        for path, analysis in file_analyses.items():
            dir_name = path.split('\\')[-2] if '\\' in path else "root"
            if dir_name not in directories:
                directories[dir_name] = []
            directories[dir_name].append(analysis)

        # Create nodes for each directory
        for i, (dir_name, analyses) in enumerate(directories.items()):
            safe_dir = dir_name.replace('-', '_')
            lines.append(f"    Root --> {safe_dir}[{dir_name}]")

            # Add files in directory
            for j, analysis in enumerate(analyses[:5]):
                safe_file = analysis.filename.replace('.', '_')
                lines.append(f"    {safe_dir} --> {safe_file}[\"{analysis.filename}\"]")

                # Add main classes
                for cls in analysis.classes[:2]:
                    safe_cls = f"{safe_file}_{cls.name}"
                    lines.append(f"    {safe_file} --> {safe_cls}[\"{cls.name}\"]")

        return '\n'.join(lines)


class MermaidFormatter:
    """Format and export Mermaid diagrams"""

    @staticmethod
    def to_markdown(diagram: str, title: str = "Diagram") -> str:
        """Convert diagram to markdown format"""
        return f"""# {title}

```mermaid
{diagram}
```
"""

    @staticmethod
    def to_html(diagram: str, title: str = "Diagram", include_js: bool = True) -> str:
        """Convert diagram to HTML format"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
</head>
<body>
    <h1>{title}</h1>
    <div class="mermaid">
{diagram}
    </div>
    <script>
        mermaid.initialize({{ startOnLoad: true }});
        mermaid.contentLoaded();
    </script>
</body>
</html>
"""
        return html

    @staticmethod
    def validate_syntax(diagram: str) -> tuple[bool, str]:
        """Basic validation of Mermaid syntax"""
        if not diagram.strip():
            return False, "Diagram is empty"

        first_line = diagram.split('\n')[0].strip().lower()
        valid_starts = ['flowchart', 'classDiagram', 'sequenceDiagram', 'graph', 'stateDiagram']

        if not any(first_line.startswith(start.lower()) for start in valid_starts):
            return False, f"Invalid diagram type. Must start with one of: {', '.join(valid_starts)}"

        # Check for matching brackets
        open_count = diagram.count('{') + diagram.count('[')
        close_count = diagram.count('}') + diagram.count(']')

        if open_count != close_count:
            return False, "Mismatched brackets"

        return True, "Valid"
