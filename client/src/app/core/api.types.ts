export type Severity = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type IncidentStatus = 'OPEN' | 'TRIAGED' | 'MITIGATED' | 'CLOSED';

export interface LogEvent {
  id: string;
  ts: string;
  source: string;
  event_type: string;
  actor: string;
  ip: string | null;
  message: string;
  risk_score: number;
  created_at: string;
}

export interface Incident {
  id: string;
  opened_at: string;
  updated_at: string;
  title: string;
  status: IncidentStatus;
  severity: Severity;
  why_summary: string;
  rule_trace: Record<string, unknown>;
  sequence_replay: Record<string, unknown>[];
  triggering_event: LogEvent | null;
}
