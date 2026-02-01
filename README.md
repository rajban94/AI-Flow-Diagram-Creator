# AIFlowDiagram: LLM-Based Python Codebase to Mermaid Converter

A robust, production-ready solution that leverages Large Language Models (LLM) to automatically generate Mermaid diagrams from Python codebases. Visualize your code architecture, flow, class relationships, and dependencies with AI-powered intelligence.

## Features

✨ **Core Capabilities**
- 🤖 **LLM-Powered Analysis**: Uses GPT-4 or Claude to intelligently analyze Python code
- 📊 **Multiple Diagram Types**:
  - Flowchart diagrams for code flow visualization
  - Class diagrams for OOP structures
  - Dependency graphs for module relationships
  - Sequence diagrams for interactions
  - Architecture overviews for entire projects

- 🚀 **Static Analysis**: Generate diagrams without LLM (fast & free)
- 💾 **Smart Caching**: Cache LLM responses to reduce API costs
- 🔧 **Flexible Configuration**: YAML-based config for all settings
- 📁 **Batch Processing**: Analyze entire directories and projects
- 🎯 **Accurate Parsing**: AST-based Python code analysis
- 📤 **Multiple Export Formats**: Markdown, HTML, Mermaid (.mmd)

## Installation

### Prerequisites
- Python 3.9+
- pip or poetry

### Quick Start

```bash
# Clone or download the project
cd AIFlowDiagram

# Install dependencies
pip install -r requirements.txt

# (Optional) Set up API keys for LLM features
export OPENAI_API_KEY='your-openai-key'
# or
export ANTHROPIC_API_KEY='your-anthropic-key'
```

### Dependencies
- **openai**: GPT integration
- **python-dotenv**: Environment variable management
- **pydantic**: Data validation
- **networkx**: Graph analysis
- **colorama**: Colored terminal output
- **PyYAML**: Configuration management

## Quick Usage

### Basic Command Line Usage

```bash
# Analyze a single file
python main.py --file mycode.py

# Analyze a directory
python main.py --directory ./src

# Generate with LLM analysis
python main.py --file mycode.py --llm openai

# Export as HTML
python main.py --file mycode.py --format html --output ./diagrams

# Generate project overview
python main.py --overview ./project

# View all options
python main.py --help
```

### Programmatic Usage

```python
from src.orchestrator import AIFlowDiagram, AnalysisMode

# Initialize
diagram_engine = AIFlowDiagram(llm_provider="openai", use_cache=True)

# Analyze file
result = diagram_engine.generate_diagram(
    "path/to/file.py",
    diagram_type=AnalysisMode.AUTOMATIC,
    use_llm=True
)

# Export diagrams
exported = diagram_engine.export_diagrams(
    result["diagrams"],
    "./output",
    format_type="html"
)

# Generate project overview
overview = diagram_engine.generate_project_overview("./src")
```

## Architecture

```
AIFlowDiagram/
├── src/
│   ├── __init__.py              # Package exports
│   ├── code_analyzer.py         # Python AST analysis
│   ├── llm_integration.py       # LLM provider integration
│   ├── mermaid_generator.py     # Diagram generation
│   ├── orchestrator.py          # Main orchestration
│   └── config_utils.py          # Configuration utilities
├── config/
│   └── config.yaml              # Configuration file
├── examples/
│   ├── example1_simple_analysis.py
│   ├── example2_directory_analysis.py
│   └── example3_llm_analysis.py
├── tests/
│   └── test_*.py                # Unit tests
├── main.py                      # CLI entry point
├── requirements.txt             # Dependencies
└── README.md                    # This file
```

## Components

### 1. Code Analyzer (`code_analyzer.py`)
Parses Python code using AST (Abstract Syntax Tree) to extract:
- Class definitions with inheritance
- Function signatures
- Import statements
- Code complexity metrics
- Docstrings and type hints

**Example:**
```python
from src.code_analyzer import CodeAnalyzer

analyzer = CodeAnalyzer(include_docstrings=True)
analysis = analyzer.analyze_file("mycode.py")

print(f"Classes: {len(analysis.classes)}")
print(f"Functions: {len(analysis.functions)}")
print(f"Complexity: {analysis.complexity_score}")
```

