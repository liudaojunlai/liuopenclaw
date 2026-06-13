"use client";

import Navbar from "@/components/layout/Navbar";
import StatusBar from "@/components/layout/StatusBar";
import Sidebar from "@/components/sidebar/Sidebar";
import ChatPanel from "@/components/chat/ChatPanel";
import MonacoWrapper from "@/components/editor/MonacoWrapper";

export default function Home() {
  return (
    <div className="h-full flex flex-col">
      <Navbar />
      <div className="flex-1 pt-12 pb-7 grid grid-cols-[240px_1fr_380px]">
        <Sidebar />
        <main className="border-r border-gray-100 overflow-hidden">
          <ChatPanel />
        </main>
        <aside className="overflow-hidden">
          <MonacoWrapper />
        </aside>
      </div>
      <StatusBar />
    </div>
  );
}
