"""
Helper functions and tool definitions for the DeepAgents Math Assistant.
"""

import os
import re
from datetime import datetime
from langchain_core.tools import tool

from prompts import CRITIQUE_TEMPLATE

# Path to plan file
PLAN_FILE = "plan.md"

# Global variable to track todos
_current_todos = []


# ============================================================================
# PLAN FILE MANAGEMENT
# ============================================================================

def delete_plan_file():
    """Delete the plan.md file to start fresh."""
    global _current_todos
    if os.path.exists(PLAN_FILE):
        os.remove(PLAN_FILE)
    _current_todos = []


def write_plan_to_file(todos: list, query: str = "", results: list = None):
    """Write the plan to plan.md file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    content = f"# Agent Plan\n\n"
    content += f"**Generated:** {timestamp}\n\n"
    if query:
        content += f"**Query:** {query}\n\n"
    content += "## To-Do List\n\n"
    
    for i, todo in enumerate(todos, 1):
        status = todo.get("status", "pending")
        task = todo.get("task", str(todo))
        result = todo.get("result", "")
        if status == "completed":
            content += f"- [x] {i}. {task}"
            if result:
                content += f" → **Result:** {result}"
            content += "\n"
        else:
            content += f"- [ ] {i}. {task}\n"
    
    # Add results section if there are any
    if results:
        content += "\n## Execution Results\n\n"
        for i, result in enumerate(results, 1):
            content += f"{i}. {result}\n"
    
    with open(PLAN_FILE, "w") as f:
        f.write(content)
    
    return content


def read_plan_from_file() -> list:
    """Read the current plan from plan.md file."""
    global _current_todos
    if not os.path.exists(PLAN_FILE):
        return []
    
    todos = []
    with open(PLAN_FILE, "r") as f:
        content = f.read()
    
    # Parse the markdown checkboxes
    for line in content.split("\n"):
        # Match lines like "- [x] 1. Task" or "- [ ] 1. Task"
        match = re.match(r"- \[(x| )\] \d+\. (.+?)(?:\s*→\s*\*\*Result:\*\*\s*(.+))?$", line)
        if match:
            completed = match.group(1) == "x"
            task = match.group(2).strip()
            result = match.group(3).strip() if match.group(3) else ""
            todos.append({
                "task": task,
                "status": "completed" if completed else "pending",
                "result": result
            })
    
    _current_todos = todos
    return todos


def get_current_todos() -> list:
    """Get the current todos list."""
    global _current_todos
    return _current_todos


def set_current_todos(todos: list):
    """Set the current todos list."""
    global _current_todos
    _current_todos = todos


# ============================================================================
# TOOL DEFINITIONS
# ============================================================================

@tool
def create_plan(steps: list[str]) -> str:
    """Create a step-by-step plan for solving the problem.
    
    IMPORTANT: You MUST call this tool FIRST before doing any calculations.
    YOu need to call this tool in case an item in the plan has changed.
    This creates a plan or updates a plan that will be tracked and displayed to the user.
    The plan is saved to plan.md for tracking.
    
    Args:
        steps: A list of steps to complete the task. Each step should be a clear, actionable item.
        
    Returns:
        Confirmation that the plan was created and saved to plan.md
    """
    global _current_todos
    _current_todos = [{"task": step, "status": "pending", "result": ""} for step in steps]
    
    # Write to file
    write_plan_to_file(_current_todos)
    
    plan_text = "\n".join([f"{i}. {step}" for i, step in enumerate(steps, 1)])
    return f"Plan created and saved to plan.md with {len(steps)} steps:\n{plan_text}\n\nNow execute each step. After each step, call mark_step_complete with the step number and result."


@tool
def read_plan() -> str:
    """Read the current plan from plan.md file.
    
    Use this to check the current state of the plan and see which steps are pending or completed.
    
    Returns:
        The current plan with status of each step
    """
    todos = read_plan_from_file()
    if not todos:
        return "No plan exists yet. Create one using create_plan first."
    
    plan_text = "Current Plan:\n"
    for i, todo in enumerate(todos, 1):
        status = "✅" if todo["status"] == "completed" else "⏳"
        plan_text += f"{status} {i}. {todo['task']}"
        if todo.get("result"):
            plan_text += f" → {todo['result']}"
        plan_text += "\n"
    
    pending = sum(1 for t in todos if t["status"] == "pending")
    completed = sum(1 for t in todos if t["status"] == "completed")
    plan_text += f"\nProgress: {completed}/{len(todos)} steps completed, {pending} pending."
    
    return plan_text


@tool
def mark_step_complete(step_number: int, result: str = "") -> str:
    """Mark a step in the plan as completed and record the result.
    
    IMPORTANT: Call this after successfully completing each step in your plan, that is the critique tool was able to verify the result.
    This updates plan.md with the completion status and result.
    
    Args:
        step_number: The step number to mark as complete (1-indexed)
        result: The result or output of completing this step (e.g., "8" for an addition)
        
    Returns:
        Confirmation that the step was marked complete in plan.md
    """
    global _current_todos
    if not _current_todos:
        read_plan_from_file()
    
    if 1 <= step_number <= len(_current_todos):
        _current_todos[step_number - 1]["status"] = "completed"
        _current_todos[step_number - 1]["result"] = result
        write_plan_to_file(_current_todos)
        
        # Check remaining steps
        pending = sum(1 for t in _current_todos if t["status"] == "pending")
        task = _current_todos[step_number - 1]['task']
        
        if pending == 0:
            return f"✅ Step {step_number} completed: {task} → {result}\n\n🎉 All steps completed! Provide the final answer."
        else:
            return f"✅ Step {step_number} completed: {task} → {result}\n\n{pending} step(s) remaining. Continue with the next step."
    
    return f"Invalid step number: {step_number}. Plan has {len(_current_todos)} steps."


@tool
def update_plan(new_steps: list[str], reason: str = "") -> str:
    """Update the plan with new or modified steps based on preliminary results.
    
    Use this when you need to adjust the plan based on what you've learned.
    CRITICAL: Completed steps must be preserved, and new steps are added.
    
    Args:
        new_steps: The new list of steps (can include modifications)
        reason: Why the plan is being updated
        
    Returns:
        Confirmation that the plan was updated in plan.md
    """
    global _current_todos
    
    # Preserve completed steps and their results
    completed_steps = [t for t in _current_todos if t["status"] == "completed"]
    
    # Create new todos list
    new_todos = []
    for step in new_steps:
        # Check if this step was already completed
        existing = next((t for t in completed_steps if t["task"] == step), None)
        if existing:
            new_todos.append(existing)
        else:
            new_todos.append({"task": step, "status": "pending", "result": ""})
    
    _current_todos = new_todos
    write_plan_to_file(_current_todos)
    
    plan_text = "\n".join([f"{i}. {step}" for i, step in enumerate(new_steps, 1)])
    update_msg = f"Plan updated in plan.md"
    if reason:
        update_msg += f" (Reason: {reason})"
    update_msg += f":\n{plan_text}\n\nContinue executing the pending steps."
    
    return update_msg


@tool
def add(a: float, b: float) -> float:
    """Add two numbers together.
    
    Args:
        a: First number
        b: Second number
        
    Returns:
        The sum of a and b
    """
    result = a + b
    return f"The sum of {a} + {b} = {result}"


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers together.
    
    Args:
        a: First number
        b: Second number
        
    Returns:
        The product of a and b
    """
    result = a * b
    return f"The product of {a} × {b} = {result}"


@tool
def critique(plan: str, current_progress: str, result: str) -> str:
    """Critique the current progress against the original plan.
    
    This tool evaluates whether the agent is following the plan correctly, got the correct conclusions
    and provides feedback on the quality of the work.
    
    Args:
        plan: The original plan that was created
        current_progress: Description of what has been done so far
        result: The current result or answer
        
    Returns:
        A critique of the progress and suggestions for improvement
    """
    return CRITIQUE_TEMPLATE.format(
        plan=plan,
        current_progress=current_progress,
        result=result
    )


# List of all available tools
ALL_TOOLS = [create_plan, read_plan, mark_step_complete, update_plan, add, multiply, critique]