### 2. LLM Integration (`llm_integration.py`)
Supports multiple LLM providers:
- **OpenAI**: GPT-4, GPT-3.5-turbo
- **Anthropic**: Claude models
- **Extensible**: Easy to add more providers

Features:
- Response caching to reduce costs
- Multiple analysis types (flow, class, sequence)
- Automatic prompt optimization
- Error handling and retry logic

**Example:**
```python
from src.llm_integration import OpenAIProvider, CachedLLMProvider

provider = OpenAIProvider(model="gpt-4-turbo")
cached = CachedLLMProvider(provider, cache_dir="./cache")

diagram = cached.analyze_code(code_content, "flow")
```

### 3. Mermaid Generator (`mermaid_generator.py`)
Generates multiple diagram types:
- **Flowchart**: Control flow and logic
- **Class Diagram**: OOP relationships
- **Graph**: Dependency relationships
- **Sequence**: Interaction flow

Features:
- Syntax validation
- Export to Markdown/HTML
- Architecture overview
- Customizable styling

**Example:**
```python
from src.mermaid_generator import MermaidGenerator, DiagramType

generator = MermaidGenerator(diagram_type=DiagramType.CLASS_DIAGRAM)
diagram = generator.generate_from_analysis(file_analysis)
```

### 4. Orchestrator (`orchestrator.py`)
Main controller that coordinates all components:
- File/directory analysis
- Diagram generation (LLM + static)
- Project overviews
- Batch processing
- Export management

**Example:**
```python
from src.orchestrator import AIFlowDiagram

engine = AIFlowDiagram(llm_provider="openai")
overview = engine.generate_project_overview("./src")
```

## Configuration

Edit `config/config.yaml` to customize:

```yaml
llm:
  provider: "openai"           # openai or anthropic
  model: "gpt-4-turbo"
  temperature: 0.3             # Lower = more consistent
  max_tokens: 4096

analysis:
  include_docstrings: true
  include_type_hints: true
  analyze_imports: true

diagram:
  format: "flowchart"          # Default diagram type
  direction: "TB"              # LR, TB, BT, RL
  include_private_methods: false
  max_nodes: 100

cache:
  enabled: true
  ttl_hours: 24
  directory: "./cache"

output:
  directory: "./output"
  format: "md"                 # md, mmd, svg, html

logging:
  level: "INFO"
  file: "./logs/aiflowdiagram.log"
```

## Usage Examples

### Example 1: Simple File Analysis
```bash
python examples/example1_simple_analysis.py
```
Generates flowchart, class diagram, and dependency graph for a Python file.

### Example 2: Directory Analysis
```bash
python examples/example2_directory_analysis.py
```
Analyzes entire directory structure and generates architecture overview.

### Example 3: LLM-Powered Analysis
```bash
python examples/example3_llm_analysis.py
```
Uses OpenAI/Anthropic to intelligently analyze complex code patterns.

## CLI Usage

### Help
```bash
python main.py --help
```

### Examples

**Analyze Single File:**
```bash
python main.py --file src/utils.py
```

**Analyze Directory:**
```bash
python main.py --directory ./src --diagram-type class
```

**Project Overview with LLM:**
```bash
python main.py --overview ./project --llm openai --format html
```

**Batch Processing:**
```bash
python main.py --directory ./codebase --llm openai --output ./diagrams
```

**Without Cache:**
```bash
python main.py --file mycode.py --llm openai --no-cache
```

## Output Examples

### Generated Mermaid Diagram
```mermaid
graph TD
    A[File Analysis] --> B[Classes]
    B --> C[Class: User]
    B --> D[Class: Admin]
    A --> E[Functions]
    E --> F[authenticate]
    E --> G[create_user]
    D -.inheritance.- C
```

### Exported Markdown
```markdown
# Class Diagram

\`\`\`mermaid
classDiagram
    class User {
        +name: str
        +email: str
        +to_dict()
    }
    class Admin {
        +role: str
    }
    User <|-- Admin
\`\`\`
```

## API Reference

### AIFlowDiagram Class

