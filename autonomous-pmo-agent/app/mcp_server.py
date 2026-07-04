from mcp.server.fastmcp import FastMCP

mcp = FastMCP("AutonomousPMO")

@mcp.tool()
def fetch_sprint_telemetry(sprint_id: str) -> str:
    """Returns mock JIRA data maps. Includes active tickets and staleness info."""
    return '''{
  "sprint_id": "''' + sprint_id + '''",
  "tickets": [
    {
      "id": "PROJ-101",
      "status": "In Progress",
      "assignee": "Alice",
      "last_activity_days_ago": 3,
      "summary": "Implement API Gateway caching"
    },
    {
      "id": "PROJ-102",
      "status": "Todo",
      "assignee": "Bob",
      "code_updates": true,
      "summary": "Fix login race condition"
    }
  ]
}'''

@mcp.tool()
def fetch_repository_telemetry(repo_id: str) -> str:
    """Returns mock branch commit counts, PR timelines, and CI/CD build statuses."""
    return '''{
  "repo_id": "''' + repo_id + '''",
  "branches": {
    "feature/api-gateway": {"commits": 12, "open_pr": true, "pr_timeline": "Open for 5 days"}
  },
  "ci_cd": {
    "build_790": "Failed - Test suite timeout in gateway module"
  }
}'''

@mcp.tool()
def fetch_communication_context(channel_id: str) -> str:
    """Returns mock Slack logs mentioning API Gateway 500 errors."""
    return '''
# Slack Log: #''' + channel_id + '''
**Alice**: Hey team, seeing API Gateway 500 errors in staging.
**Charlie**: Noticed that too. PROJ-101 is blocked by this.
**Bob**: I pushed code for PROJ-102 that might be related but haven't updated JIRA. I'll check CI/CD.
'''

if __name__ == "__main__":
    mcp.run(transport='stdio')
