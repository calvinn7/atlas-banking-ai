import { Account, StreamEvent, ChatMessage } from "./types";

const API_BASE = "/api";

/* ------------------------------------------------------------------ */
/* Fetch demo accounts                                                 */
/* ------------------------------------------------------------------ */
export async function fetchAccounts(): Promise<Account[]> {
  const res = await fetch(`${API_BASE}/accounts`);
  if (!res.ok) throw new Error("Failed to fetch accounts");
  return res.json();
}

/* ------------------------------------------------------------------ */
/* Stream chat response via SSE (POST with fetch + ReadableStream)     */
/* ------------------------------------------------------------------ */
export async function streamChat(
  message: string,
  history: ChatMessage[],
  accountId: string | null,
  onEvent: (event: StreamEvent) => void,
): Promise<void> {
  const body = {
    message,
    account_id: accountId,
    history: history.map((m) => ({ role: m.role, content: m.content })),
  };

  const res = await fetch(`${API_BASE}/chat/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    onEvent({ type: "error", content: `Server error: ${res.status}` });
    return;
  }

  const reader = res.body?.getReader();
  if (!reader) return;

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    // SSE frames are separated by double newlines (could be \r\n\r\n or \n\n)
    const parts = buffer.split(/\r?\n\r?\n/);
    buffer = parts.pop() || "";

    for (const part of parts) {
      // Each SSE frame may have "event:" and "data:" lines
      const lines = part.split("\n");
      let data = "";
      for (const line of lines) {
        if (line.startsWith("data:")) {
          data = line.slice(5).trim();
        } else if (line.startsWith("data: ")) {
          data = line.slice(6);
        }
      }
      if (data) {
        try {
          const parsed: StreamEvent = JSON.parse(data);
          onEvent(parsed);
        } catch {
          // skip malformed frames
        }
      }
    }
  }
}
