"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { fetchAccounts, streamChat } from "@/lib/api";
import { Account, ChatMessage, ChatItem, StreamEvent } from "@/lib/types";
import Sidebar from "@/components/Sidebar";
import ChatItemView from "@/components/ChatItemView";

/* ── Suggested prompts for the welcome screen ──────────────── */
const SUGGESTIONS = [
  "What's my account balance?",
  "Show my recent transactions",
  "Any suspicious activity?",
  "Can I get a 50K SGD loan?",
  "Convert 1000 SGD to MYR",
  "How do I open a fixed deposit?",
];

export default function Home() {
  /* ── State ───────────────────────────────────────────────── */
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [selectedAccount, setSelectedAccount] = useState<string | null>(null);
  const [history, setHistory] = useState<ChatMessage[]>([]);
  const [chatItems, setChatItems] = useState<ChatItem[]>([]);
  const [input, setInput] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [accountsLoading, setAccountsLoading] = useState(true);
  const [accountsError, setAccountsError] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  /* ── Load accounts on mount ──────────────────────────────── */
  useEffect(() => {
    setAccountsLoading(true);
    setAccountsError(false);
    fetchAccounts()
      .then((data) => {
        setAccounts(data);
        setAccountsLoading(false);
      })
      .catch(() => {
        setAccountsError(true);
        setAccountsLoading(false);
      });
  }, []);

  /* ── Auto-scroll to bottom ───────────────────────────────── */
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatItems]);

  /* ── Auto-resize textarea ────────────────────────────────── */
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height =
        Math.min(textareaRef.current.scrollHeight, 120) + "px";
    }
  }, [input]);

  /* ── New chat ────────────────────────────────────────────── */
  const handleNewChat = useCallback(() => {
    setHistory([]);
    setChatItems([]);
    setInput("");
  }, []);

  /* ── Send message ────────────────────────────────────────── */
  const handleSend = useCallback(
    async (overrideMsg?: string) => {
      const text = (overrideMsg || input).trim();
      if (!text || isStreaming) return;

      const userMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: "user",
        content: text,
      };

      setInput("");
      setIsStreaming(true);

      // Add user message to visual items & history
      setChatItems((prev) => [
        ...prev,
        { kind: "message", data: userMsg },
        { kind: "thinking" },
      ]);

      const currentHistory = [...history, userMsg];
      let fullResponse = "";

      const onEvent = (event: StreamEvent) => {
        switch (event.type) {
          case "status":
            setChatItems((prev) => {
              // Replace thinking with status
              const items = prev.filter((i) => i.kind !== "thinking");
              return [...items, { kind: "status", data: event.content || "" }];
            });
            break;

          case "tool_call":
            setChatItems((prev) => {
              const items = prev.filter(
                (i) => i.kind !== "thinking" && i.kind !== "status"
              );
              return [
                ...items,
                {
                  kind: "tool_call",
                  data: {
                    type: "tool_call",
                    name: event.name || "",
                    args: event.args || {},
                  },
                },
              ];
            });
            break;

          case "tool_result":
            setChatItems((prev) => [
              ...prev,
              {
                kind: "tool_result",
                data: {
                  type: "tool_result",
                  name: event.name || "",
                  result: event.result || "",
                },
              },
              { kind: "thinking" },
            ]);
            break;

          case "token":
            fullResponse += event.content || "";
            setChatItems((prev) => {
              // Remove thinking, add or update streaming message
              const items = prev.filter(
                (i) => i.kind !== "thinking" && i.kind !== "status"
              );
              const lastItem = items[items.length - 1];
              if (
                lastItem?.kind === "message" &&
                lastItem.data.role === "assistant" &&
                lastItem.data.id === "streaming"
              ) {
                // Update the existing streaming message
                const updated = [...items];
                updated[updated.length - 1] = {
                  kind: "message",
                  data: {
                    id: "streaming",
                    role: "assistant",
                    content: fullResponse,
                  },
                };
                return updated;
              }
              return [
                ...items,
                {
                  kind: "message",
                  data: {
                    id: "streaming",
                    role: "assistant",
                    content: fullResponse,
                  },
                },
              ];
            });
            break;

          case "done":
            {
              const finalText = event.full_response || fullResponse;
              const assistantMsg: ChatMessage = {
                id: crypto.randomUUID(),
                role: "assistant",
                content: finalText,
              };

              setChatItems((prev) => {
                const items = prev.filter(
                  (i) =>
                    i.kind !== "thinking" &&
                    i.kind !== "status" &&
                    !(
                      i.kind === "message" &&
                      i.data.id === "streaming"
                    )
                );
                return [
                  ...items,
                  { kind: "message", data: assistantMsg },
                ];
              });

              setHistory((prev) => [...prev, userMsg, assistantMsg]);
              setIsStreaming(false);
            }
            break;

          case "error":
            setChatItems((prev) => {
              const items = prev.filter(
                (i) => i.kind !== "thinking" && i.kind !== "status"
              );
              return [
                ...items,
                {
                  kind: "message",
                  data: {
                    id: crypto.randomUUID(),
                    role: "assistant",
                    content: `⚠️ Error: ${event.content || "Something went wrong. Please try again."}`,
                  },
                },
              ];
            });
            setIsStreaming(false);
            break;
        }
      };

      try {
        await streamChat(text, currentHistory.slice(0, -1), selectedAccount, onEvent);
      } catch {
        onEvent({
          type: "error",
          content: "Connection failed. Is the backend running?",
        });
      }

      // If done event was missed, clean up
      setIsStreaming(false);
    },
    [input, isStreaming, history, selectedAccount]
  );

  /* ── Key handler (Enter to send, Shift+Enter for newline) ── */
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const isEmpty = chatItems.length === 0;

  /* ── Render ──────────────────────────────────────────────── */
  return (
    <div className="app-layout">
      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}
      <Sidebar
        accounts={accounts}
        selectedAccount={selectedAccount}
        onSelectAccount={(id) => { setSelectedAccount(id); setSidebarOpen(false); }}
        onNewChat={() => { handleNewChat(); setSidebarOpen(false); }}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        isLoading={accountsLoading}
        hasError={accountsError}
      />

      <main className="main-area">
        {/* Header */}
        <header className="chat-header">
          <button
            className="mobile-menu-btn"
            onClick={() => setSidebarOpen(true)}
            aria-label="Open menu"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 12h18M3 6h18M3 18h18" />
            </svg>
          </button>
          <div className="chat-header-dot" />
          <span className="chat-header-title">Atlas</span>
          <span className="chat-header-status">
            {selectedAccount
              ? `Account: ${selectedAccount}`
              : "No account selected"}
          </span>
        </header>

        {/* Messages */}
        <div className="messages-container">
          {isEmpty ? (
            <div className="welcome-container">
              <div className="welcome-icon">🏦</div>
              <h1 className="welcome-title">Welcome to Atlas Banking AI</h1>
              <p className="welcome-subtitle">
                I&apos;m your intelligent banking assistant, serving customers
                across Singapore, Malaysia, Indonesia, and Thailand. Select an
                account from the sidebar, then ask me anything.
              </p>
              <div className="welcome-chips">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    className="welcome-chip"
                    onClick={() => handleSend(s)}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            chatItems.map((item, i) => <ChatItemView key={i} item={item} />)
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="input-container">
          <div className="input-wrapper">
            <textarea
              ref={textareaRef}
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              aria-label="Chat message input"
              placeholder={
                selectedAccount
                  ? "Ask about your account, transactions, loans…"
                  : "Select an account first, or ask a general banking question…"
              }
              disabled={isStreaming}
            />
            <button
              className="send-btn"
              onClick={() => handleSend()}
              disabled={isStreaming || !input.trim()}
              aria-label="Send message"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M22 2L11 13" />
                <path d="M22 2L15 22L11 13L2 9L22 2Z" />
              </svg>
            </button>
          </div>
          <div className="input-disclaimer">
            Atlas Banking AI · Portfolio demo · Not a real financial institution
          </div>
        </div>
      </main>
    </div>
  );
}
