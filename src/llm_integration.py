"""
LLM Integration module for analyzing code and generating diagram descriptions.
Supports Groq (free), OpenAI, and Anthropic providers.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod
import hashlib
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers"""

    @abstractmethod
    def analyze_code(self, code_content: str, analysis_type: str = "flow") -> str:
        """Analyze code and return diagram description"""
        pass

    @abstractmethod
    def generate_summary(self, code_analysis: Dict[str, Any]) -> str:
        """Generate a summary from code analysis"""
        pass


class GroqProvider(LLMProvider):
    """Groq integration - FREE models!"""

    def __init__(self, api_key: Optional[str] = None, model: str = "llama-3.3-70b-versatile", temperature: float = 0.3):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key not found. Set GROQ_API_KEY environment variable. Get free key at https://console.groq.com/")

        self.model = model
        self.temperature = temperature

        try:
            from langchain_groq import ChatGroq
            self.client = ChatGroq(api_key=self.api_key, model=self.model, temperature=temperature)
        except ImportError:
            raise ImportError("langchain-groq package not installed. Install with: pip install langchain-groq")

    def analyze_code(self, code_content: str, analysis_type: str = "flow") -> str:
        """Analyze code using Groq and return Mermaid diagram description"""

        prompts = {
            "flow": self._get_flow_prompt,
            "class": self._get_class_prompt,
            "sequence": self._get_sequence_prompt,
            "dependency": self._get_dependency_prompt
        }

        if analysis_type not in prompts:
            analysis_type = "flow"

        system_prompt = prompts[analysis_type]()

        try:
            from langchain.schema import HumanMessage, SystemMessage
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Analyze this Python code and generate the Mermaid diagram:\n\n```python\n{code_content}\n```")
            ]

            response = self.client.invoke(messages)
            return response.content.strip()

        except Exception as e:
            logger.error(f"Error calling Groq API: {e}")
            raise

    def generate_summary(self, code_analysis: Dict[str, Any]) -> str:
        """Generate a high-level summary of code architecture"""

        analysis_text = json.dumps(code_analysis, indent=2, default=str)

        try:
            from langchain.schema import HumanMessage, SystemMessage
            
            messages = [
                SystemMessage(content="You are an expert code architect. Analyze the provided code structure and provide a concise, insightful summary."),
                HumanMessage(content=f"Provide a high-level architecture summary for this code:\n\n{analysis_text}")
            ]

            response = self.client.invoke(messages)
            return response.content.strip()

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            raise

    @staticmethod
    def _get_flow_prompt() -> str:
        return """You are an expert in creating Mermaid flowchart diagrams from Python code.
        
Your task is to:
1. Analyze the Python code structure
2. Identify the main flow and logic
3. Create a Mermaid flowchart that visualizes the code flow
4. Include decision points, loops, and main operations

Return ONLY the Mermaid flowchart code, starting with 'flowchart' keyword.
Use proper Mermaid syntax and make the diagram clear and hierarchical.
Example format:
flowchart TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Process]
    B -->|No| D[Alternative]
    C --> E[End]"""

    @staticmethod
    def _get_class_prompt() -> str:
        return """You are an expert in creating Mermaid class diagrams from Python code.

Your task is to:
1. Analyze the Python classes and their relationships
2. Identify inheritance hierarchies
3. Map out class methods and properties
4. Create a Mermaid class diagram showing all relationships

Return ONLY the Mermaid class diagram code, starting with 'classDiagram' keyword.
Include class names, important methods, and inheritance relationships.
Example format:
classDiagram
    class Animal
    class Dog
    Animal <|-- Dog
    Dog : +bark()"""

    @staticmethod
    def _get_sequence_prompt() -> str:
        return """You are an expert in creating Mermaid sequence diagrams from Python code.

Your task is to:
1. Analyze the code interactions and function calls
2. Identify the sequence of operations
3. Map out method/function calls between components
4. Create a Mermaid sequence diagram showing the flow

Return ONLY the Mermaid sequence diagram code, starting with 'sequenceDiagram' keyword.
Show interactions between major components.
Example format:
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: Request
    Server-->>Client: Response"""

    @staticmethod
    def _get_dependency_prompt() -> str:
        return """You are an expert in analyzing Python code dependencies.

Your task is to:
1. Analyze imports and module dependencies
2. Identify dependency relationships
3. Create a Mermaid graph showing dependency structure
4. Highlight key modules and their connections

Return ONLY the Mermaid graph code, starting with 'graph' keyword.
Show modules as nodes and dependencies as edges.
Example format:
graph LR
    A[Module A] --> B[Module B]
    B --> C[Module C]"""


