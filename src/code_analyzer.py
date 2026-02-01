"""
Module for analyzing Python code structure and extracting meaningful information.
"""

import ast
import os
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class ClassInfo:
    """Information about a Python class"""
    name: str
    docstring: Optional[str]
    methods: List[str]
    properties: List[str]
    base_classes: List[str]
    decorators: List[str]


@dataclass
class FunctionInfo:
    """Information about a Python function"""
    name: str
    docstring: Optional[str]
    parameters: List[str]
    return_type: Optional[str]
    decorators: List[str]
    is_async: bool


@dataclass
class FileAnalysis:
    """Complete analysis of a Python file"""
    filename: str
    path: str
    imports: List[str]
    classes: List[ClassInfo]
    functions: List[FunctionInfo]
    docstring: Optional[str]
    complexity_score: float


class CodeAnalyzer:
    """Analyzes Python code to extract structure and relationships"""

    def __init__(self, include_docstrings: bool = True, include_type_hints: bool = True):
        self.include_docstrings = include_docstrings
        self.include_type_hints = include_type_hints
        self.analyzed_files: Dict[str, FileAnalysis] = {}

    def analyze_file(self, file_path: str) -> FileAnalysis:
        """Analyze a single Python file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise

        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            logger.error(f"Syntax error in {file_path}: {e}")
            raise

        return self._analyze_ast(tree, file_path)

    def analyze_directory(self, directory_path: str, recursive: bool = True) -> Dict[str, FileAnalysis]:
        """Analyze all Python files in a directory"""
        results = {}
        pattern = '**/*.py' if recursive else '*.py'

        for py_file in Path(directory_path).glob(pattern):
            if '__pycache__' in str(py_file):
                continue
            try:
                logger.info(f"Analyzing {py_file}")
                results[str(py_file)] = self.analyze_file(str(py_file))
            except Exception as e:
                logger.warning(f"Skipping {py_file}: {e}")

        self.analyzed_files.update(results)
        return results

    def _analyze_ast(self, tree: ast.AST, file_path: str) -> FileAnalysis:
        """Internal method to analyze AST"""
        imports = self._extract_imports(tree)
        classes = self._extract_classes(tree)
        functions = self._extract_functions(tree)
        docstring = ast.get_docstring(tree)
        complexity = self._calculate_complexity(tree)

        return FileAnalysis(
            filename=Path(file_path).name,
            path=file_path,
            imports=imports,
            classes=classes,
            functions=functions,
            docstring=docstring if self.include_docstrings else None,
            complexity_score=complexity
        )

    def _extract_imports(self, tree: ast.AST) -> List[str]:
        """Extract all imports from AST"""
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}" if module else alias.name)

        return list(set(imports))

    def _extract_classes(self, tree: ast.AST) -> List[ClassInfo]:
        """Extract all class definitions"""
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                base_classes = [self._get_name(base) for base in node.bases]
                decorators = [self._get_name(dec) for dec in node.decorator_list]
                methods = []
                properties = []

                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods.append(item.name)
                    elif isinstance(item, ast.Assign):
                        for target in item.targets:
                            if isinstance(target, ast.Name):
                                properties.append(target.id)

                classes.append(ClassInfo(
                    name=node.name,
                    docstring=ast.get_docstring(node) if self.include_docstrings else None,
                    methods=methods,
                    properties=properties,
                    base_classes=base_classes,
                    decorators=decorators
                ))

        return classes

    def _extract_functions(self, tree: ast.AST) -> List[FunctionInfo]:
        """Extract all function definitions (excluding class methods)"""
        functions = []
        in_class = False

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.FunctionDef):
                params = [arg.arg for arg in node.args.args]
                return_type = None
                if node.returns:
                    return_type = self._get_name(node.returns)

                decorators = [self._get_name(dec) for dec in node.decorator_list]

                functions.append(FunctionInfo(
                    name=node.name,
                    docstring=ast.get_docstring(node) if self.include_docstrings else None,
                    parameters=params,
                    return_type=return_type if self.include_type_hints else None,
                    decorators=decorators,
                    is_async=isinstance(node, ast.AsyncFunctionDef)
                ))
            elif isinstance(node, ast.ClassDef):
                in_class = True

        return functions

    @staticmethod
    def _get_name(node: ast.expr) -> str:
        """Get string representation of an AST node"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{CodeAnalyzer._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Constant):
            return str(node.value)
        else:
            return ast.unparse(node)

    @staticmethod
    def _calculate_complexity(tree: ast.AST) -> float:
        """Calculate cyclomatic complexity"""
        complexity = 1

        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With)):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1

        return complexity

    def get_call_graph(self) -> Dict[str, List[str]]:
        """Build a call graph from analyzed files"""
        call_graph = {}

        for file_analysis in self.analyzed_files.values():
            for func in file_analysis.functions:
                call_graph[func.name] = []
            for cls in file_analysis.classes:
                for method in cls.methods:
                    call_graph[f"{cls.name}.{method}"] = []

        return call_graph

    def get_dependency_graph(self) -> Dict[str, List[str]]:
        """Build a dependency graph from imports"""
        dependencies = {}

        for file_analysis in self.analyzed_files.values():
            dependencies[file_analysis.filename] = file_analysis.imports

        return dependencies
