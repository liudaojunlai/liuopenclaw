"use client";

export default function StatusBar() {
  return (
    <div className="fixed bottom-0 left-0 right-0 h-7 flex items-center px-4 text-xs text-gray-400 bg-gray-50 border-t border-gray-100 gap-4">
      <span>模型: deepseek-chat</span>
      <span>|</span>
      <span>Mini-OpenClaw v1.0</span>
    </div>
  );
}
