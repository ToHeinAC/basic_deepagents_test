I want you to build a basic deepagents test app.

Requirements:
- You must strictly use the deepagents framework 
    - https://github.com/langchain-ai/deepagents
    - https://docs.langchain.com/oss/python/deepagents/overview
    - https://blog.langchain.com/deep-agents/
- You must strictly use a local llm from ollama, satat with gpt-oss:20b
- You must create a simple streamlit app that allows the user to input a query and get a response; use port 8508
- The app shall display all steps of the agent until it has a final answer
- The deepagents agent shall have at least those features:
    - a planner (based on the initial query)
    - a main agent that orchestrates the tool calls 
    - two basic tools: A adding tool and a multiplication tool
    - a critique tool that critiques the main agent's answers and checks if the plan is followed accordingly
- You must use uv to facilitate all python packages etc.
- You must wrate a README.md that explains what the example does and how to run the app.

Recommendations:
- be as close as possible to the example https://github.com/langchain-ai/deepagents-quickstarts/tree/main/deep_research
- 🎯 KEY TAKEAWAYS (Verified from Current Docs & Examples)
The 3 Critical Steps

    Tool Binding is Non-Negotiable

python
llm_with_tools = llm.bind_tools(tools)  # WITHOUT this, agent can't use tools

Temperature Matters for Tool Calling

    python
    ChatOllama(model="gpt-oss:20b", temperature=0.3)  # 0.3, not 0.7

    gpt-oss:20b Supports Function Calling

        Production-grade model (20B parameters)

        Native tool calling support

        Runs local via Ollama (~40GB VRAM unquantized, 20GB quantized)

✅ VERIFICATION FLOW (What Works Locally)

    Ollama Connection → ChatOllama invokes gpt-oss:20b

    Tool Binding → LLM learns what tools exist + when to use them

    Agent Loop → Think → Choose Tool → Execute → Observe → Repeat (automated by LangGraph)

    Deep Agents → Adds write_todos, file system tools, subagents on top



