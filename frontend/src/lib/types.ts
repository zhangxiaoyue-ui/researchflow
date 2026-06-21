// ── 共享类型定义 ──

export interface ResearchPreferences {
  paper_count: number;
  focus: "methodology" | "data" | "theory" | "balanced";
  data_sources: string[];
  time_range?: string;
}

export interface ResearchStartRequest {
  question: string;
  user_id?: string;
  preferences?: ResearchPreferences;
}

export interface ResearchStartResponse {
  project_id: string;
  status: string;
  stream_url: string;
}

// ── SSE 事件类型 ──

export type AgentName = "planner" | "retriever" | "synthesizer" | "contradictions" | "designer" | "reviewer" | "codegen" | "report";

export interface AgentEventData {
  status: "running" | "done" | "retrying";
  task_tree?: unknown;
  papers_found?: number;
  cards_generated?: number;
  experiment?: unknown;
  score?: number;
  passed?: boolean;
  round?: number;
  report_markdown?: string;
  degraded?: boolean;
  message?: string;
  conflicts?: Array<{ type: string; severity: string; description: string }>;
  total?: number;
  query?: string;
}

export interface SSEEvent {
  event: AgentName | "result" | "error" | "heartbeat";
  data: AgentEventData | string;
}

// ── Pipeline 阶段 ──

export interface PipelineStage {
  name: AgentName;
  label: string;
  icon: string;
  status: "pending" | "running" | "done" | "error";
  summary?: string;
}

export const AGENT_LABELS: Record<AgentName, string> = {
  planner: "问题拆解",
  retriever: "文献检索",
  synthesizer: "知识提取",
  contradictions: "矛盾分析",
  designer: "实验设计",
  reviewer: "方案评审",
  codegen: "代码生成",
  report: "生成报告",
};
