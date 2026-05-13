/* Shared TypeScript interfaces for the frontend */

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
}

export interface ToolCallEvent {
  type: "tool_call";
  name: string;
  args: Record<string, unknown>;
}

export interface ToolResultEvent {
  type: "tool_result";
  name: string;
  result: string;
}

export interface StreamEvent {
  type: "status" | "tool_call" | "tool_result" | "token" | "done" | "error";
  content?: string;
  name?: string;
  args?: Record<string, unknown>;
  result?: string;
  full_response?: string;
}

export interface Account {
  account_id: string;
  customer_name: string;
  account_type: string;
  currency: string;
  country: string;
}

/** Visual items shown in the chat (messages + tool indicators) */
export type ChatItem =
  | { kind: "message"; data: ChatMessage }
  | { kind: "status"; data: string }
  | { kind: "tool_call"; data: ToolCallEvent }
  | { kind: "tool_result"; data: ToolResultEvent }
  | { kind: "thinking" };
