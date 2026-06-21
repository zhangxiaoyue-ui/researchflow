"use client";

import { useState } from "react";

interface Props {
  question: string;
  onChange: (v: string) => void;
  onSubmit: () => void;
  isStreaming: boolean;
}

const EXAMPLES = [
  "研究突然平流层增温期间多尺度能量演化机制",
  "如何提高联邦学习在非IID数据上的收敛速度？",
  "钙钛矿太阳能电池的稳定性改进策略有哪些？",
];

export default function QuestionInput({ question, onChange, onSubmit, isStreaming }: Props) {
  const [showExamples, setShowExamples] = useState(true);

  return (
    <div className="animate-fade-in">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold text-slate-800 dark:text-slate-100 mb-2">
          你的研究问题是什么？
        </h2>
        <p className="text-slate-500 dark:text-slate-400 text-sm">
          输入研究问题，AI 将自动检索论文并生成完整的研究方案
        </p>
      </div>

      <div className="relative">
        <textarea
          value={question}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              onSubmit();
            }
          }}
          placeholder="请输入你想研究的问题（中文或英文）..."
          rows={3}
          disabled={isStreaming}
          className="w-full px-5 py-4 text-base rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 placeholder:text-slate-400 dark:placeholder:text-slate-500 resize-none focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary/50 transition-all shadow-sm disabled:opacity-50"
        />
        <button
          onClick={onSubmit}
          disabled={!question.trim() || isStreaming}
          className="absolute bottom-4 right-4 px-5 py-2 bg-primary hover:bg-primary-dark text-white text-sm font-medium rounded-xl transition-all disabled:opacity-40 disabled:cursor-not-allowed shadow-sm hover:shadow-md"
        >
          {isStreaming ? (
            <span className="flex items-center gap-1.5">
              <span className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              分析中
            </span>
          ) : (
            "开始研究 →"
          )}
        </button>
      </div>

      {/* Examples */}
      {showExamples && !isStreaming && (
        <div className="mt-6">
          <p className="text-xs text-slate-400 dark:text-slate-500 mb-2">试试这些例子：</p>
          <div className="flex flex-wrap gap-2">
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                onClick={() => {
                  onChange(ex);
                  setShowExamples(false);
                }}
                className="text-xs px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-slate-500 dark:text-slate-400 hover:border-primary/30 hover:text-primary dark:hover:text-primary-light transition-colors"
              >
                {ex}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
