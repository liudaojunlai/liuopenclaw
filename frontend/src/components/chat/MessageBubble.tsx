"use client";

import ReactMarkdown from "react-markdown";
import { Message } from "@/types";
import ThoughtBlock from "./ThoughtBlock";

interface Props {
  message: Message;
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-3 ${
          isUser
            ? "bg-blue-700 text-white"
            : "bg-white border border-gray-100 text-gray-800 shadow-sm"
        }`}
      >
        {!isUser && message.thoughts && message.thoughts.length > 0 && (
          <div className="mb-2 border-b border-gray-100 pb-2">
            {message.thoughts.map((t, i) => (
              <ThoughtBlock key={i} thought={t} />
            ))}
          </div>
        )}
        {isUser ? (
          <div className="text-sm whitespace-pre-wrap leading-relaxed">
            {message.content}
          </div>
        ) : (
          <div className="text-sm leading-relaxed prose prose-sm prose-gray max-w-none [&_pre]:bg-gray-50 [&_pre]:p-3 [&_pre]:rounded [&_code]:text-xs [&_p]:my-1">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        )}
      </div>
    </div>
  );
}