class OpenAIProvider(LLMProvider):
    """OpenAI integration using GPT models"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4-turbo", temperature: float = 0.3):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY environment variable.")

        self.model = model
        self.temperature = temperature

        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("OpenAI package not installed. Install with: pip install openai")

    def analyze_code(self, code_content: str, analysis_type: str = "flow") -> str:
        """Analyze code using GPT and return Mermaid diagram description"""

        prompts = {
            "flow": self._get_flow_prompt,
            "class": self._get_class_prompt,
            "sequence": self._get_sequence_prompt,
            "dependency": self._get_dependency_prompt
        }

        if analysis_type not in prompts:
            analysis_type = "flow"

        system_prompt = prompts[analysis_type]()

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": f"Analyze this Python code and generate the Mermaid diagram:\n\n```python\n{code_content}\n```"
                    }
                ],
                temperature=self.temperature,
                max_tokens=4096
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            raise

    def generate_summary(self, code_analysis: Dict[str, Any]) -> str:
        """Generate a high-level summary of code architecture"""

        analysis_text = json.dumps(code_analysis, indent=2, default=str)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert code architect. Analyze the provided code structure and provide a concise, insightful summary."
                    },
                    {
                        "role": "user",
                        "content": f"Provide a high-level architecture summary for this code:\n\n{analysis_text}"
                    }
                ],
                temperature=self.temperature,
                max_tokens=2000
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            raise

    @staticmethod
    def _get_flow_prompt() -> str:
        return """You are an expert in creating Mermaid flowchart diagrams from Python code.
        
Your task is to:
1. Analyze the Python code structure
2. Identify the main flow and logic
3. Create a Mermaid flowchart that visualizes the code flow
4. Include decision points, loops, and main operations

Return ONLY the Mermaid flowchart code, starting with 'flowchart' keyword.
Use proper Mermaid syntax and make the diagram clear and hierarchical.
Example format:
flowchart TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Process]
    B -->|No| D[Alternative]
    C --> E[End]"""

    @staticmethod
    def _get_class_prompt() -> str:
        return """You are an expert in creating Mermaid class diagrams from Python code.

Your task is to:
1. Analyze the Python classes and their relationships
2. Identify inheritance hierarchies
3. Map out class methods and properties
4. Create a Mermaid class diagram showing all relationships

Return ONLY the Mermaid class diagram code, starting with 'classDiagram' keyword.
Include class names, important methods, and inheritance relationships.
Example format:
classDiagram
    class Animal
    class Dog
    Animal <|-- Dog
    Dog : +bark()"""

    @staticmethod
    def _get_sequence_prompt() -> str:
        return """You are an expert in creating Mermaid sequence diagrams from Python code.

Your task is to:
1. Analyze the code interactions and function calls
2. Identify the sequence of operations
3. Map out method/function calls between components
4. Create a Mermaid sequence diagram showing the flow

Return ONLY the Mermaid sequence diagram code, starting with 'sequenceDiagram' keyword.
Show interactions between major components.
Example format:
sequenceDiagram
    participant Client
    participant Server
    Client->>Server: Request
    Server-->>Client: Response"""

    @staticmethod
    def _get_dependency_prompt() -> str:
        return """You are an expert in analyzing Python code dependencies.

Your task is to:
1. Analyze imports and module dependencies
2. Identify dependency relationships
3. Create a Mermaid graph showing dependency structure
4. Highlight key modules and their connections

