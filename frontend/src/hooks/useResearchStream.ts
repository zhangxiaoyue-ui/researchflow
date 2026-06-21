"use client";

import { useCallback, useRef, useState } from "react";
import { startResearch, createSSEStream } from "@/lib/api";
import type { SSEEvent, PipelineStage, AgentName, AgentEventData } from "@/lib/types";
import { AGENT_LABELS } from "@/lib/types";

const STAGES: PipelineStage[] = [
  { name: "planner", label: AGENT_LABELS.planner, icon: "🧩", status: "pending" },
  { name: "retriever", label: AGENT_LABELS.retriever, icon: "🔍", status: "pending" },
  { name: "synthesizer", label: AGENT_LABELS.synthesizer, icon: "🧠", status: "pending" },
  { name: "contradictions", label: AGENT_LABELS.contradictions, icon: "⚡", status: "pending" },
  { name: "designer", label: AGENT_LABELS.designer, icon: "🧪", status: "pending" },
  { name: "reviewer", label: AGENT_LABELS.reviewer, icon: "🔬", status: "pending" },
  { name: "codegen", label: AGENT_LABELS.codegen, icon: "💻", status: "pending" },
  { name: "report", label: AGENT_LABELS.report, icon: "📝", status: "pending" },
];

export function useResearchStream() {
  const [question, setQuestion] = useState("");
  const [stages, setStages] = useState<PipelineStage[]>(STAGES);
  const [report, setReport] = useState<string | null>(null);
  const [score, setScore] = useState<number | null>(null);
  const [degraded, setDegraded] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [projectId, setProjectId] = useState<string | null>(null);
  const [roundInfo, setRoundInfo] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const updateStage = useCallback((name: AgentName, update: Partial<PipelineStage>) => {
    setStages((prev) =>
      prev.map((s) => (s.name === name ? { ...s, ...update } : s))
    );
  }, []);

  const handleSSEEvent = useCallback(
    (event: string, data: unknown) => {
      const d = data as AgentEventData;

      switch (event) {
        case "planner":
          if (d.status === "running") updateStage("planner", { status: "running" });
          else {
            updateStage("planner", { status: "done", summary: "任务树已生成" });
            updateStage("retriever", { status: "running" });
          }
          break;

        case "retriever":
          if (d.status === "done") {
            updateStage("retriever", { status: "done", summary: `找到 ${d.papers_found} 篇论文` });
            updateStage("synthesizer", { status: "running" });
          }
          break;

        case "synthesizer":
          if (d.status === "done") {
            updateStage("synthesizer", { status: "done", summary: `${d.cards_generated} 张知识卡片` });
            updateStage("contradictions", { status: "running" });
          }
          break;

        case "contradictions":
          if (d.status === "running") updateStage("contradictions", { status: "running" });
          else {
            updateStage("contradictions", { status: "done", summary: "论文矛盾已识别" });
            updateStage("designer", { status: "running" });
          }
          break;

        case "designer":
          if (d.status === "done") {
            updateStage("designer", { status: "done", summary: "实验方案已设计" });
            updateStage("reviewer", { status: "running" });
            if (d.round && d.round > 1) {
              setRoundInfo(`第 ${d.round} 轮重新设计`);
            }
          }
          break;

        case "reviewer":
          if (d.status === "retrying") {
            setRoundInfo(d.message || "重新设计中...");
            updateStage("designer", { status: "running" });
            updateStage("reviewer", { status: "pending" });
          } else if (d.status === "done") {
            updateStage("reviewer", {
              status: "done",
              summary: d.passed ? `通过 (${d.score}分)` : `未通过 (${d.score}分)`,
            });
            if (d.score != null) setScore(d.score);
            updateStage("codegen", { status: "running" });
          }
          break;

        case "codegen":
          if (d.status === "running") updateStage("codegen", { status: "running" });
          else {
            updateStage("codegen", { status: "done", summary: "实验代码已生成" });
            updateStage("report", { status: "running" });
          }
          break;

        case "report":
          updateStage("report", { status: "running" });
          break;

        case "result":
          if (d.report_markdown) {
            setReport(d.report_markdown);
          }
          if (d.score != null) setScore(d.score);
          if (d.degraded) setDegraded(d.degraded);
          updateStage("report", { status: "done", summary: "方案已生成" });
          setIsStreaming(false);
          break;

        case "error":
          setError(d.message || "发生未知错误");
          setIsStreaming(false);
          break;
      }
    },
    [updateStage]
  );

  const start = useCallback(async () => {
    if (!question.trim() || isStreaming) return;

    setStages(STAGES.map((s) => ({ ...s, status: "pending" })));
    setReport(null);
    setScore(null);
    setDegraded(false);
    setError(null);
    setRoundInfo(null);
    setIsStreaming(true);

    try {
      const { project_id } = await startResearch({ question: question.trim() });
      setProjectId(project_id);

      updateStage("planner", { status: "running" });

      const controller = createSSEStream(project_id, handleSSEEvent);
      abortRef.current = controller;
    } catch (err) {
      setError(err instanceof Error ? err.message : "启动失败");
      setIsStreaming(false);
    }
  }, [question, isStreaming, handleSSEEvent, updateStage]);

  const cancel = useCallback(() => {
    abortRef.current?.abort();
    setIsStreaming(false);
  }, []);

  return {
    question,
    setQuestion,
    stages,
    report,
    score,
    degraded,
    isStreaming,
    error,
    projectId,
    roundInfo,
    start,
    cancel,
  };
}
