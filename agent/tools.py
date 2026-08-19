import json
from langchain_core.tools import tool
from data.mock_transactions import get_transaction_details
from vectorstore.build_index import get_retriever

@tool
def lookup_transaction(transaction_id: str) -> str:
    """Fetch transaction details and associated customer profile from database tables (Table A & Table B).
    Pass a transaction ID like 'TXN_99812' or 'TXN_99811'."""
    data = get_transaction_details(transaction_id.strip())
    if not data:
        return json.dumps({"error": f"Transaction '{transaction_id}' not found in database."})
    return json.dumps(data, indent=2)

@tool
def search_risk_policy(query: str) -> str:
    """Semantic search over U.S. Bank's Enterprise Risk Policy Manual.
    Use this to find specific rules (e.g. Impossible Travel Velocity, Anonymizing Proxies, IP rules)
    to justify fraud risk decisions and quote exact policy citations."""
    try:
        retriever = get_retriever()
        docs = retriever.invoke(query)
        if not docs:
            return "No matching policy sections found."
        
        results = []
        for d in docs:
            sec = d.metadata.get("section", "Policy Section")
            results.append(f"=== {sec} ===\n{d.page_content}")
        return "\n\n".join(results)
    except Exception as e:
        return f"Error retrieving policy: {str(e)}"
