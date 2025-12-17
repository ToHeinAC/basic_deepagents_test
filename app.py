"""
Basic DeepAgents Test App with Streamlit UI

This app demonstrates a deepagents-based agent with:
- A planner (based on the initial query)
- A main agent that orchestrates tool calls
- Two basic tools: Addition and Multiplication
- A critique tool that checks if the plan is followed

Uses local Ollama LLM
"""

import streamlit as st
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from deepagents import create_deep_agent

from helper import (
    ALL_TOOLS,
    write_plan_to_file,
    delete_plan_file,
)
from prompts import (
    MATH_AGENT_SYSTEM_PROMPT,
    APP_DESCRIPTION,
    ABOUT_TEXT,
    EXAMPLE_QUERIES,
)


# ============================================================================
# CONFIGURATION
# ============================================================================

AVAILABLE_MODELS = [
    "qwen3:14b",
    "ministral-3:14b",
    "gpt-oss:20b",
    "ministral-3:8b",
]

DEFAULT_MODEL = "qwen3:14b"

AGENT_TYPES = [
    "React Agent (LangGraph)",
    "Deep Agent (DeepAgents)",
]

DEFAULT_AGENT_TYPE = "React Agent (LangGraph)"


# ============================================================================
# AGENT CREATION
# ============================================================================

def create_math_agent(model_name: str = DEFAULT_MODEL, agent_type: str = DEFAULT_AGENT_TYPE):
    """Create a math agent with planning and critique.
    
    Args:
        model_name: The Ollama model to use
        agent_type: Either 'React Agent (LangGraph)' or 'Deep Agent (DeepAgents)'
    """
    
    # Initialize local Ollama model
    # Temperature 0.1 for more consistent multi-step tool calling
    model = ChatOllama(
        model=model_name,
        temperature=0.1,
    )
    
    if agent_type == "Deep Agent (DeepAgents)":
        # Create deep agent (more features but may loop with some models)
        agent = create_deep_agent(
            model=model,
            tools=ALL_TOOLS,
            system_prompt=MATH_AGENT_SYSTEM_PROMPT,
        )
    else:
        # Create react agent (simpler and more reliable)
        agent = create_react_agent(
            model=model,
            tools=ALL_TOOLS,
            prompt=MATH_AGENT_SYSTEM_PROMPT,
        )
    
    return agent


# ============================================================================
# STREAMLIT UI
# ============================================================================

def main():
    st.set_page_config(
        page_title="DeepAgents Math Assistant",
        page_icon="🧮",
        layout="wide"
    )
    
    st.title("🧮 DeepAgents Math Assistant")
    st.markdown(APP_DESCRIPTION)
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "execution_steps" not in st.session_state:
        st.session_state.execution_steps = []
    if "selected_model" not in st.session_state:
        st.session_state.selected_model = DEFAULT_MODEL
    if "selected_agent_type" not in st.session_state:
        st.session_state.selected_agent_type = DEFAULT_AGENT_TYPE
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "todo_list" not in st.session_state:
        st.session_state.todo_list = []  # List of {"task": str, "status": "pending"|"completed"}
    
    # Sidebar with model and agent type selection
    with st.sidebar:
        st.header("🤖 Agent Configuration")
        
        # Agent type dropdown
        selected_agent_type = st.selectbox(
            "Choose Agent Type:",
            options=AGENT_TYPES,
            index=AGENT_TYPES.index(st.session_state.selected_agent_type),
            key="agent_type_selector",
            help="React Agent is more reliable. Deep Agent has more features but may loop."
        )
        
        # Model dropdown
        selected_model = st.selectbox(
            "Choose Ollama Model:",
            options=AVAILABLE_MODELS,
            index=AVAILABLE_MODELS.index(st.session_state.selected_model),
            key="model_selector"
        )
        
        # Check if model or agent type changed and reinitialize agent
        if selected_model != st.session_state.selected_model or selected_agent_type != st.session_state.selected_agent_type:
            st.session_state.selected_model = selected_model
            st.session_state.selected_agent_type = selected_agent_type
            st.session_state.agent = None  # Force reinitialization
            st.session_state.messages = []  # Clear chat history
            st.session_state.execution_steps = []
            st.session_state.todo_list = []
            st.rerun()
        
        # Initialize or reinitialize agent if needed
        if st.session_state.agent is None:
            with st.spinner(f"Initializing {st.session_state.selected_agent_type} with {st.session_state.selected_model}..."):
                st.session_state.agent = create_math_agent(
                    st.session_state.selected_model,
                    st.session_state.selected_agent_type
                )
        
        st.info(f"**Agent:** `{st.session_state.selected_agent_type}`\n\n**Model:** `{st.session_state.selected_model}`")
        
        st.divider()
        st.header("📝 Example Queries")
        for example in EXAMPLE_QUERIES:
            if st.button(example, key=f"example_{example}"):
                st.session_state.pending_query = example
        
        st.divider()
        st.header("ℹ️ About")
        st.markdown(ABOUT_TEXT)
    
    # Main chat interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💬 Chat")
        
        # Display chat history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        
        # Handle pending query from sidebar
        if "pending_query" in st.session_state:
            query = st.session_state.pending_query
            del st.session_state.pending_query
            process_query(query)
        
        # Chat input
        if query := st.chat_input("Enter a math problem..."):
            process_query(query)
    
    with col2:
        # To-Do List Panel - Read directly from plan.md for live updates
        st.subheader("📋 Agent's Plan (To-Do List)")
        if st.session_state.todo_list:
            for i, todo in enumerate(st.session_state.todo_list, 1):
                if todo["status"] == "completed":
                    st.success(f"✅ {i}. {todo['task']}")
                else:
                    st.warning(f"⏳ {i}. {todo['task']}")
        else:
            st.info("The agent will create a plan here when you submit a query.")
        
        st.divider()
        
        # Execution Steps Panel
        st.subheader("📊 Execution Steps")
        if st.session_state.execution_steps:
            for i, step in enumerate(st.session_state.execution_steps, 1):
                with st.expander(f"Step {i}: {step['type']}", expanded=False):
                    st.markdown(f"**Details:**")
                    st.code(step['content'], language="text")
        else:
            st.info("Execute a query to see the agent's steps here.")


