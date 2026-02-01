"""
Advanced Code Analyzer - Deep code inspection for comprehensive flow analysis.
Analyzes control flow, database operations, API routes, and data flows.
"""

import ast
import logging
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ControlFlowNode:
    """Represents a control flow element"""
    type: str  # 'if', 'for', 'while', 'try', 'function_call'
    name: str
    condition: Optional[str] = None
    branches: List[str] = field(default_factory=list)
    line_no: int = 0


@dataclass
class DatabaseOperation:
    """Represents a database operation"""
    type: str  # 'INSERT', 'UPDATE', 'SELECT', 'DELETE'
    table: str
    operation: str
    fields: List[str] = field(default_factory=list)
    line_no: int = 0


@dataclass
class APIRoute:
    """Represents an API endpoint"""
    method: str  # 'GET', 'POST', 'PUT', 'DELETE'
    path: str
    handler_name: str
    params: List[str] = field(default_factory=list)
    db_operations: List[DatabaseOperation] = field(default_factory=list)
    control_flow: List[ControlFlowNode] = field(default_factory=list)
    line_no: int = 0


@dataclass
class FunctionFlow:
    """Detailed function flow analysis"""
    name: str
    parameters: List[str]
    return_type: Optional[str]
    control_flow: List[ControlFlowNode] = field(default_factory=list)
    calls: List[str] = field(default_factory=list)  # Functions it calls
    db_operations: List[DatabaseOperation] = field(default_factory=list)
    line_no: int = 0


@dataclass
class ClassFlow:
    """Detailed class analysis"""
    name: str
    methods: List[FunctionFlow] = field(default_factory=list)
    properties: List[str] = field(default_factory=list)
    line_no: int = 0