Return ONLY the Mermaid graph code, starting with 'graph' keyword.
Show modules as nodes and dependencies as edges.
Example format:
graph LR
    A[Module A] --> B[Module B]
    B --> C[Module C]"""


class AnthropicProvider(LLMProvider):
    """Anthropic Claude integration"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet-20240229", temperature: float = 0.3):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable.")

        self.model = model
        self.temperature = temperature

        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=self.api_key)
        except ImportError:
            raise ImportError("Anthropic package not installed. Install with: pip install anthropic")

    def analyze_code(self, code_content: str, analysis_type: str = "flow") -> str:
        """Analyze code using Claude and return Mermaid diagram description"""

        system_message = f"You are an expert code architect specializing in creating {analysis_type} diagrams."

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_message,
                messages=[
                    {
                        "role": "user",
                        "content": f"Analyze this Python code and generate a Mermaid {analysis_type} diagram:\n\n```python\n{code_content}\n```\n\nReturn ONLY the Mermaid diagram code."
                    }
                ]
            )

            return message.content[0].text.strip()

        except Exception as e:
            logger.error(f"Error calling Anthropic API: {e}")
            raise

    def generate_summary(self, code_analysis: Dict[str, Any]) -> str:
        """Generate a high-level summary of code architecture"""

        analysis_text = json.dumps(code_analysis, indent=2, default=str)

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                system="You are an expert code architect. Analyze code structure and provide concise summaries.",
                messages=[
                    {
                        "role": "user",
                        "content": f"Provide a high-level architecture summary:\n\n{analysis_text}"
                    }
                ]
            )

            return message.content[0].text.strip()

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            raise


class CachedLLMProvider:
    """Wrapper for caching LLM responses"""

    def __init__(self, provider: LLMProvider, cache_dir: str = "./cache", ttl_hours: int = 24):
        self.provider = provider
        self.cache_dir = cache_dir
        self.ttl = timedelta(hours=ttl_hours)

        os.makedirs(cache_dir, exist_ok=True)

    def _get_cache_key(self, content: str, analysis_type: str) -> str:
        """Generate cache key from content hash"""
        combined = f"{content}:{analysis_type}"
        return hashlib.md5(combined.encode()).hexdigest()

    def _get_cache_path(self, cache_key: str) -> str:
        """Get cache file path"""
        return os.path.join(self.cache_dir, f"{cache_key}.json")

    def _is_cache_valid(self, cache_path: str) -> bool:
        """Check if cache is still valid"""
        if not os.path.exists(cache_path):
            return False

        file_time = datetime.fromtimestamp(os.path.getmtime(cache_path))
        return datetime.now() - file_time < self.ttl

    def analyze_code(self, code_content: str, analysis_type: str = "flow") -> str:
        """Analyze code with caching"""
        cache_key = self._get_cache_key(code_content, analysis_type)
        cache_path = self._get_cache_path(cache_key)

        if self._is_cache_valid(cache_path):
            try:
                with open(cache_path, 'r') as f:
                    data = json.load(f)
                    logger.info(f"Using cached result for {analysis_type}")
                    return data['result']
            except Exception as e:
                logger.warning(f"Error reading cache: {e}")

        result = self.provider.analyze_code(code_content, analysis_type)

        try:
            with open(cache_path, 'w') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'analysis_type': analysis_type,
                    'result': result
                }, f)
        except Exception as e:
            logger.warning(f"Error writing cache: {e}")

        return result

    def generate_summary(self, code_analysis: Dict[str, Any]) -> str:
        """Generate summary with caching"""
        analysis_key = json.dumps(code_analysis, sort_keys=True, default=str)
        cache_key = hashlib.md5(f"summary:{analysis_key}".encode()).hexdigest()
        cache_path = self._get_cache_path(cache_key)

        if self._is_cache_valid(cache_path):
            try:
                with open(cache_path, 'r') as f:
                    data = json.load(f)
                    logger.info("Using cached summary")
                    return data['result']
            except Exception as e:
                logger.warning(f"Error reading cache: {e}")

        result = self.provider.generate_summary(code_analysis)

        try:
            with open(cache_path, 'w') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'result': result
                }, f)
        except Exception as e:
            logger.warning(f"Error writing cache: {e}")

        return result
