# Basic DeepAgents Test App

A demonstration of the **deepagents** framework with a Streamlit UI, using a local Ollama LLM.

## Features

This app implements a math assistant agent with:

- **📋 Planner**: Creates step-by-step plans before solving problems using the built-in `write_todos` tool
- **🔧 Tools**: Two basic math tools:
  - `add(a, b)` - Addition operation
  - `multiply(a, b)` - Multiplication operation
- **🔍 Critique**: A critique tool that verifies the agent's work against the original plan
- **🤖 Main Agent**: Orchestrates tool calls and follows the plan

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DeepAgents Framework                      │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│  │   Planner   │───▶│ Main Agent  │───▶│  Critique   │     │
│  │ (write_todos)│    │             │    │   Tool      │     │
│  └─────────────┘    └──────┬──────┘    └─────────────┘     │
│                            │                                 │
│                    ┌───────┴───────┐                        │
│                    │               │                        │
│               ┌────▼────┐    ┌────▼────┐                   │
│               │   Add   │    │Multiply │                   │
│               │  Tool   │    │  Tool   │                   │
│               └─────────┘    └─────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

## Requirements

- Python >= 3.11
- [Ollama](https://ollama.ai/) installed and running locally
- The `gpt-oss:20b` model pulled in Ollama

## Installation

1. **Install uv** (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Clone/navigate to the project directory**:
   ```bash
   cd basic_deepagents_test
   ```

3. **Create virtual environment and install dependencies**:
   ```bash
   uv venv
   source .venv/bin/activate  # On Linux/Mac
   # or .venv\Scripts\activate on Windows
   uv pip install -e .
   ```

4. **Ensure Ollama is running with the required model**:
   ```bash
   # Start Ollama (if not running)
   ollama serve
   
   # Pull the model (in another terminal)
   ollama pull gpt-oss:20b
   ```

## Running the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Usage

1. Enter a math problem in the chat input, for example:
   - "Calculate (5 + 3) × 4"
   - "What is 12 + 8, then multiply by 3?"
   - "Add 15 and 25, then multiply the result by 2"

2. The agent will:
   - Create a plan using the built-in todo list
   - Execute each step using the add/multiply tools
   - Use the critique tool to verify the work
   - Provide the final answer

3. View the execution steps in the right panel to see:
   - Tool calls and their arguments
   - Tool results
   - The agent's reasoning process

## Example Workflow

For the query "Calculate (5 + 3) × 4":

1. **Planning Phase**: Agent creates a todo list:
   - Step 1: Add 5 and 3
   - Step 2: Multiply result by 4

2. **Execution Phase**:
   - Calls `add(5, 3)` → Returns 8
   - Calls `multiply(8, 4)` → Returns 32

3. **Critique Phase**:
   - Calls `critique()` to verify work matches plan

4. **Final Answer**: "The result is 32"

## Project Structure

```
basic_deepagents_test/
├── app.py              # Main Streamlit application
├── pyproject.toml      # Project dependencies (uv/pip)
├── README.md           # This file
└── SPEC.md             # Original specification
```

## Customization

### Changing the LLM Model

Edit `app.py` and modify the `create_math_agent()` function:

```python
model = ChatOllama(
    model="your-model-name",  # Change this
    temperature=0.0,
)
```

### Adding New Tools

Add new tools using the `@tool` decorator:

```python
@tool
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return f"The difference of {a} - {b} = {a - b}"
```

Then add the tool to the agent:

```python
agent = create_deep_agent(
    model=model,
    tools=[add, multiply, subtract, critique],  # Add here
    ...
)
```

## Troubleshooting

### "Connection refused" error
- Ensure Ollama is running: `ollama serve`

### Model not found
- Pull the model: `ollama pull qwen3:14b`

### Import errors
- Ensure dependencies are installed: `uv pip install -e .`

## References

- [DeepAgents Documentation](https://docs.langchain.com/oss/python/deepagents/overview)
- [DeepAgents GitHub](https://github.com/langchain-ai/deepagents)
- [DeepAgents Quickstarts](https://github.com/langchain-ai/deepagents-quickstarts)
- [Ollama](https://ollama.ai/)