def process_query(query: str):
    """Process a user query and display results."""
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)
    
    # Delete existing plan.md to ensure fresh start per MATH_AGENT_SYSTEM_PROMPT setup check
    delete_plan_file()
    
    # Clear previous execution steps and todo list
    st.session_state.execution_steps = []
    st.session_state.todo_list = []
    
    # Process with agent
    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            try:
                # Stream the agent response
                response_placeholder = st.empty()
                full_response = ""
                
                # Use streaming to show progress with recursion limit to prevent infinite loops
                for chunk in st.session_state.agent.stream(
                    {"messages": [{"role": "user", "content": query}]},
                    stream_mode="values",
                    config={"recursion_limit": 100}
                ):
                    if "messages" in chunk:
                        last_message = chunk["messages"][-1]
                        
                        # Track tool calls
                        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                            for tool_call in last_message.tool_calls:
                                tool_name = tool_call['name']
                                tool_args = tool_call['args']
                                
                                st.session_state.execution_steps.append({
                                    "type": f"Tool: {tool_name}",
                                    "content": f"Arguments: {tool_args}"
                                })
                                
                                # Capture create_plan to populate the to-do list
                                if tool_name == "create_plan":
                                    steps = tool_args.get("steps", [])
                                    st.session_state.todo_list = [
                                        {"task": step, "status": "pending"}
                                        for step in steps
                                    ]
                                    # Write to file with query
                                    write_plan_to_file(st.session_state.todo_list, query)
                                
                                # Capture mark_step_complete to update status
                                if tool_name == "mark_step_complete":
                                    step_num = tool_args.get("step_number", 0)
                                    if 1 <= step_num <= len(st.session_state.todo_list):
                                        st.session_state.todo_list[step_num - 1]["status"] = "completed"
                                        write_plan_to_file(st.session_state.todo_list, query)
                        
                        # Track tool responses
                        if hasattr(last_message, 'type') and last_message.type == "tool":
                            tool_content = str(last_message.content)
                            st.session_state.execution_steps.append({
                                "type": f"Tool Result",
                                "content": tool_content
                            })
                            
                            # Check if critique tool passed - mark todos as completed
                            if "CRITIQUE ANALYSIS" in tool_content or "passed" in tool_content.lower() or "correct" in tool_content.lower():
                                # Mark all pending todos as completed when critique passes
                                for todo in st.session_state.todo_list:
                                    if todo["status"] == "pending":
                                        todo["status"] = "completed"
                        
                        # Get the final content
                        if hasattr(last_message, 'content') and last_message.content:
                            if isinstance(last_message.content, str):
                                full_response = last_message.content
                
                # Display final response
                if full_response:
                    response_placeholder.markdown(full_response)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": full_response
                    })
                else:
                    response_placeholder.warning("No response generated.")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.session_state.execution_steps.append({
                    "type": "Error",
                    "content": str(e)
                })
    
    # Rerun to update the execution steps panel
    st.rerun()


if __name__ == "__main__":
    main()