class AdvancedCodeAnalyzer(ast.NodeVisitor):
    """Advanced AST analyzer for detailed code flow"""

    def __init__(self):
        self.current_function = None
        self.current_class = None
        self.control_flow_stack: List[ControlFlowNode] = []
        self.db_operations: List[DatabaseOperation] = []
        self.api_routes: List[APIRoute] = []
        self.function_flows: List[FunctionFlow] = []
        self.class_flows: List[ClassFlow] = []
        self.function_calls: Set[str] = set()
        self.current_source = ""

    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a file and extract detailed flow information"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.current_source = f.read()
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return {}

        try:
            tree = ast.parse(self.current_source)
            self.visit(tree)
        except SyntaxError as e:
            logger.error(f"Syntax error in {file_path}: {e}")
            return {}

        return {
            "file": file_path,
            "api_routes": self.api_routes,
            "function_flows": self.function_flows,
            "class_flows": self.class_flows,
            "db_operations": self.db_operations,
            "function_calls": list(self.function_calls)
        }

    def visit_FunctionDef(self, node: ast.FunctionDef):
        """Visit function definitions"""
        prev_function = self.current_function
        self.current_function = node.name

        # Analyze function parameters
        params = [arg.arg for arg in node.args.args]

        # Create function flow
        func_flow = FunctionFlow(
            name=node.name,
            parameters=params,
            return_type=self._extract_return_type(node),
            line_no=node.lineno
        )

        # Analyze function body
        self._analyze_control_flow(node, func_flow)
        self._extract_db_operations(node, func_flow)
        self._extract_function_calls(node, func_flow)

        # Check if this is an API route
        self._check_api_route(node, func_flow)

        self.function_flows.append(func_flow)
        self.current_function = prev_function
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        """Visit class definitions"""
        prev_class = self.current_class
        self.current_class = node.name

        class_flow = ClassFlow(name=node.name, line_no=node.lineno)

        # Extract methods
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                method_flow = FunctionFlow(
                    name=item.name,
                    parameters=[arg.arg for arg in item.args.args],
                    return_type=self._extract_return_type(item),
                    line_no=item.lineno
                )
                self._analyze_control_flow(item, method_flow)
                self._extract_db_operations(item, method_flow)
                self._extract_function_calls(item, method_flow)
                class_flow.methods.append(method_flow)

        self.class_flows.append(class_flow)
        self.current_class = prev_class
        self.generic_visit(node)

    def _analyze_control_flow(self, node: ast.AST, func_flow: FunctionFlow):
        """Extract control flow elements (if, for, while, try, etc.)"""
        # Use recursive traversal instead of ast.walk() to properly handle nested structures
        self._process_control_flow_node(node, func_flow)

    def _process_control_flow_node(self, node: ast.AST, func_flow: FunctionFlow):
        """Recursively process control flow nodes to capture ALL control structures at every depth level.
        
        This method ensures that ALL if/elif/else, for, while, try/except blocks are captured,
        regardless of nesting depth or complexity. Generic solution for any Python control flow.
        """
        # Skip None nodes
        if node is None:
            return
        
        # Handle If statements (if/elif/else chains)
        if isinstance(node, ast.If):
            # Extract the if condition
            condition = self._extract_condition(node.test)
            flow_node = ControlFlowNode(
                type="if",
                name=f"if_{condition}",
                condition=condition,
                line_no=node.lineno
            )
            func_flow.control_flow.append(flow_node)
            
            # Recursively process ALL statements in the if body
            # This ensures we capture nested control flow at ANY depth
            for body_stmt in node.body:
                self._process_control_flow_node(body_stmt, func_flow)
            
            # Handle else/elif blocks (stored in orelse)
            if node.orelse:
                # Check if it's an elif (orelse contains a single If node)
                if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
                    # This is elif - recursively process it as another if
                    # This will add the elif as "if: <condition>"
                    self._process_control_flow_node(node.orelse[0], func_flow)
                else:
                    # This is else block - add else marker
                    flow_node_else = ControlFlowNode(
                        type="else",
                        name="else",
                        condition=None,
                        line_no=node.orelse[0].lineno if node.orelse else node.lineno
                    )
                    func_flow.control_flow.append(flow_node_else)
                    
                    # Recursively process ALL statements in the else body
                    for else_stmt in node.orelse:
                        self._process_control_flow_node(else_stmt, func_flow)

        # Handle For loops
        elif isinstance(node, ast.For):
            target = self._extract_code(node.target)
            flow_node = ControlFlowNode(
                type="for",
                name=f"for_{target}",
                line_no=node.lineno
            )
            func_flow.control_flow.append(flow_node)
            
            # Recursively process loop body to capture nested structures
            for body_stmt in node.body:
                self._process_control_flow_node(body_stmt, func_flow)
            
            # Handle for-else blocks
            if node.orelse:
                flow_node_else = ControlFlowNode(
                    type="else",
                    name="else",
                    condition=None,
                    line_no=node.orelse[0].lineno if node.orelse else node.lineno
                )
                func_flow.control_flow.append(flow_node_else)
                
                for else_stmt in node.orelse:
                    self._process_control_flow_node(else_stmt, func_flow)

        # Handle While loops
        elif isinstance(node, ast.While):
            condition = self._extract_condition(node.test)
            flow_node = ControlFlowNode(
                type="while",
                name=f"while_{condition}",
                condition=condition,
                line_no=node.lineno
            )
            func_flow.control_flow.append(flow_node)
            
            # Recursively process loop body
            for body_stmt in node.body:
                self._process_control_flow_node(body_stmt, func_flow)
            
            # Handle while-else blocks
            if node.orelse:
                flow_node_else = ControlFlowNode(
                    type="else",
                    name="else",
                    condition=None,
                    line_no=node.orelse[0].lineno if node.orelse else node.lineno
                )
                func_flow.control_flow.append(flow_node_else)
                
                for else_stmt in node.orelse:
                    self._process_control_flow_node(else_stmt, func_flow)

        # Handle Try-Except blocks
        elif isinstance(node, ast.Try):
            flow_node = ControlFlowNode(
                type="try",
                name="try_except",
                line_no=node.lineno
            )
            func_flow.control_flow.append(flow_node)
            
            # Process try body
            for body_stmt in node.body:
                self._process_control_flow_node(body_stmt, func_flow)
            
            # Process except handlers
            for handler in node.handlers:
                # Create except node with exception type
                exception_type = "Exception"
                if handler.type:
                    if isinstance(handler.type, ast.Name):
                        exception_type = handler.type.id
                    elif isinstance(handler.type, ast.Attribute):
                        exception_type = self._extract_code(handler.type)
                    else:
                        exception_type = self._extract_code(handler.type)
                
                flow_node_except = ControlFlowNode(
                    type="except",
                    name=f"except_{exception_type}",
                    condition=exception_type,
                    line_no=handler.lineno
                )
                func_flow.control_flow.append(flow_node_except)
                
                # Process except handler body
                for handler_stmt in handler.body:
                    self._process_control_flow_node(handler_stmt, func_flow)
            
            # Process else block if present (try-else)
            if node.orelse:
                flow_node_else = ControlFlowNode(
                    type="else",
                    name="else",
                    condition=None,
                    line_no=node.orelse[0].lineno if node.orelse else node.lineno
                )
                func_flow.control_flow.append(flow_node_else)
                
                for else_stmt in node.orelse:
                    self._process_control_flow_node(else_stmt, func_flow)
            
            # Process finally block if present
            if node.finalbody:
                flow_node_finally = ControlFlowNode(
                    type="finally",
                    name="finally",
                    condition=None,
                    line_no=node.finalbody[0].lineno if node.finalbody else node.lineno
                )
                func_flow.control_flow.append(flow_node_finally)
                
                for finally_stmt in node.finalbody:
                    self._process_control_flow_node(finally_stmt, func_flow)

        # Handle With statements (context managers)
        elif isinstance(node, ast.With):
            flow_node = ControlFlowNode(
                type="with",
                name="with",
                line_no=node.lineno
            )
            func_flow.control_flow.append(flow_node)
            
            # Process with body
            for body_stmt in node.body:
                self._process_control_flow_node(body_stmt, func_flow)

        # Handle other node types - continue recursion through children
        # This is the key to capturing nested structures in ANY AST node
        else:
            # Recursively process all child nodes to find control flow structures
            for child in ast.iter_child_nodes(node):
                self._process_control_flow_node(child, func_flow)

    def _extract_db_operations(self, node: ast.AST, func_flow: FunctionFlow):
        """Extract database operations (CREATE, INSERT, UPDATE, DELETE, SELECT, EXEC)"""
        source_lines = self.current_source.split('\n')
        
        # Database function patterns - Only include if clearly a DB operation
        # Avoid false positives by being more restrictive with pattern matching
        db_patterns = {
            'insert': 'INSERT',
            'update': 'UPDATE',
            'delete': 'DELETE',
            'drop': 'DELETE',
            'remove': 'DELETE',
            'select': 'SELECT',
            'query': 'SELECT',
            'fetch': 'SELECT',
            'execute': 'EXEC',
            'exec': 'EXEC',
            'call': 'EXEC',  # Stored procedure calls
            'create_table': 'CREATE',
            'create': 'CREATE'
        }

        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                func_name = self._extract_code(child.func).lower()

                # Check for database operations - only match if function name clearly indicates DB operation
                op_type = None
                matched_pattern = None
                for pattern, op in db_patterns.items():
                    # Use word boundaries to avoid false matches
                    # e.g., 'get' should not match 'get_image_data'
                    if f"_{pattern}" in func_name or func_name.startswith(pattern):
                        op_type = op
                        matched_pattern = pattern
                        break
                
                if op_type:
                    # Try to extract what's being operated on
                    operation_str = self._extract_code(child)
                    
                    # Extract table name if possible from the operation
                    table_name = self._extract_table_name(operation_str)
                    
                    # If table name wasn't found in operation string, try generic extraction from function name
                    # Extract the entity name generically (e.g., get_users -> users, insertJob -> job)
                    if not table_name or table_name == "Unknown":
                        table_name = self._extract_entity_name_from_function(func_name, matched_pattern)
                    
                    if not table_name:
                        table_name = "Unknown"
                    
                    db_op = DatabaseOperation(
                        type=op_type,
                        table=table_name,
                        operation=func_name[:50],
                        line_no=child.lineno
                    )
                    func_flow.db_operations.append(db_op)

            # Check for string literals that might contain SQL
            elif isinstance(child, ast.Constant) and isinstance(child.value, str):
                if any(sql_keyword in child.value.upper() for sql_keyword in 
                       ['INSERT', 'UPDATE', 'DELETE', 'SELECT', 'CREATE', 'DROP', 'ALTER', 'EXEC']):
                    
                    sql_str = child.value.strip()
                    if len(sql_str) > 10:  # Real SQL query
                        op_type = "SELECT"
                        if "INSERT" in sql_str.upper():
                            op_type = "INSERT"
                        elif "UPDATE" in sql_str.upper():
                            op_type = "UPDATE"
                        elif "DELETE" in sql_str.upper():
                            op_type = "DELETE"
                        elif "CREATE" in sql_str.upper():
                            op_type = "CREATE"
                        elif "DROP" in sql_str.upper():
                            op_type = "DELETE"
                        elif "ALTER" in sql_str.upper():
                            op_type = "UPDATE"
                        elif "EXEC" in sql_str.upper():
                            op_type = "EXEC"

                        table_name = self._extract_table_name_from_sql(sql_str)
                        
                        db_op = DatabaseOperation(
                            type=op_type,
                            table=table_name,
                            operation=sql_str[:80],
                            line_no=child.lineno
                        )
                        func_flow.db_operations.append(db_op)

    def _extract_function_calls(self, node: ast.AST, func_flow: FunctionFlow):
        """Extract function calls"""
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                call_name = self._extract_code(child.func)
                if call_name:
                    func_flow.calls.append(call_name)
                    self.function_calls.add(call_name)

    def _extract_entity_name_from_function(self, func_name: str, pattern: str) -> str:
        """Extract entity/table name generically from function name"""
        # Remove the pattern prefix to get the entity name
        # e.g., 'get_users' -> 'users', 'insertJob' -> 'job', 'update_records' -> 'records'
        
        # Remove common prefixes
        for prefix in [pattern + '_', pattern]:
            if func_name.startswith(prefix):
                remainder = func_name[len(prefix):]
                # Handle camelCase: 'Job' -> 'job', 'getData' -> 'data'
                if remainder and remainder[0].isupper():
                    # Extract until next uppercase or end
                    entity = remainder[0].lower()
                    for i in range(1, len(remainder)):
                        if remainder[i].isupper():
                            break
                        entity += remainder[i]
                    return entity
                return remainder.split('_')[0].split('(')[0]
        
        return ""

    def _check_api_route(self, node: ast.FunctionDef, func_flow: FunctionFlow):
        """Check if function is an API route handler"""
        # Look for decorators like @app.route, @app.get, @app.post, etc.
        for decorator in node.decorator_list:
            decorator_str = self._extract_code(decorator)
            
            # Check for various route patterns
            if 'route' in decorator_str or 'app.' in decorator_str or 'get' in decorator_str or 'post' in decorator_str or 'put' in decorator_str or 'delete' in decorator_str:
                
                # Extract method and path
                method = "GET"
                path = "/"
                
                # Try to extract HTTP method from methods parameter
                if 'POST' in decorator_str:
                    method = "POST"
                elif 'PUT' in decorator_str:
                    method = "PUT"
                elif 'DELETE' in decorator_str:
                    method = "DELETE"
                
                # Check decorator for method patterns at the name level
                if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
                    if decorator.func.attr in ['post', 'get', 'put', 'delete']:
                        method = decorator.func.attr.upper()

                # Try to extract path from the decorator arguments
                if isinstance(decorator, ast.Call):
                    # First argument is usually the path
                    if decorator.args:
                        first_arg = decorator.args[0]
                        if isinstance(first_arg, ast.Constant):
                            path = first_arg.value
                        elif isinstance(first_arg, ast.Str):
                            path = first_arg.s
                    
                    # Check for 'methods' keyword argument
                    for keyword in decorator.keywords:
                        if keyword.arg == 'methods':
                            if isinstance(keyword.value, ast.List):
                                for elt in keyword.value.elts:
                                    if isinstance(elt, ast.Constant):
                                        method = elt.value

                route = APIRoute(
                    method=method,
                    path=path,
                    handler_name=node.name,
                    params=func_flow.parameters,
                    db_operations=func_flow.db_operations,
                    control_flow=func_flow.control_flow,
                    line_no=node.lineno
                )
                self.api_routes.append(route)

    def _extract_condition(self, node: ast.AST) -> str:
        """Extract condition from if/while statement"""
        try:
            condition = self._extract_code(node)
            return condition[:50]  # Limit length
        except:
            return "condition"

    def _extract_code(self, node: ast.AST) -> str:
        """Extract code representation from AST node"""
        try:
            if isinstance(node, ast.Name):
                return node.id
            elif isinstance(node, ast.Attribute):
                value = self._extract_code(node.value)
                return f"{value}.{node.attr}"
            elif isinstance(node, ast.Call):
                func = self._extract_code(node.func)
                return f"{func}()"
            elif isinstance(node, ast.Constant):
                return repr(node.value)
            elif isinstance(node, ast.Compare):
                left = self._extract_code(node.left)
                # Convert operator types to their string representations
                op_symbols = []
                for op in node.ops:
                    if isinstance(op, ast.Eq):
                        op_symbols.append("==")
                    elif isinstance(op, ast.NotEq):
                        op_symbols.append("!=")
                    elif isinstance(op, ast.Lt):
                        op_symbols.append("<")
                    elif isinstance(op, ast.LtE):
                        op_symbols.append("<=")
                    elif isinstance(op, ast.Gt):
                        op_symbols.append(">")
                    elif isinstance(op, ast.GtE):
                        op_symbols.append(">=")
                    elif isinstance(op, ast.Is):
                        op_symbols.append("is")
                    elif isinstance(op, ast.IsNot):
                        op_symbols.append("is not")
                    elif isinstance(op, ast.In):
                        op_symbols.append("in")
                    elif isinstance(op, ast.NotIn):
                        op_symbols.append("not in")
                    else:
                        op_symbols.append(self._extract_code(op))
                
                comparators = [self._extract_code(c) for c in node.comparators]
                
                # Build the comparison string
                result = left
                for op_sym, comparator in zip(op_symbols, comparators):
                    result += f" {op_sym} {comparator}"
                return result
            else:
                return ast.unparse(node)
        except:
            return "expression"

    def _extract_return_type(self, node: ast.FunctionDef) -> Optional[str]:
        """Extract return type annotation"""
        if node.returns:
            return ast.unparse(node.returns)
        return None

    def _extract_table_name(self, operation_str: str) -> str:
        """Try to extract table name from operation string - case insensitive"""
        keywords = ['table', 'into', 'from', 'create', 'drop']
        operation_lower = operation_str.lower()
        
        for keyword in keywords:
            idx = operation_lower.find(keyword)
            if idx >= 0:
                # Found the keyword, get the remainder
                remainder = operation_str[idx + len(keyword):].strip()
                # Get next word
                parts = remainder.split()
                if parts:
                    return parts[0].strip('(').strip("'").strip('"')
        return ""

    def _extract_table_name_from_sql(self, sql_str: str) -> str:
        """Extract table name from SQL query"""
        sql_upper = sql_str.upper()
        
        if "INSERT INTO" in sql_upper:
            idx = sql_upper.find("INSERT INTO") + len("INSERT INTO")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        elif "CREATE TABLE" in sql_upper:
            idx = sql_upper.find("CREATE TABLE") + len("CREATE TABLE")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        elif "DROP TABLE" in sql_upper:
            idx = sql_upper.find("DROP TABLE") + len("DROP TABLE")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        elif "ALTER TABLE" in sql_upper:
            idx = sql_upper.find("ALTER TABLE") + len("ALTER TABLE")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        elif "FROM" in sql_upper:
            idx = sql_upper.find("FROM") + len("FROM")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        elif "UPDATE" in sql_upper:
            idx = sql_upper.find("UPDATE") + len("UPDATE")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        elif "DELETE FROM" in sql_upper:
            idx = sql_upper.find("DELETE FROM") + len("DELETE FROM")
            remainder = sql_str[idx:].strip()
            table = remainder.split()[0].strip("'`\"(")
            return table
        
        return ""
