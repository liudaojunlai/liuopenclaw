"use client";

import { useState } from "react";
import { ChevronDown, ChevronRight, Wrench, Brain } from "lucide-react";
import { ThoughtBlock as ThoughtBlockType } from "@/types";

interface Props {
  thought: ThoughtBlockType;
}

export default function ThoughtBlock({ thought }: Props) {
  const [expanded, setExpanded] = useState(false);

  const icon = thought.type === "thought" ? Brain : Wrench;
  const Icon = icon;

  let label = "思考中...";
  if (thought.type === "tool_call") {
    label = `调用 ${thought.tool || "tool"}`;
  } else if (thought.type === "tool_result") {
    label = `${thought.tool || "tool"} 返回结果`;
  }

  return (
    <div className="my-1">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-gray-600 transition-colors"
      >
        {expanded ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
        <Icon size={12} />
        <span>{label}</span>
      </button>
      {expanded && (
        <div className="mt-1 ml-5 p-2 bg-gray-50 rounded text-xs text-gray-600 font-mono whitespace-pre-wrap max-h-48 overflow-y-auto">
          {thought.type === "tool_call" && (
            <div>{JSON.stringify(thought.input, null, 2)}</div>
          )}
          {thought.type === "tool_result" && (
            <div>{thought.output}</div>
          )}
          {thought.type === "thought" && (
            <div>{thought.content}</div>
          )}
        </div>
      )}
    </div>
  );
}
