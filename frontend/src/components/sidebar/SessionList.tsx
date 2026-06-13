"use client";

import { useState } from "react";
import { Trash2, Check } from "lucide-react";
import { useAppStore } from "@/lib/store";
import { deleteSession, fetchSessions, getSession, renameSession } from "@/lib/api";
import { Message } from "@/types";

export default function SessionList() {
  const { sessions, currentSessionId, setCurrentSession, setSessions, setMessages } = useAppStore();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editValue, setEditValue] = useState("");

  const handleSelect = async (id: string) => {
    if (editingId) return;
    setCurrentSession(id);
    try {
      const data = await getSession(id);
      const msgs: Message[] = (data.messages || []).map((m) => ({
        role: m.role as "user" | "assistant",
        content: m.content,
      }));
      setMessages(msgs);
    } catch {
      setMessages([]);
    }
  };

  const handleDelete = async (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    await deleteSession(id);
    const updated = await fetchSessions();
    setSessions(updated);
    if (currentSessionId === id) {
      setCurrentSession(updated[0]?.session_id || null);
      setMessages([]);
    }
  };

  const startEditing = (e: React.MouseEvent, id: string, title: string) => {
    e.stopPropagation();
    setEditingId(id);
    setEditValue(title || "新对话");
  };

  const confirmRename = async (id: string) => {
    const title = editValue.trim() || "新对话";
    await renameSession(id, title);
    setEditingId(null);
    const updated = await fetchSessions();
    setSessions(updated);
  };

  const handleKeyDown = (e: React.KeyboardEvent, id: string) => {
    if (e.key === "Enter") confirmRename(id);
    if (e.key === "Escape") setEditingId(null);
  };

  return (
    <div className="space-y-1">
      {sessions.map((s) => (
        <div
          key={s.session_id}
          onClick={() => handleSelect(s.session_id)}
          className={`group flex items-center justify-between px-3 py-2 rounded-md cursor-pointer text-sm transition-colors ${
            currentSessionId === s.session_id
              ? "bg-white shadow-sm text-gray-800"
              : "text-gray-600 hover:bg-white/60"
          }`}
        >
          {editingId === s.session_id ? (
            <div className="flex items-center gap-1 flex-1" onClick={(e) => e.stopPropagation()}>
              <input
                autoFocus
                value={editValue}
                onChange={(e) => setEditValue(e.target.value)}
                onKeyDown={(e) => handleKeyDown(e, s.session_id)}
                onBlur={() => confirmRename(s.session_id)}
                className="flex-1 text-sm px-1 py-0.5 border border-blue-300 rounded outline-none"
              />
            </div>
          ) : (
            <>
              <span
                className="truncate"
                onDoubleClick={(e) => startEditing(e, s.session_id, s.title)}
              >
                {s.title || "新对话"}
              </span>
              <button
                onClick={(e) => handleDelete(e, s.session_id)}
                className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 transition-opacity"
              >
                <Trash2 size={12} />
              </button>
            </>
          )}
        </div>
      ))}
    </div>
  );
}
