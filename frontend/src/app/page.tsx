"use client";

import { useResearchStream } from "@/hooks/useResearchStream";
import QuestionInput from "@/components/QuestionInput";
import ProgressStream from "@/components/ProgressStream";
import ProposalView from "@/components/ProposalView";

export default function Home() {
  const {
    question,
    setQuestion,
    stages,
    report,
    score,
    degraded,
    isStreaming,
    error,
    roundInfo,
    start,
    cancel,
  } = useResearchStream();

  return (
    <main className="min-h-screen bg-gradient-to-b from-slate-50 to-white dark:from-slate-950 dark:to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-200/60 dark:border-slate-800/60 bg-white/80 dark:bg-slate-950/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-xl">🔬</span>
            <h1 className="font-semibold text-slate-800 dark:text-slate-200">ResearchFlow</h1>
            <span className="text-xs text-slate-400 dark:text-slate-500 ml-1 hidden sm:inline">AI 研究助手</span>
          </div>
          {report && (
            <button
              onClick={() => window.print()}
              className="text-xs px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              打印 / 导出 PDF
            </button>
          )}
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-4 py-8">
        {/* Question Input */}
        {!report && (
          <QuestionInput
            question={question}
            onChange={setQuestion}
            onSubmit={start}
            isStreaming={isStreaming}
          />
        )}

        {/* Error */}
        {error && (
          <div className="mt-4 p-4 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 text-sm">
            {error}
          </div>
        )}

        {/* Progress */}
        {isStreaming && (
          <ProgressStream
            stages={stages}
            roundInfo={roundInfo}
            onCancel={cancel}
          />
        )}

        {/* Result */}
        {report && (
          <ProposalView
            report={report}
            score={score}
            degraded={degraded}
            onNewResearch={() => {
              window.location.reload();
            }}
          />
        )}
      </div>

      {/* Footer */}
      <footer className="text-center py-6 text-xs text-slate-400 dark:text-slate-600">
        ResearchFlow · AI 驱动的科研工作流
      </footer>
    </main>
  );
}
