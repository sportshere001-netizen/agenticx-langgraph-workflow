import os
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI

# Your correct Google AI Studio API key
os.environ["GOOGLE_API_KEY"] = "YOUR_GOOGLE_API_KEY_HERE"
# Using the current active model 
llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash")

# 1. State Definition
class AgentState(TypedDict):
    task: str
    draft: Any  # Changed to Any to handle lists or strings safely
    review_count: int
    status: str

def extract_text(raw_content):
    """Tech Master Fix: Ensure complex API responses are always clean strings."""
    if isinstance(raw_content, list):
        if len(raw_content) > 0 and isinstance(raw_content[0], dict) and "text" in raw_content[0]:
            return raw_content[0]["text"]
        return " ".join(map(str, raw_content))
    return str(raw_content)

# 2. Agent Nodes
def planner(state: AgentState):
    print("\n[PLANNER] Creating initial plan...")
    return {"draft": f"Research Outline for: {state['task']}"}

def worker(state: AgentState):
    print("[WORKER] Generating content based on outline...")
    prompt = f"Write two informative sentences about: {state['task']}."
    response = llm.invoke(prompt)
    
    # Safely extract text from the response
    clean_text = extract_text(response.content)
    return {"draft": clean_text}

def reviewer(state: AgentState):
    print("[REVIEWER] Reviewing worker output against quality criteria...")
    current_count = state.get("review_count", 0) + 1
    
    draft_text = extract_text(state.get("draft", ""))
    
    # Intentionally strict check to demonstrate the required failure mode and state limit
    prompt = f"Check this text: '{draft_text}'. Does it contain the word 'Supernova'? Answer ONLY 'PASS' or 'REJECT'."
    response = llm.invoke(prompt)
    
    verdict = "PASS" if "PASS" in response.content else "REJECT"
    print(f"   -> Review outcome: {verdict} (Attempt {current_count})")
    return {"status": verdict, "review_count": current_count}

def fail_safe(state: AgentState):
    print("[SAFETY] Maximum review limit reached (2 rejections). Gracefully terminating workflow.")
    
    draft_text = extract_text(state.get("draft", ""))
    error_note = draft_text + "\n\n[SYSTEM NOTICE: Workflow safely stopped after 2 consecutive rejections to avoid infinite execution.]"
    
    return {"draft": error_note}

# 3. Routing Logic (Conditional Edge)
def check_review_status(state: AgentState):
    if state["status"] == "PASS":
        return END
    if state["review_count"] >= 2:
        return "fail_safe"
    return "worker"

# 4. Assembling the Graph
workflow = StateGraph(AgentState)

workflow.add_node("planner", planner)
workflow.add_node("worker", worker)
workflow.add_node("reviewer", reviewer)
workflow.add_node("fail_safe", fail_safe)

workflow.set_entry_point("planner")
workflow.add_edge("planner", "worker")
workflow.add_edge("worker", "reviewer")
workflow.add_conditional_edges("reviewer", check_review_status)
workflow.add_edge("fail_safe", END)

app = workflow.compile()

if __name__ == "__main__":
    print("=== STARTING MULTI-AGENT EXECUTION ===")
    initial_input = {"task": "The future of quantum computing", "review_count": 0}
    result = app.invoke(initial_input)
    
    print("\n=== FINAL RESULT ===")
    # Format the final output safely
    print(extract_text(result["draft"]))
    
    print("\n=== MERMAID DIAGRAM FOR GITHUB README ===")
    print("```mermaid")
    print(app.get_graph().draw_mermaid())
    print("```")