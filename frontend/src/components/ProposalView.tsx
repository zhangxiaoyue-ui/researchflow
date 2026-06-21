"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface Props {
  report: string;
  score: number | null;
  degraded: boolean;
  onNewResearch: () => void;
}

export default function ProposalView({ report, score, degraded, onNewResearch }: Props) {
  return (
    <div className="animate-fade-in">
      {/* Score banner */}
      {score != null && (
        <div className="mb-6 flex items-center gap-3">
          <span
            className={`text-sm font-semibold px-3 py-1.5 rounded-full ${
              score >= 80
                ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400"
                : score >= 60
                  ? "bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400"
                  : "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
            }`}
          >
            {"综合评分 "}{score}/100
          </span>
          {degraded && (
            <span className="text-xs px-2 py-1 rounded-full bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400 border border-amber-200 dark:border-amber-800">
              ⚠️ 降级模式
            </span>
          )}
        </div>
      )}

      {/* Report content */}
      <div className="bg-white dark:bg-slate-800/50 rounded-2xl border border-slate-200 dark:border-slate-700 p-6 sm:p-8 shadow-sm">
        <div className="prose max-w-none">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{report}</ReactMarkdown>
        </div>
      </div>

      {/* Actions */}
      <div className="mt-6 flex items-center gap-3 justify-center">
        <button
          onClick={onNewResearch}
          className="px-5 py-2.5 bg-primary hover:bg-primary-dark text-white text-sm font-medium rounded-xl transition-all shadow-sm hover:shadow-md"
        >
          新的研究 →
        </button>
        <button
          onClick={() => {
            navigator.clipboard.writeText(report);
          }}
          className="px-5 py-2.5 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 text-sm rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
        >
          复制方案
        </button>
      </div>
    </div>
  );
}
