# Autonomous PMO & Technical Delivery Agent

## Problem Statement
In modern engineering organizations, project managers and technical leads spend countless hours manually pulling data from Jira, GitHub, and Slack to understand the status of a sprint. This manual effort often delays risk identification, causing slipped deadlines and missed production anomalies. There is a critical need for an automated system that can autonomously fetch telemetry across these tools, audit them for risks, and generate actionable triage reports.

## Solution Architecture
![Architecture Diagram](assets/architecture_diagram.png)

This project leverages a multi-agent architecture where an **OrchestratorAgent** coordinates specialized sub-agents:
- **AuditorAgent**: Analyzes the raw telemetry to extract anomalies and deviations.
- **RiskAssessorAgent**: Evaluates the anomalies to calculate risks and drafts an assessment.

## Concepts Used
- **ADK Workflow**: The main execution graph is built using ADK 2.0 `Workflow` with conditional edges (`app/agent.py`).
- **LlmAgent**: Three separate LLM Agents (`orchestrator_agent`, `auditor_agent`, `risk_assessor_agent`) handle distinct reasoning tasks.
- **AgentTool**: The Orchestrator delegates work to sub-agents via `AgentTool(agent=...)` in `app/agent.py`.
- **MCP Server**: A standalone FastMCP server (`app/mcp_server.py`) exposes tools to fetch sprint, repository, and communication telemetry.
- **Security Checkpoint**: A dedicated function node (`security_checkpoint`) intercepts all inputs to scrub PII and block prompt injections.
- **Agents CLI**: Scaffolding, testing, and playground execution managed via `agents-cli`.

## Security Design
The `security_checkpoint` node in `app/agent.py` ensures all user inputs are sanitized before reaching the LLMs:
1. **PII Scrubbing**: Automatically redacts sensitive ID formats (e.g., SSNs) to prevent data leaks.
2. **Prompt Injection Detection**: Blocks requests containing keywords like "ignore previous" or "bypass system prompt".
3. **Domain Content Filtering**: Automatically blocks discussions around sensitive organizational topics such as "layoffs" or "termination", routing them to a `security_block` node.

## MCP Server Design
The MCP server (`app/mcp_server.py`) provides the critical bridge between the AI agents and enterprise systems. It currently exposes:
- `fetch_sprint_telemetry`: Retrieves active sprint tickets and staleness information (mock Jira integration).
- `fetch_repository_telemetry`: Retrieves branch commit counts, PR timelines, and CI/CD build statuses (mock GitHub/GitLab integration).
- `fetch_communication_context`: Pulls recent developer communication logs to identify blocked work (mock Slack integration).

## HITL Flow (Human-in-the-Loop)
Before the agent takes any final action or publishes the triage sheet, the workflow pauses at the `human_review` node. This uses the `RequestInput` event to present the drafted Action Proposals and Triage Sheet to a human manager. The manager must explicitly type `approve` to finalize the output or provide feedback to revise it, ensuring absolute control over the final deliverables.

## Demo Walkthrough
*Please refer to the Sample Test Cases in the README.md.*
In a standard execution, a user requests an analysis of a sprint. The Orchestrator uses MCP tools to gather data, passes it to the Auditor, then to the Risk Assessor. The final synthesized markdown is presented to the user for approval. If the user types "approve", the workflow successfully completes.

## Impact / Value Statement
By automating the grueling data-gathering and preliminary risk assessment phases of sprint management, this agent empowers technical delivery teams to focus purely on high-level decision-making and unblocking engineers. It reduces administrative overhead by hours per week and significantly accelerates anomaly resolution.