```python
class AIFlowDiagram:
    def __init__(self, llm_provider="openai", llm_model=None, use_cache=True)
    def analyze_file(file_path: str) -> Dict
    def analyze_directory(directory_path: str, recursive=True) -> Dict
    def generate_diagram(file_path: str, diagram_type=AUTO, use_llm=True) -> Dict
    def generate_project_overview(directory_path: str) -> Dict
    def export_diagrams(diagrams: Dict, output_dir: str, format_type: str) -> List[str]
    def batch_process(directory_path: str, pattern: str) -> Dict
```

### CodeAnalyzer Class

```python
class CodeAnalyzer:
    def analyze_file(file_path: str) -> FileAnalysis
    def analyze_directory(directory_path: str, recursive=True) -> Dict[str, FileAnalysis]
    def get_call_graph() -> Dict[str, List[str]]
    def get_dependency_graph() -> Dict[str, List[str]]
```

### MermaidGenerator Class

```python
class MermaidGenerator:
    def generate_from_analysis(analysis: FileAnalysis) -> str
    def generate_from_llm_output(llm_output: str) -> str
    def generate_architecture_overview(file_analyses: Dict) -> str
```

## Environment Variables

```bash
# Groq API Key (for Groq models)
export GROQ_API_KEY="gsk-..."

# OpenAI API Key (for GPT models)
export OPENAI_API_KEY="sk-..."

# Anthropic API Key (for Claude models)
export ANTHROPIC_API_KEY="sk-ant-..."

# Logging level
export LOG_LEVEL="INFO"

# Cache directory
export CACHE_DIR="./cache"
```

## Performance Tips

1. **Use Caching**: Enable LLM response caching to reduce API costs by 70-80%
2. **Batch Processing**: Process multiple files in one run
3. **Static Analysis**: Use `use_llm=False` for quick analysis without API calls
4. **Model Selection**: Use GPT-3.5-turbo for speed, GPT-4 for accuracy
5. **Code Filtering**: Exclude test files and __pycache__ directories

## Cost Optimization

- **Cache responses**: Reduces repeated API calls
- **Use cheaper models**: GPT-3.5-turbo is ~10x cheaper than GPT-4
- **Batch analysis**: Process multiple files in one session
- **Static diagrams**: Free alternative without LLM

## Troubleshooting

### API Key Not Found
```
ValueError: OpenAI API key not found
```
**Solution**: Set environment variable
```bash
export OPENAI_API_KEY='your-key'
```

### Rate Limiting
```
RateLimitError: Rate limit exceeded
```
**Solution**: 
- Add delay between requests
- Enable caching
- Use cheaper model (GPT-3.5-turbo)

### Invalid Mermaid Syntax
```
MermaidValidationError: Invalid diagram type
```
**Solution**: Check diagram type is valid (flowchart, classDiagram, etc.)

### Out of Memory
**Solution**: Process large codebases in smaller batches

## Testing

Run tests to verify functionality:

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_analyzer.py

# Run with coverage
python -m pytest --cov=src tests/
```

## Contributing

Contributions are welcome! Areas for improvement:
- Additional LLM providers (Cohere, Hugging Face)
- More diagram types (state machines, ERD)
- Better code parsing (decorators, context managers)
- Performance optimizations
- More export formats (SVG, PDF)

## Limitations

1. **File Size**: Max 10MB per file (configurable)
2. **Complexity**: Very complex code may produce cluttered diagrams
3. **Python 3.9+**: Requires Python 3.9 or higher
4. **LLM Accuracy**: Depends on LLM model quality and code clarity
5. **API Costs**: OpenAI/Anthropic usage incurs costs

## Future Enhancements

- 🔄 Support for other languages (JavaScript, Java, Go)
- 📱 Web UI for interactive diagram editing
- 🔗 Integration with GitHub/GitLab
- 🎨 Custom themes and styling
- 📈 Metrics and statistics dashboard
- 🤝 Team collaboration features
- 📦 VS Code extension

## License

MIT License - See LICENSE file for details

## Support

- 📧 Email: support@aiflowdiagram.dev
- 🐛 Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions

## Changelog

### v1.0.0 (Initial Release)
- Core code analysis engine
- LLM integration (OpenAI, Anthropic)
- Multiple diagram types
- Caching system
- CLI interface
- HTML/Markdown export
- Project overview generation
