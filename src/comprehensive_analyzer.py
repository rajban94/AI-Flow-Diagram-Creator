"""
Comprehensive System Analysis Module
Generates detailed system-wide analysis with multiple interconnected diagrams.
"""

import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from .code_analyzer import CodeAnalyzer, FileAnalysis
from .advanced_code_analyzer import AdvancedCodeAnalyzer, APIRoute, DatabaseOperation, ControlFlowNode

logger = logging.getLogger(__name__)


class ComprehensiveAnalyzer:
    """Analyzes entire codebase and generates comprehensive system diagrams"""

    def __init__(self, llm_provider):
        """
        Initialize comprehensive analyzer
        
        Args:
            llm_provider: LLM provider instance for generating detailed analysis
        """
        self.llm_provider = llm_provider
        self.code_analyzer = CodeAnalyzer(
            include_docstrings=True,
            include_type_hints=True
        )
        self.advanced_analyzer = AdvancedCodeAnalyzer()
        self.all_api_routes = []
        self.all_db_operations = []
        self.all_function_calls = []
        self.all_function_flows = []
        self.all_class_flows = []

    def _perform_advanced_analysis(self, directory_path: str):
        """Perform advanced code analysis on all Python files"""
        path = Path(directory_path)
        
        for py_file in path.glob('**/*.py'):
            if '__pycache__' in str(py_file):
                continue
            
            try:
                result = self.advanced_analyzer.analyze_file(str(py_file))
                if result:
                    self.all_api_routes.extend(result.get('api_routes', []))
                    self.all_db_operations.extend(result.get('db_operations', []))
                    self.all_function_calls.extend(result.get('function_calls', []))
                    self.all_function_flows.extend(result.get('function_flows', []))
                    self.all_class_flows.extend(result.get('class_flows', []))
            except Exception as e:
                logger.warning(f"Error in advanced analysis for {py_file}: {e}")

    def analyze_directory_comprehensive(self, directory_path: str) -> Dict[str, Any]:
        """
        Generate comprehensive analysis of entire directory
        
        Returns:
            Dictionary containing all analysis data and prompts for diagram generation
        """
        
        # First, analyze all files with basic analyzer
        all_files_dict = self.code_analyzer.analyze_directory(directory_path)
        all_files = list(all_files_dict.values())
        
        # Advanced analysis - extract API routes, DB operations, control flow
        self._perform_advanced_analysis(directory_path)
        
        # Extract structural information
        structure_info = self._extract_structure(all_files)
        
        # Generate comprehensive analysis using LLM
        comprehensive_analysis = self._generate_comprehensive_analysis(
            all_files,
            structure_info
        )
        
        return comprehensive_analysis

    def _extract_structure(self, files: List[FileAnalysis]) -> Dict[str, Any]:
        """Extract structural information from all files"""
        
        structure = {
            "total_files": len(files),
            "total_classes": 0,
            "total_functions": 0,
            "files": [],
            "imports": {},
            "classes_by_file": {},
            "functions_by_file": {}
        }
        
        for file_analysis in files:
            file_info = {
                "path": file_analysis.path,
                "classes": len(file_analysis.classes),
                "functions": len(file_analysis.functions),
                "imports": file_analysis.imports
            }
            
            structure["files"].append(file_info)
            structure["total_classes"] += len(file_analysis.classes)
            structure["total_functions"] += len(file_analysis.functions)
            structure["classes_by_file"][file_analysis.path] = [
                {"name": c.name, "methods": len(c.methods)} for c in file_analysis.classes
            ]
            structure["functions_by_file"][file_analysis.path] = [
                f.name for f in file_analysis.functions
            ]
            
            # Track imports
            for imp in file_analysis.imports:
                if imp not in structure["imports"]:
                    structure["imports"][imp] = []
                structure["imports"][imp].append(file_analysis.path)
        
        return structure

    def _generate_comprehensive_analysis(self, files: List[FileAnalysis], 
                                        structure: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive analysis with multiple diagram prompts"""
        
        # Build context from code
        code_context = self._build_code_context(files, structure)
        
        # Generate different types of analyses
        analyses = {
            "system_overview": self._generate_system_overview_analysis(code_context),
            "workflow_analysis": self._generate_workflow_analysis(code_context),
            "data_flow_analysis": self._generate_data_flow_analysis(code_context),
            "component_analysis": self._generate_component_analysis(code_context),
            "state_machine_analysis": self._generate_state_machine_analysis(code_context),
            "end_to_end_flow": self._generate_end_to_end_flow(code_context)
        }
        
        return {
            "structure": structure,
            "code_context": code_context,
            "analyses": analyses,
            "diagrams": self._generate_all_mermaid_diagrams(analyses)
        }

    def _build_code_context(self, files: List[FileAnalysis], 
                           structure: Dict[str, Any]) -> str:
        """Build detailed code context for LLM analysis"""
        
        context = f"""
# Codebase Analysis Context

## Overview
- Total Files: {structure['total_files']}
- Total Classes: {structure['total_classes']}
- Total Functions: {structure['total_functions']}
- API Routes: {len(self.all_api_routes)}
- Database Operations: {len(self.all_db_operations)}

## Files and Structure
"""
        
        for file_info in structure["files"]:
            context += f"\n### {file_info['path']}"
            context += f"\n- Classes: {file_info['classes']}"
            context += f"\n- Functions: {file_info['functions']}"
            if file_info['imports']:
                context += f"\n- Key Imports: {', '.join(file_info['imports'][:5])}"
        
        context += "\n\n## Main Components\n"
        
        # Add class information
        for file_path, classes in structure["classes_by_file"].items():
            if classes:
                context += f"\n### {file_path}\n"
                for cls in classes:
                    context += f"- **{cls['name']}**: {cls['methods']} methods\n"
        
        # Add detailed class and function control flows
        context += self._format_class_function_control_flows()
        
        # Add API Routes
        if self.all_api_routes:
            context += "\n\n## API Routes Detected\n"
            for route in self.all_api_routes:
                context += f"\n- **{route.method}** `{route.path}`"
                context += f"\n  - Handler: {route.handler_name}"
                if route.db_operations:
                    context += f"\n  - DB Operations: {len(route.db_operations)}"
                    for db_op in route.db_operations:
                        context += f"\n    - {db_op.type} on {db_op.table}"
                if route.control_flow:
                    context += f"\n  - Control Flow Elements: {len(route.control_flow)}"
                    for cf in route.control_flow:
                        if cf.condition:
                            context += f"\n    - {cf.type}: {cf.condition}"
                        else:
                            context += f"\n    - {cf.type}"
        
        # Add Database Operations
        if self.all_db_operations:
            context += "\n\n## Database Operations Detected\n"
            db_by_type = {}
            for db_op in self.all_db_operations:
                if db_op.type not in db_by_type:
                    db_by_type[db_op.type] = []
                db_by_type[db_op.type].append(db_op.table)
            
            for op_type, tables in db_by_type.items():
                unique_tables = set(tables)
                context += f"\n- **{op_type}**: {', '.join(unique_tables)}"
        
        return context

    def _format_class_function_control_flows(self) -> str:
        """Format control flows from all classes and functions for LLM analysis"""
        if not self.all_class_flows and not self.all_function_flows:
            return ""
        
        control_flow_context = "\n\n## Business Logic & Control Flow\n"
        
        # Add class method control flows
        if self.all_class_flows:
            control_flow_context += "\n### Class Methods Control Flow\n"
            for class_flow in self.all_class_flows:
                if class_flow.methods:
                    control_flow_context += f"\n#### Class: **{class_flow.name}**\n"
                    for method in class_flow.methods:
                        control_flow_context += f"\n**Method: {method.name}**"
                        if method.parameters:
                            control_flow_context += f" (Parameters: {', '.join(method.parameters)})"
                        control_flow_context += "\n"
                        
                        if method.control_flow:
                            control_flow_context += "  - Control Flow:\n"
                            for cf in method.control_flow:
                                # Format control flow nodes generically for any type
                                if cf.type == "else":
                                    # For else nodes, just show "else" without repeating the type
                                    control_flow_context += f"    - {cf.type}\n"
                                elif cf.type == "except":
                                    # For except nodes, show the exception type if available
                                    control_flow_context += f"    - {cf.type}: {cf.condition or cf.name}\n"
                                elif cf.condition:
                                    # For nodes with conditions (if, while, etc)
                                    control_flow_context += f"    - {cf.type}: {cf.condition}\n"
                                else:
                                    # For nodes without conditions (for loops, try, etc)
                                    control_flow_context += f"    - {cf.type}\n"
                        
                        if method.db_operations:
                            control_flow_context += "  - Database Operations:\n"
                            for db_op in method.db_operations:
                                control_flow_context += f"    - {db_op.type} on {db_op.table}\n"
                        
                        if method.calls:
                            control_flow_context += f"  - Calls: {', '.join(method.calls[:5])}\n"
        
        # Add standalone function control flows
        if self.all_function_flows:
            # Filter out methods (which are already in classes) by checking if they're in class_flows
            class_method_names = set()
            for class_flow in self.all_class_flows:
                for method in class_flow.methods:
                    class_method_names.add(method.name)
            
            standalone_functions = [f for f in self.all_function_flows if f.name not in class_method_names]
            
            if standalone_functions:
                control_flow_context += "\n### Standalone Functions Control Flow\n"
                for func in standalone_functions:
                    control_flow_context += f"\n**Function: {func.name}**"
                    if func.parameters:
                        control_flow_context += f" (Parameters: {', '.join(func.parameters)})"
                    control_flow_context += "\n"
                    
                    if func.control_flow:
                        control_flow_context += "  - Control Flow:\n"
                        for cf in func.control_flow:
                            # Format control flow nodes generically for any type
                            if cf.type == "else":
                                # For else nodes, just show "else" without repeating the type
                                control_flow_context += f"    - {cf.type}\n"
                            elif cf.type == "except":
                                # For except nodes, show the exception type if available
                                control_flow_context += f"    - {cf.type}: {cf.condition or cf.name}\n"
                            elif cf.condition:
                                # For nodes with conditions (if, while, etc)
                                control_flow_context += f"    - {cf.type}: {cf.condition}\n"
                            else:
                                # For nodes without conditions (for loops, try, etc)
                                control_flow_context += f"    - {cf.type}\n"
                    
                    if func.db_operations:
                        control_flow_context += "  - Database Operations:\n"
                        for db_op in func.db_operations:
                            control_flow_context += f"    - {db_op.type} on {db_op.table}\n"
        
        return control_flow_context

    def _generate_system_overview_analysis(self, code_context: str) -> str:
        """Generate system overview analysis prompt"""
        
        # Add note about what should/shouldn't be in diagrams based on detected elements
        detected_note = ""
        if len(self.all_api_routes) == 0:
            detected_note += "NOTE: No Flask routes or web APIs were detected in the codebase.\n"
        if len(self.all_db_operations) == 0:
            detected_note += "NOTE: No database operations were detected in the codebase.\n"
        
        prompt = f"""Based on the following codebase structure, generate a comprehensive system overview in Mermaid format:

{code_context}

{detected_note}

Create a detailed graph showing:
1. Main entry point and user flows (if applicable to the codebase)
2. Key modules and their interactions
3. External services/APIs (if any)
4. Data storage (if applicable)
5. Key decision points

Use graph TD format with clear labels and relationships.
IMPORTANT: Only include components that actually exist in the code. Do not hallucinate APIs, databases, or web routes that weren't detected.
"""
        
        try:
            response = self.llm_provider.analyze_code(
                prompt,
                analysis_type="system_overview"
            )
            return response
        except Exception as e:
            logger.error(f"Error generating system overview: {e}")
            return ""

    def _generate_workflow_analysis(self, code_context: str) -> str:
        """Generate workflow/process flow analysis with actual routes and DB ops"""
        
        # Build detailed context with actual detected elements
        routes_info = self._format_routes_for_llm()
        db_info = self._format_db_ops_for_llm()
        
        # If no routes detected, use a different prompt
        if len(self.all_api_routes) == 0:
            prompt = f"""Based on the codebase analysis:

{code_context}

This codebase does not have web API routes or web endpoints. 
Create Mermaid flowcharts showing the main workflows and processes in the code:
- Main execution flows
- Function call chains
- Control flow paths
- Data processing pipelines

Only document workflows that actually exist in the code. Do not invent web workflows.
"""
        else:
            prompt = f"""Based on the codebase with the following detected API routes, create detailed workflow diagrams:

{code_context}

## DETECTED API ROUTES:
{routes_info}

## DETECTED DATABASE OPERATIONS:
{db_info}

For each workflow/API endpoint:
1. Show the HTTP method and exact path
2. Include form inputs and data validation
3. Show database operations (INSERT/UPDATE with exact tables)
4. Include decision points with actual conditions from code
5. Show LLM API calls if present
6. Display data transformations

Create detailed Mermaid flowcharts showing complete flow with:
- Specific route handlers
- Actual database table names
- Real decision conditions
- Specific data being processed
- HTTP methods
- Success/failure paths

Use actual details from the code, not generic labels.
"""
        
        try:
            response = self.llm_provider.analyze_code(
                prompt,
                analysis_type="workflow"
            )
            return response
        except Exception as e:
            logger.error(f"Error generating workflow analysis: {e}")
            return ""

    def _format_routes_for_llm(self) -> str:
        """Format detected API routes for LLM context"""
        if not self.all_api_routes:
            return "No API routes detected"
        
        routes_text = ""
        for route in self.all_api_routes:
            routes_text += f"\n- **{route.method}** `{route.path}`"
            routes_text += f"\n  - Handler: {route.handler_name}"
            if route.params:
                routes_text += f"\n  - Parameters: {', '.join(route.params)}"
            if route.db_operations:
                routes_text += f"\n  - DB Operations: "
                for db_op in route.db_operations:
                    routes_text += f"\n    - {db_op.type} on {db_op.table}"
            if route.control_flow:
                routes_text += f"\n  - Control Flow Conditions: "
                for cf in route.control_flow:
                    if cf.condition:
                        routes_text += f"\n    - {cf.type}: {cf.condition}"
                    else:
                        routes_text += f"\n    - {cf.type}"
        
        return routes_text

    def _format_db_ops_for_llm(self) -> str:
        """Format detected database operations for LLM context"""
        if not self.all_db_operations:
            return "No database operations detected"
        
        db_text = ""
        ops_by_type = {}
        
        for db_op in self.all_db_operations:
            if db_op.type not in ops_by_type:
                ops_by_type[db_op.type] = {}
            if db_op.table not in ops_by_type[db_op.type]:
                ops_by_type[db_op.type][db_op.table] = []
            ops_by_type[db_op.type][db_op.table].append(db_op)
        
        for op_type in ['INSERT', 'UPDATE', 'DELETE', 'SELECT']:
            if op_type in ops_by_type:
                db_text += f"\n**{op_type} Operations:**"
                for table, ops in ops_by_type[op_type].items():
                    db_text += f"\n- Table: {table} ({len(ops)} operations)"
                    for op in ops[:2]:  # Show first 2 examples
                        db_text += f"\n  - {op.operation[:80]}"
        
        return db_text

    def _generate_data_flow_analysis(self, code_context: str) -> str:
        """Generate data flow architecture with actual DB operations"""
        
        db_info = self._format_db_ops_for_llm()
        routes_info = self._format_routes_for_llm()
        
        if len(self.all_db_operations) == 0 and len(self.all_api_routes) == 0:
            prompt = f"""Based on the codebase analysis:

{code_context}

This codebase does not have web APIs or database operations detected.
Create a Mermaid diagram showing the actual data flow in this codebase:
- Input data sources (files, function parameters, etc.)
- Data processing steps
- Output/Result generation
- Any data storage or persistence

Only document data flows that actually exist in the code. Do not invent web or database operations.
"""
        else:
            prompt = f"""Based on the codebase with the following database operations and API routes:

{code_context}

## DATABASE OPERATIONS DETECTED:
{db_info}

## API ROUTES WITH DATA:
{routes_info}

Create detailed data flow diagrams showing:
1. Data sources (form inputs, API parameters, specific table queries)
2. Data processing pipelines with actual table operations
3. Data storage (specific tables: Jobs, Applications, Schedule, etc.)
4. Data retrieval and reporting flows
5. LLM input/output data flows

Use specific:
- Table names (not generic "Database")
- Operation types (INSERT into Jobs, UPDATE Applications, SELECT from Schedule)
- Real data structures and field names
- HTTP methods and endpoints
- Transformation steps between operations

Create Mermaid flowcharts showing data from source through processing to storage.
"""
        
        try:
            response = self.llm_provider.analyze_code(
                prompt,
                analysis_type="data_flow"
            )
            return response
        except Exception as e:
            logger.error(f"Error generating data flow analysis: {e}")
            return ""

    def _generate_component_analysis(self, code_context: str) -> str:
        """Generate component architecture analysis with API routes"""
        
        routes_info = self._format_routes_for_llm()
        
        if len(self.all_api_routes) == 0:
            prompt = f"""Analyze the component architecture:

{code_context}

Show:
1. Core modules and components
2. Component interactions and dependencies
3. Internal vs helper components
4. Component responsibilities
5. Component communication patterns

Create a Mermaid architecture diagram showing the actual components in this codebase.
NOTE: This codebase does not have web APIs/Flask endpoints, so do not include them.
"""
        else:
            prompt = f"""Analyze the component architecture with the following detected API routes:

{code_context}

## API ROUTES AND COMPONENTS:
{routes_info}

Show:
1. Flask app with specific route endpoints
2. Agent components (JD Generator, Assessment, Validation)
3. Database component with specific tables (Jobs, Applications, Schedule)
4. Vector DB component (Chroma)
5. LLM service (Groq) with actual API calls
6. Dashboard component
7. Component interactions and data flow

Include specific:
- Route paths (e.g., /employee/create, /submit_exam/<id>)
- HTTP methods (GET, POST)
- Component names and their responsibilities
- Database table names
- LLM model being used
- External services

Create a detailed Mermaid architecture diagram showing all components and their interactions.
"""
        
        try:
            response = self.llm_provider.analyze_code(
                prompt,
                analysis_type="components"
            )
            return response
        except Exception as e:
            logger.error(f"Error generating component analysis: {e}")
            return ""

    def _generate_state_machine_analysis(self, code_context: str) -> str:
        """Generate state machine/transitions analysis"""
        
        prompt = f"""Analyze state transitions and stateful operations:

{code_context}

Identify:
1. Key state machines or stateful processes
2. State definitions
3. Valid state transitions
4. Events that trigger transitions
5. State-dependent behaviors

Create Mermaid state diagrams for major processes.
"""
        
        try:
            response = self.llm_provider.analyze_code(
                code_context,
                analysis_type="state_machine"
            )
            return response
        except Exception as e:
            logger.error(f"Error generating state machine analysis: {e}")
            return ""

    def _generate_end_to_end_flow(self, code_context: str) -> str:
        """Generate end-to-end user journey"""
        
        prompt = f"""Document the complete end-to-end user journeys:

{code_context}

For each user type/workflow:
1. Initial entry point
2. Each step of the journey
3. Data collected/processed at each step
4. Systems/components involved
5. Final outcome

Create detailed Mermaid flowcharts showing complete user journeys.
"""
        
        try:
            response = self.llm_provider.analyze_code(
                code_context,
                analysis_type="end_to_end"
            )
            return response
        except Exception as e:
            logger.error(f"Error generating end-to-end analysis: {e}")
            return ""

    def _generate_all_mermaid_diagrams(self, analyses: Dict[str, str]) -> Dict[str, str]:
        """Compile all Mermaid diagrams"""
        
        diagrams = {}
        for analysis_type, content in analyses.items():
            if content:
                diagrams[analysis_type] = content
        
        return diagrams

    def generate_comprehensive_markdown(self, directory_path: str) -> str:
        """Generate comprehensive markdown document with all analyses"""
        
        analysis = self.analyze_directory_comprehensive(directory_path)
        structure = analysis["structure"]
        diagrams = analysis["diagrams"]
        
        markdown = f"""# Comprehensive System Analysis Report

Generated by AIFlowDiagram - Analyzing {structure['total_files']} files with {structure['total_classes']} classes and {structure['total_functions']} functions.

## Executive Summary

### Statistics
- **Total Files**: {structure['total_files']}
- **Total Classes**: {structure['total_classes']}
- **Total Functions**: {structure['total_functions']}

---

## 1. System Overview

Complete high-level view of the system architecture and major components.

```mermaid
{diagrams.get('system_overview', '# System Overview Diagram')}
```

---

## 2. Main Workflows & Processes

Detailed flowcharts of primary user workflows and business processes.

```mermaid
{diagrams.get('workflow_analysis', '# Workflow Diagram')}
```

---

## 3. Data Flow Architecture

Complete data flow paths from sources through processing to outputs.

```mermaid
{diagrams.get('data_flow_analysis', '# Data Flow Diagram')}
```

---

## 4. Component Architecture

Component structure, interactions, and dependencies.

```mermaid
{diagrams.get('component_analysis', '# Component Architecture')}
```

---

## 5. State Machines & Transitions

State-based processes and valid state transitions.

```mermaid
{diagrams.get('state_machine_analysis', '# State Machine Diagram')}
```

---

## 6. End-to-End User Journeys

Complete user journeys from entry to final outcome.

```mermaid
{diagrams.get('end_to_end_flow', '# End-to-End Flow')}
```

---

## Detailed File Structure

"""
        
        for file_info in structure["files"]:
            markdown += f"\n### {file_info['path']}\n"
            markdown += f"- Classes: {file_info['classes']}\n"
            markdown += f"- Functions: {file_info['functions']}\n"
        
        markdown += "\n---\n\n## Analysis Metadata\n"
        markdown += f"- Analysis Type: Comprehensive System Analysis\n"
        markdown += f"- Generated by: AIFlowDiagram\n"
        
        return markdown
