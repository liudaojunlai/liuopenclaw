export type SSEEventType = "thought" | "tool_call" | "tool_result" | "token" | "done" | "error" | "progress";

export interface SSEEvent {
  type: SSEEventType;
  data: Record<string, any>;
}

export interface ThoughtBlock {
  type: "thought" | "tool_call" | "tool_result";
  tool?: string;
  input?: any;
  output?: string;
  content?: string;
}

export interface Message {
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
  thoughts?: ThoughtBlock[];
}

export interface Session {
  session_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}
