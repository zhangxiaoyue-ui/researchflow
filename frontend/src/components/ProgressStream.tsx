"use client";

import type { PipelineStage } from "@/lib/types";

interface Props {
  stages: PipelineStage[];
  roundInfo: string | null;
  onCancel: () => void;
}

const STATUS_ICONS: Record<string, string> = {
  pending: "○",
  running: "◉",
  done: "✓",
  error: "✗",
};

const STATUS_COLORS: Record<string, string> = {
  pending: "text-slate-300 dark:text-slate-600",
  running: "text-primary animate-pulse",
  done: "text-emerald-500",
  error: "text-red-500",
};

export default function ProgressStream({ stages, roundInfo, onCancel }: Props) {
  return (
    <div className="mt-8 animate-slide-up">
      <div className="bg-white dark:bg-slate-800/50 rounded-2xl border border-slate-200 dark:border-slate-700 p-6 shadow-sm">
        <div className="flex items-center justify-between mb-5">
          <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300">
            研究进度
          </h3>
          <button
            onClick={onCancel}
            className="text-xs px-3 py-1 rounded-lg border border-red-200 dark:border-red-800 text-red-500 hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors"
          >
            取消
          </button>
        </div>

        <div className="space-y-0">
          {stages.map((stage, i) => {
            const isRunning = stage.status === "running";
            const isDone = stage.status === "done";

            return (
              <div key={stage.name} className="relative">
                {/* Connector line */}
                {i < stages.length - 1 && (
                  <div
                    className={`absolute left-[15px] top-8 w-0.5 h-full -translate-x-1/2 transition-colors ${
                      isDone ? "bg-emerald-200 dark:bg-emerald-800" : "bg-slate-100 dark:bg-slate-800"
                    }`}
                  />
                )}
                <div
                  className={`flex items-center gap-3 py-2.5 px-2 rounded-lg transition-colors ${
                    isRunning ? "bg-primary/5 dark:bg-primary/10" : ""
                  }`}
                >
                  <span className={`text-sm shrink-0 w-8 text-center ${STATUS_COLORS[stage.status]}`}>
                    {STATUS_ICONS[stage.status]}
                  </span>
                  <span className="text-sm shrink-0">{stage.icon}</span>
                  <span
                    className={`text-sm font-medium flex-1 ${
                      isRunning
                        ? "text-primary dark:text-primary-light"
                        : isDone
                          ? "text-slate-700 dark:text-slate-300"
                          : "text-slate-400 dark:text-slate-600"
                    }`}
                  >
                    {stage.label}
                  </span>
                  {stage.summary && (
                    <span className="text-xs text-slate-400 dark:text-slate-500">
                      {stage.summary}
                    </span>
                  )}
                  {isRunning && (
                    <div className="flex gap-1">
                      <span className="w-1 h-1 rounded-full bg-primary animate-bounce" style={{ animationDelay: "0ms" }} />
                      <span className="w-1 h-1 rounded-full bg-primary animate-bounce" style={{ animationDelay: "150ms" }} />
                      <span className="w-1 h-1 rounded-full bg-primary animate-bounce" style={{ animationDelay: "300ms" }} />
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {roundInfo && (
          <div className="mt-3 p-2.5 rounded-lg bg-amber-50 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-800 text-xs text-amber-700 dark:text-amber-400">
            {roundInfo}
          </div>
        )}
      </div>
    </div>
  );
}
