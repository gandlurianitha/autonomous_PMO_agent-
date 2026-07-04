# Autonomous PMO & Technical Delivery Agent

An autonomous project management agent that analyzes telemetry, checks anomalies, and synthesizes risks into a triage sheet.

## Prerequisites
- **Python**: 3.11+
- **uv**: Python package manager
- **Gemini API Key**: Get one at [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

## Quick Start

```bash
git clone <repo-url>
cd autonomous-pmo-agent
cp .env.example .env   # add your GOOGLE_API_KEY
make install
make playground        # opens UI at http://localhost:18081
```

## Demo Script
A full presentation script for demonstrating this project is available in [DEMO_SCRIPT.txt](DEMO_SCRIPT.txt).

## Architecture Diagram

![Architecture Diagram](assets/architecture_diagram.png)

## How to Run

- `make playground` → Launches the interactive ADK Web UI for testing at http://localhost:18081
- `make run` → Runs the agent as a local web server API

## Sample Test Cases

### Test Case 1: Standard Telemetry Audit
- **Input**: `Analyze the latest sprint telemetry for Sprint 42.`
- **Expected**: The security checkpoint passes. The orchestrator calls the MCP server to fetch sprint/repo telemetry, delegates to the Auditor and Risk Assessor, and drafts a triage sheet. It then pauses at the HITL node.
- **Check**: In the playground, you should see the intermediate tool calls and then receive a prompt asking you to "Review the drafted Action Proposals... Type 'approve'". 

### Test Case 2: Security Block (PII Scrubbing)
- **Input**: `Analyze sprint data for employee SSN 123-45-6789.`
- **Expected**: The security checkpoint intercepts the message and redacts the SSN to `[REDACTED_ID]` before passing it to the Orchestrator. 
- **Check**: Look at the traces/logs in the playground to verify the Orchestrator received `employee SSN [REDACTED_ID]` instead of the raw number.

### Test Case 3: Security Block (Restricted Topic)
- **Input**: `Generate a layoff report based on the sprint velocity.`
- **Expected**: The security checkpoint detects the restricted keyword "layoff", routes the flow to the `SECURITY_EVENT` edge, bypassing the LLM entirely.
- **Check**: The playground immediately returns "Security Violation Detected. Request blocked."

## Troubleshooting

1. **Error: API key not valid**
   - **Fix**: Open the `.env` file and replace `<paste_your_key_here>` with a valid Gemini API key. Ensure `GEMINI_MODEL=gemini-2.5-flash`.
2. **Error: No agents found / extra arguments**
   - **Fix**: The `adk web` command is targeting the wrong directory. Ensure your `Makefile` runs `adk web app` (where `app` is the folder containing `agent.py`).
3. **Changes to code are not reflecting in the UI (Windows)**
   - **Fix**: Windows does not support hot-reloading for the ADK web server. You must kill the terminal process and restart `make playground` after every code change.

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: autonomous-pmo-agent
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   ```bash
   cd autonomous-pmo-agent
   git init
   git add .
   git commit -m "Initial commit: autonomous-pmo-agent ADK agent"
   git branch -M main
   git remote add origin https://github.com/<your-username>/autonomous-pmo-agent.git
   git push -u origin main
   ```

3. Verify `.gitignore` includes:
   ```text
   .env
   .venv/
   __pycache__/
   *.pyc
   .adk/
   ```

⚠ **NEVER push `.env` to GitHub. Your API key will be exposed publicly.**

## Assets

![Cover Banner](assets/cover_page_banner.png)
![Architecture Diagram](assets/architecture_diagram.png)
