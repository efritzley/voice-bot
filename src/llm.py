"""LLM interaction module with tool calling support."""

import os
import time
from langchain_xai import ChatXAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from src.tools import (
    get_current_time,
    get_current_date,
    calculate,
    web_search,
    get_stock_price,
    get_stock_quote,
    get_bitcoin_price,
    get_crypto_price
)

# Load environment variables from .env file
load_dotenv()


def ollama_generate_nostream(prompt, model="grok-4-1-fast-non-reasoning"):
    """
    Make a single-block, non-streaming request to Grok with tool calling support.
    The LLM can use tools when needed or answer directly with its own knowledge.
    """
    # Initialize the Grok LLM
    llm = ChatXAI(
        model=model,
        api_key=os.getenv("GROK_API_KEY"),
        temperature=0
    )

    # Define available tools
    tools = [
        get_current_time,
        get_current_date,
        calculate,
        web_search,
        get_stock_price,
        get_stock_quote,
        get_bitcoin_price,
        get_crypto_price
    ]

    # Bind tools to the LLM (allows it to call them when needed)
    llm_with_tools = llm.bind_tools(tools)

    # Create a simple prompt template
    system_message = "You are a helpful voice-based assistant. Your answers should be concise and to the point. Be verbose only if asked. You have access to tools that can help you answer questions, but you can also answer general questions using your own knowledge."

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_message),
        ("user", "{input}")
    ])

    # Create a chain
    chain = prompt_template | llm_with_tools

    # Invoke the chain
    start_time = time.time()
    result = chain.invoke({"input": prompt})
    elapsed_time = time.time() - start_time
    print(f"LLM invocation took {elapsed_time:.2f} seconds")

    # Check if the LLM wants to use tools
    if result.tool_calls:
        print(f"LLM requested tool calls: {[tc['name'] for tc in result.tool_calls]}")
        # Execute the tool calls
        tool_results = []
        for tool_call in result.tool_calls:
            tool_name = tool_call['name']
            tool_args = tool_call['args']

            # Find and execute the tool
            for tool in tools:
                if tool.name == tool_name:
                    tool_result = tool.invoke(tool_args)
                    tool_results.append(tool_result)
                    print(f"Tool {tool_name} returned: {tool_result}")
                    break

        # Send tool results back to LLM for final answer
        final_prompt = f"{prompt}\n\nTool results: {', '.join(str(r) for r in tool_results)}\n\nProvide a concise answer based on the tool results."
        final_result = llm.invoke(final_prompt)
        text_to_speak = final_result.content
    else:
        # LLM answered directly without tools
        text_to_speak = result.content

    # Print for debugging
    print("--- Response from LLM ---")
    print(text_to_speak)
    print("-------------------------")
    return text_to_speak
