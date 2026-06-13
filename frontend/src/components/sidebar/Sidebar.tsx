"use client";

import { useEffect } from "react";
import { MessageSquare, Brain, Puzzle, Plus } from "lucide-react";
import { useAppStore } from "@/lib/store";
import { fetchSessions, createSession, readFile } from "@/lib/api";
import SessionList from "./SessionList";

export default function Sidebar() {
  const { sidebarTab, setSidebarTab, setSessions, setCurrentSession, setMessages, setInspectorFile } = useAppStore();

  useEffect(() => {
    fetchSessions().then((s) => {
      setSessions(s);
      if (s.length > 0 && !useAppStore.getState().currentSessionId) {
        setCurrentSession(s[0].session_id);
      }
    }).catch(() => {});
  }, []);

  const handleNewChat = async () => {
    const session = await createSession();
    const sessions = await fetchSessions();
    setSessions(sessions);
    setCurrentSession(session.session_id);
    setMessages([]);
  };

  const openFile = async (path: string) => {
    try {
      const data = await readFile(path);
      setInspectorFile({ path, content: data.content });
    } catch {}
  };

  const tabs = [
    { key: "chat" as const, icon: MessageSquare, label: "Chat" },
    { key: "memory" as const, icon: Brain, label: "Memory" },
    { key: "skills" as const, icon: Puzzle, label: "Skills" },
  ];

  const memoryFiles = [
    { name: "MEMORY.md", path: "memory/MEMORY.md" },
    { name: "SOUL.md", path: "workspace/SOUL.md" },
    { name: "IDENTITY.md", path: "workspace/IDENTITY.md" },
    { name: "USER.md", path: "workspace/USER.md" },
    { name: "AGENTS.md", path: "workspace/AGENTS.md" },
  ];

  const skillFiles = [
    { name: "get_weather", path: "skills/get_weather/SKILL.md" },
  ];

  return (
    <aside className="flex flex-col h-full border-r border-gray-100 bg-gray-50/50">
      <div className="flex items-center gap-1 p-2 border-b border-gray-100">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setSidebarTab(tab.key)}
            className={`flex-1 flex items-center justify-center gap-1 py-1.5 px-2 rounded-md text-xs transition-colors ${
              sidebarTab === tab.key
                ? "bg-white text-blue-700 shadow-sm"
                : "text-gray-500 hover:text-gray-700"
            }`}
          >
            <tab.icon size={14} />
            {tab.label}
          </button>
        ))}
      </div>

      {sidebarTab === "chat" && (
        <div className="p-2">
          <button
            onClick={handleNewChat}
            className="w-full flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:bg-white rounded-md transition-colors"
          >
            <Plus size={14} />
            新对话
          </button>
        </div>
      )}

      <div className="flex-1 overflow-y-auto px-2">
        {sidebarTab === "chat" && <SessionList />}
        {sidebarTab === "memory" && (
          <div className="space-y-1 py-2">
            {memoryFiles.map((f) => (
              <button
                key={f.path}
                onClick={() => openFile(f.path)}
                className="w-full text-left px-3 py-2 text-sm text-gray-600 hover:bg-white rounded-md transition-colors"
              >
                {f.name}
              </button>
            ))}
          </div>
        )}
        {sidebarTab === "skills" && (
          <div className="space-y-1 py-2">
            {skillFiles.map((f) => (
              <button
                key={f.path}
                onClick={() => openFile(f.path)}
                className="w-full text-left px-3 py-2 text-sm text-gray-600 hover:bg-white rounded-md transition-colors"
              >
                {f.name}
              </button>
            ))}
          </div>
        )}
      </div>
    </aside>
  );
}
