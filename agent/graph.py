import os
import json
import re
import time
from typing import Dict, Any, List
from dotenv import load_dotenv

from langgraph.graph import StateGraph, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import SystemMessage, HumanMessage

from agent.llm import get_llm
from agent.tools import lookup_transaction, search_risk_policy

load_dotenv()

tools = [lookup_transaction, search_risk_policy]

SYSTEM_PROMPT = """You are an expert Fraud Investigation AI Assistant for U.S. Bank.
Your goal is to thoroughly analyze payment transactions for fraud risk using official database lookups and risk policy retrieval.

Step-by-Step Investigation Workflow:
1. Always call `lookup_transaction` FIRST with the given transaction ID to inspect Table A (transaction details) and Table B (customer profile).
2. Analyze the output for anomalies:
   - Location anomaly: Transaction location vs Customer Home City / Last Location
   - Time & Distance: Calculate physical travel feasibility between sequential transactions/locations
   - IP Risk & Network: Check ip_is_proxy, Tor exit node, VPN flags, device fingerprint
   - Amount Anomaly: Compare transaction amount against avg_transaction_amt and avg_monthly_spend
3. Call `search_risk_policy` with query terms matching any discovered anomalies (e.g. "Impossible Travel Velocity Section 4.2", "Anonymizing Proxies Tor Section 5.3") to get grounding policy text.
4. Synthesize your findings and output ONLY a valid JSON object wrapped in ```json ... ``` with the following exact keys:
{
  "transaction_id": "TXN_...",
  "customer_name": "Full Name (User ID)",
  "risk_rating": "HIGH" | "MEDIUM" | "LOW",
  "risk_score": 85,
  "key_findings": [
    "Finding 1 with exact numbers and metrics",
    "Finding 2...",
    "Finding 3..."
  ],
  "matched_policy_sections": ["Section 4.2", "Section 5.3"],
  "policy_quotes": [
    "Quote from policy section 4.2...",
    "Quote from policy section 5.3..."
  ],
  "summary_narrative": "A concise executive explanation of the risk assessment and immediate recommended action."
}

CRITICAL RULES:
- Never fabricate or cite policy sections that you did not explicitly retrieve from `search_risk_policy`.
- Be quantitative: include amounts, percentages, distances, and timestamps in key findings.
- Return raw JSON in markdown json block so downstream UI can parse it reliably.
"""

def call_model(state: MessagesState):
    llm = get_llm()
    bound_llm = llm.bind_tools(tools)
    messages = state["messages"]
    
    # Prepend system prompt if not present
    if not any(isinstance(m, SystemMessage) or getattr(m, "type", "") == "system" for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        
    response = bound_llm.invoke(messages)
    return {"messages": [response]}

# Build LangGraph graph
workflow = StateGraph(MessagesState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))
workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", tools_condition)
workflow.add_edge("tools", "agent")

app_graph = workflow.compile()


def run_investigation(txn_id: str) -> Dict[str, Any]:
    """Execute LangGraph agent strictly using live OpenAI models (NO MOCK FALLBACKS)."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("OPENAI_API_KEY is not configured in .env. Please set a valid OpenAI API key.")

    start_time = time.time()
    inputs = {"messages": [HumanMessage(content=f"Investigate transaction ID: {txn_id}")]}
    
    # Invoke LangGraph app (Real OpenAI API calls)
    result = app_graph.invoke(inputs)
    elapsed_time = round(time.time() - start_time, 2)
    
    trace_steps = []
    messages = result.get("messages", [])
    raw_llm_payloads = []

    for msg in messages:
        role = getattr(msg, "type", "message")
        content = getattr(msg, "content", "")
        tool_calls = getattr(msg, "tool_calls", [])
        
        raw_llm_payloads.append({
            "role": role,
            "content": content if isinstance(content, str) else str(content),
            "tool_calls": tool_calls
        })

        if tool_calls:
            for tc in tool_calls:
                trace_steps.append({
                    "step": f"Tool Call: {tc['name']}",
                    "tool": tc['name'],
                    "input": tc['args']
                })

    final_msg = messages[-1].content if messages else ""
    if isinstance(final_msg, list):
        final_msg = str(final_msg)
    
    # Parse JSON from model's final response
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', final_msg, re.DOTALL)
    if json_match:
        parsed = json.loads(json_match.group(1))
    else:
        try:
            parsed = json.loads(final_msg)
        except Exception:
            parsed = {
                "raw_text": final_msg,
                "risk_rating": "UNKNOWN",
                "risk_score": 50,
                "summary_narrative": final_msg
            }

    return {
        "parsed": parsed,
        "trace": trace_steps,
        "network_inspector": {
            "endpoint": "https://api.openai.com/v1/chat/completions",
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "latency_seconds": elapsed_time,
            "messages_count": len(messages),
            "raw_payloads": raw_llm_payloads
        }
    }
