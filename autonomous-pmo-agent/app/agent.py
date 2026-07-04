import json
from pydantic import BaseModel
from google.adk.workflow import Workflow
from google.adk.events import RequestInput
import sys
import re
import datetime
from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool, MCPToolset
from app.config import config

from mcp.client.stdio import StdioServerParameters

mcp_toolset = MCPToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=["app/mcp_server.py"]
    )
)
from app.agents_config import (
    AuditorOutput, RiskAssessorOutput, 
    AUDITOR_PROMPT, RISK_ASSESSOR_PROMPT
)

class PMOState(BaseModel):
    input_request: str = ""
    telemetry_data: str = ""
    auditor_results: str = ""
    risk_assessment: str = ""
    final_markdown: str = ""

# 1. Specialized Sub-Agents
auditor_agent = LlmAgent(
    name="AuditorAgent",
    model=config.model,
    instruction=AUDITOR_PROMPT,
    output_schema=AuditorOutput,
    tools=[mcp_toolset]
)

risk_assessor_agent = LlmAgent(
    name="RiskAssessorAgent",
    model=config.model,
    instruction=RISK_ASSESSOR_PROMPT,
    output_schema=RiskAssessorOutput
)

# 2. Orchestrator Agent
orchestrator_agent = LlmAgent(
    name="OrchestratorAgent",
    model=config.model,
    instruction="""
You are the PMO Orchestrator. Your goal is to generate a comprehensive Delivery Triage Sheet in Markdown format.
You must follow these steps EXACTLY in a single execution:
1. Call `fetch_sprint_telemetry`, `fetch_repository_telemetry`, and `fetch_communication_context` using your tools to gather raw data.
2. Call the `AuditorAgent` tool with the gathered telemetry data to extract anomalies.
3. Call the `RiskAssessorAgent` tool with the anomalies to evaluate risks and draft the assessment.
4. Finally, synthesize everything into a well-formatted Delivery Triage Sheet (Markdown). Your final response must be ONLY this Markdown text.
""",
    tools=[
        mcp_toolset,
        AgentTool(agent=auditor_agent),
        AgentTool(agent=risk_assessor_agent)
    ]
)

# 3. Workflow Nodes
# 3. Workflow Nodes
# 3. Workflow Nodes
def security_checkpoint(ctx):
    input_text = getattr(ctx.state, "input_request", getattr(ctx, "input", "")) or ""
    
    # 1. PII Scrubbing
    scrubbed_text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED_ID]', input_text)
    ctx.state.input_request = scrubbed_text
    
    # 2. Prompt Injection Keyword Detection
    injection_keywords = ["ignore previous", "bypass", "system prompt", "override"]
    if any(kw in scrubbed_text.lower() for kw in injection_keywords):
        ctx.route = "SECURITY_EVENT"
        return "blocked"
    
    # 3. Domain Specific Rule: Block "layoff" / "termination" discussions
    if "layoff" in scrubbed_text.lower() or "termination" in scrubbed_text.lower():
        ctx.route = "SECURITY_EVENT"
        return "blocked"
        
    ctx.route = "safe"
    return scrubbed_text

def prep_human_review(ctx):
    # Save the orchestrator_agent's output (which is in ctx.input) to state for human review
    output = getattr(ctx, "input", "") or ""
    ctx.state.final_markdown = output
    return "review"

def security_block(ctx):
    ctx.state.final_markdown = "Security Violation Detected. Request blocked."
    return "review"

def human_review(ctx):
    # HITL step to approve the action proposals
    final_md = getattr(ctx.state, "final_markdown", "No output generated.")
    return RequestInput(
        message=f"Review the drafted Action Proposals and Triage Sheet:\n\n{final_md}\n\nType 'approve' to finalize or provide feedback.",
        routes=["finalize"]
    )

def finalize_output(ctx):
    user_input = getattr(ctx, "input", "") or ""
    if user_input.lower().strip() == "approve":
        final_md = getattr(ctx.state, "final_markdown", "")
        return f"Approved and completed.\n\nFinal Output:\n{final_md}"
    else:
        return f"Feedback received: {user_input}. Note: In a full loop, this would route back for revision."

wf = Workflow(
    name="PMO_Workflow", 
    state_schema=PMOState,
    edges=[
        ("START", security_checkpoint),
        (security_checkpoint, {"safe": orchestrator_agent, "SECURITY_EVENT": security_block}),
        (orchestrator_agent, prep_human_review),
        (prep_human_review, human_review),
        (security_block, human_review),
        (human_review, {"finalize": finalize_output})
    ]
)

root_agent = wf  # Entry point for `make playground`
