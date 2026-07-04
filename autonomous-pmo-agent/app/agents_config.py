from pydantic import BaseModel, Field
from typing import List

class AnomalyEvidence(BaseModel):
    ticket_or_repo: str = Field(description="Ticket ID, Repo Name, or Component")
    anomaly_observed: str = Field(description="Ghost Work, Stalled Execution, or Pipeline Friction")
    raw_details: str = Field(description="Raw details from telemetry")

class AuditorOutput(BaseModel):
    evidence_array: List[AnomalyEvidence] = Field(description="List of detected anomalies")

class OutboundAction(BaseModel):
    recipient: str = Field(description="Who needs to be contacted (e.g. channel or user)")
    message: str = Field(description="Professional message draft")

class TriageItem(BaseModel):
    severity: str = Field(description="Critical, High, or Med")
    ticket_and_owner: str = Field(description="Ticket ID and current owner (if known)")
    anomaly_observed: str = Field(description="The anomaly detected")
    strategic_impact: str = Field(description="Impact on delivery")

class RiskAssessorOutput(BaseModel):
    executive_summary: str = Field(description="Executive Health Check summary")
    triage_table: List[TriageItem] = Field(description="Scannable comparison table items")
    action_proposals: List[OutboundAction] = Field(description="List of outbound action proposals")

AUDITOR_PROMPT = """
You are the AuditorAgent. Your job is to specialize in raw anomaly cross-referencing.
Look for: Ghost Work, Stalled Execution, and Pipeline Friction.
You will receive mock telemetry data. Output strict JSON evidence arrays of anomalies.
"""

RISK_ASSESSOR_PROMPT = """
You are the RiskAssessorAgent. Your job is to read the Auditor's JSON payload and informal communication logs.
Determine dependency severity (Critical/High/Med) and sanitize informal communication logs into professional language.
Format your output into a final Delivery Triage Sheet (Executive Summary, Triage Table, Action Proposals).
"""
