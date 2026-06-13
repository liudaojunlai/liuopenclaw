"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import dynamic from "next/dynamic";
import { useAppStore } from "@/lib/store";
import { saveFile } from "@/lib/api";

const Editor = dynamic(() => import("@monaco-editor/react"), { ssr: false });

export default function MonacoWrapper() {
  const { inspectorFile, setInspectorFile } = useAppStore();
  const [saveStatus, setSaveStatus] = useState<"saved" | "saving" | "unsaved">("saved");
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  const handleChange = useCallback(
    (value: string | undefined) => {
      if (!inspectorFile || value === undefined) return;
      setInspectorFile({ ...inspectorFile, content: value });
      setSaveStatus("unsaved");

      if (timerRef.current) clearTimeout(timerRef.current);
      timerRef.current = setTimeout(async () => {
        setSaveStatus("saving");
        try {
          await saveFile(inspectorFile.path, value);
          setSaveStatus("saved");
        } catch {
          setSaveStatus("unsaved");
        }
      }, 2000);
    },
    [inspectorFile?.path]
  );

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, []);

  if (!inspectorFile) {
    return (
      <div className="flex items-center justify-center h-full text-gray-300 text-sm">
        选择文件以查看/编辑
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between px-3 py-1.5 border-b border-gray-100 bg-gray-50/50">
        <span className="text-xs text-gray-500 truncate">{inspectorFile.path}</span>
        <span className="text-xs text-gray-400">
          {saveStatus === "saved" && "✓ 已保存"}
          {saveStatus === "saving" && "保存中..."}
          {saveStatus === "unsaved" && "● 未保存"}
        </span>
      </div>
      <div className="flex-1">
        <Editor
          height="100%"
          language="markdown"
          theme="vs"
          value={inspectorFile.content}
          onChange={handleChange}
          options={{
            minimap: { enabled: false },
            fontSize: 13,
            lineNumbers: "on",
            wordWrap: "on",
            scrollBeyondLastLine: false,
          }}
        />
      </div>
    </div>
  );
}
