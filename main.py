"""
Entry point for AIFlowDiagram CLI and examples.
"""

import argparse
import logging
import sys
from pathlib import Path

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from src.orchestrator import AIFlowDiagram, AnalysisMode
from src.config_utils import Logger, ConfigLoader, FileUtils


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AIFlowDiagram: LLM-based Python codebase to Mermaid diagram generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze with FREE Groq (no API costs!)
  python main.py --file mycode.py
  
  # Explicit Groq usage
  python main.py --file mycode.py --llm groq
  
  # Using OpenAI (requires API key)
  python main.py --file mycode.py --llm openai
  
  # Analyze directory
  python main.py --directory ./src
  
  # Export as HTML
  python main.py --file mycode.py --format html --output ./diagrams
  
  # Project overview
  python main.py --overview ./project
        """
    )

    parser.add_argument("--file", "-f", help="Path to Python file to analyze")
    parser.add_argument("--directory", "-d", help="Path to directory to analyze")
    parser.add_argument("--overview", "-o", help="Generate project overview")
    parser.add_argument("--comprehensive", "-c", help="Generate comprehensive system analysis with all diagrams")
    # parser.add_argument(
    #     "--comprehensive", "-c",
    #     nargs='?',
    #     default="C:\\Users\\RISHAV\\Documents\\recruitmentProcessWebApp",
    #     help="Generate comprehensive system analysis with all diagrams (optionally specify directory path)"
    # )
    parser.add_argument("--llm", choices=["groq", "openai", "anthropic"], default="groq",
                       help="LLM provider to use (default: groq - FREE!)")
    parser.add_argument("--format", choices=["markdown", "html", "mmd"], default="markdown",
                       help="Output format (default: markdown)")
    parser.add_argument("--output", default="./output", help="Output directory")
    parser.add_argument("--diagram-type", choices=["auto", "flow", "class", "sequence", "dependency"],
                       default="auto", help="Type of diagram to generate")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], default="INFO",
                       help="Logging level")
    parser.add_argument("--no-cache", action="store_true", help="Disable LLM response caching")

    args = parser.parse_args()

    # Setup logging
    logger = Logger.setup(log_level=args.log_level)

    # Validate arguments
    if not any([args.file, args.directory, args.overview, args.comprehensive]):
        parser.print_help()
        sys.exit(1)

    try:
        # Initialize AIFlowDiagram
        use_llm = True  # Always use LLM by default (Groq is free)
        llm_provider = args.llm or "groq"

        diagram_engine = AIFlowDiagram(
            llm_provider=llm_provider,
            use_cache=not args.no_cache
        )

        logger.info("AIFlowDiagram initialized successfully")

        # Process based on arguments
        if args.comprehensive:
            process_comprehensive(diagram_engine, args, logger)

        elif args.file:
            process_file(diagram_engine, args, logger)

        elif args.directory:
            process_directory(diagram_engine, args, logger)

        elif args.overview:
            process_overview(diagram_engine, args, logger)

    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        sys.exit(0)

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


def process_file(diagram_engine: AIFlowDiagram, args, logger):
    """Process single file"""
    file_path = Path(args.file)

    if not file_path.exists():
        logger.error(f"File not found: {args.file}")
        sys.exit(1)

    if not file_path.suffix == ".py":
        logger.error(f"Not a Python file: {args.file}")
        sys.exit(1)

    logger.info(f"Processing file: {args.file}")

    # Map diagram type
    diagram_type_map = {
        "auto": AnalysisMode.AUTOMATIC,
        "flow": AnalysisMode.FLOWCHART,
        "class": AnalysisMode.CLASS_DIAGRAM,
        "sequence": AnalysisMode.SEQUENCE,
        "dependency": AnalysisMode.DEPENDENCY
    }

    result = diagram_engine.generate_diagram(
        str(file_path),
        diagram_type=diagram_type_map[args.diagram_type],
        use_llm=True  # Always enabled (Groq is free)
    )

    # Export diagrams
    output_dir = FileUtils.ensure_dir(args.output)
    exported = diagram_engine.export_diagrams(
        result["diagrams"],
        output_dir,
        format_type=args.format
    )

    logger.info(f"Generated {len(exported)} diagrams")

    for diagram_file in exported:
        logger.info(f"  - {diagram_file}")

    # Print summary
    print(f"\n✓ Analysis complete for {result['file']}")
    print(f"  Diagrams: {len(result['diagrams'])}")
    print(f"  Output: {output_dir}\n")


def process_directory(diagram_engine: AIFlowDiagram, args, logger):
    """Process directory"""
    dir_path = Path(args.directory)

    if not dir_path.exists():
        logger.error(f"Directory not found: {args.directory}")
        sys.exit(1)

    logger.info(f"Processing directory: {args.directory}")

    result = diagram_engine.analyze_directory(str(dir_path))

    print(f"\n✓ Directory analysis complete")
    print(f"  Total files: {result['total_files']}")

    for file, stats in list(result['files'].items())[:10]:
        print(f"  - {Path(file).name}: {stats['classes']} classes, {stats['functions']} functions")


def process_overview(diagram_engine: AIFlowDiagram, args, logger):
    """Generate project overview"""
    dir_path = Path(args.overview)

    if not dir_path.exists():
        logger.error(f"Directory not found: {args.overview}")
        sys.exit(1)

    logger.info(f"Generating overview for: {args.overview}")

    result = diagram_engine.generate_project_overview(str(dir_path))

    # Export overview diagram
    output_dir = FileUtils.ensure_dir(args.output)
    overview_data = {
        "architecture": {
            "diagram": result["architecture_diagram"]
        }
    }

    exported = diagram_engine.export_diagrams(overview_data, output_dir, args.format)

    print(f"\n✓ Project overview generated")
    print(f"  Total files: {result['analysis']['total_files']}")
    print(f"  Total classes: {result['analysis']['total_classes']}")
    print(f"  Total functions: {result['analysis']['total_functions']}")
    print(f"\n📊 Architecture Diagram:")
    print(f"  Output: {exported[0]}")

    if result['summary']:
        print(f"\n📝 Summary:")
        print(f"  {result['summary'][:200]}...\n")


def process_comprehensive(diagram_engine: AIFlowDiagram, args, logger):
    """Process comprehensive system analysis"""
    from src.comprehensive_analyzer import ComprehensiveAnalyzer
    from pathlib import Path
    
    directory_path = Path(args.comprehensive)
    
    if not directory_path.exists():
        logger.error(f"Directory not found: {args.comprehensive}")
        sys.exit(1)

    if not directory_path.is_dir():
        logger.error(f"Not a directory: {args.comprehensive}")
        sys.exit(1)

    logger.info(f"Generating comprehensive system analysis for: {args.comprehensive}")

    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Use comprehensive analyzer
        analyzer = ComprehensiveAnalyzer(diagram_engine.llm)
        
        # Generate comprehensive markdown
        markdown_content = analyzer.generate_comprehensive_markdown(str(directory_path))
        
        # Save markdown file
        markdown_file = output_dir / "COMPREHENSIVE_ANALYSIS.md"
        markdown_file.write_text(markdown_content)
        
        print(f"\n✓ Comprehensive system analysis generated")
        print(f"  Output: {markdown_file}")
        print(f"\n📊 Analysis includes:")
        print(f"  ✓ System Overview Diagram")
        print(f"  ✓ Workflows & Processes")
        print(f"  ✓ Data Flow Architecture")
        print(f"  ✓ Component Architecture")
        print(f"  ✓ State Machines & Transitions")
        print(f"  ✓ End-to-End User Journeys")
        print(f"\n📁 View the generated markdown file for complete analysis.\n")

    except Exception as e:
        logger.error(f"Error generating comprehensive analysis: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
