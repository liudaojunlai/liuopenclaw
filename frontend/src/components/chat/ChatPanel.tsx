"use client";

import { useState, useRef, useEffect } from "react";
import { Send } from "lucide-react";
import { useAppStore } from "@/lib/store";
import { streamChat, createSession, readFile, fetchSessions } from "@/lib/api";
import MessageBubble from "./MessageBubble";

export default function ChatPanel() {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const {
    messages,
    isStreaming,
    currentSessionId,
    setCurrentSession,
    addMessage,
    appendToLastMessage,
    addThoughtToLastMessage,
    setStreaming,
    setInspectorFile,
    setSessions,
  } = useAppStore();

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    const text = input.trim();
    if (!text || isStreaming) return;

    let sessionId = currentSessionId;
    if (!sessionId) {
      const session = await createSession();
      sessionId = session.session_id;
      setCurrentSession(sessionId);
    }

    setInput("");
    addMessage({ role: "user", content: text });
    addMessage({ role: "assistant", content: "", thoughts: [] });
    setStreaming(true);

    try {
      for await (const event of streamChat(text, sessionId)) {
        switch (event.type) {
          case "token":
            appendToLastMessage(event.data.content || "");
            break;
          case "tool_call":
            addThoughtToLastMessage({
              type: "tool_call",
              tool: event.data.tool,
              input: event.data.input,
            });
            // Inspector 联动：Agent 读取文件时自动打开
            if (event.data.tool === "read_file" && event.data.input?.path) {
              const filePath = event.data.input.path.replace("./", "");
              readFile(filePath).then((data) => {
                setInspectorFile({ path: filePath, content: data.content });
              }).catch(() => {});
            }
            break;
          case "tool_result":
            addThoughtToLastMessage({
              type: "tool_result",
              tool: event.data.tool,
              output: event.data.output,
            });
            break;
          case "thought":
            addThoughtToLastMessage({
              type: "thought",
              content: event.data.content,
            });
            break;
          case "error":
            appendToLastMessage(`\n\n[错误: ${event.data.message}]`);
            break;
        }
      }
    } catch (e: any) {
      appendToLastMessage(`\n\n[连接错误: ${e.message}]`);
    } finally {
      setStreaming(false);
      // 刷新 session 列表以显示自动生成的标题
      fetchSessions().then(setSessions).catch(() => {});
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full text-gray-300 text-sm">
            开始对话吧
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble key={i} message={msg} />
        ))}
        {isStreaming && (
          <span className="inline-block w-2 h-4 bg-blue-700 animate-pulse ml-1" />
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-gray-100 p-4 bg-white/50 backdrop-blur-sm">
        <div className="flex items-end gap-2 max-w-3xl mx-auto">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入消息... (Enter 发送, Shift+Enter 换行)"
            disabled={isStreaming}
            rows={1}
            className="flex-1 resize-none rounded-lg border border-gray-200 px-4 py-2.5 text-sm focus:outline-none focus:border-blue-400 disabled:opacity-50 bg-white"
          />
          <button
            onClick={handleSend}
            disabled={isStreaming || !input.trim()}
            className="p-2.5 rounded-lg bg-blue-700 text-white hover:bg-blue-800 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <Send size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
