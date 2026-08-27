"use client";

import { ChatItem } from "@/lib/types";
import ReactMarkdown from "react-markdown";

/* ────────────────────────────────────────────────────────────
   Friendly labels for tool names
   ──────────────────────────────────────────────────────────── */
const TOOL_LABELS: Record<string, string> = {
  list_demo_accounts: "📋 Listing available accounts",
  get_account_balance: "💰 Checking balance",
  get_transaction_history: "📊 Fetching transactions",
  check_fraud_alerts: "🛡️ Scanning for fraud alerts",
  calculate_loan_eligibility: "🏦 Calculating loan eligibility",
  get_exchange_rate: "💱 Looking up exchange rate",
  search_banking_faq: "🔍 Searching banking FAQ",
};

/* ────────────────────────────────────────────────────────────
   Render a single ChatItem
   ──────────────────────────────────────────────────────────── */
interface Props {
  item: ChatItem;
}

export default function ChatItemView({ item }: Props) {
  /* ── Thinking ───────────────────────────────────────────── */
  if (item.kind === "thinking") {
    return (
      <div className="thinking-indicator">
        <div className="thinking-dots">
          <span />
          <span />
          <span />
        </div>
        Atlas is thinking…
      </div>
    );
  }

  /* ── Status ─────────────────────────────────────────────── */
  if (item.kind === "status") {
    return (
      <div className="thinking-indicator">
        <div className="thinking-dots">
          <span />
          <span />
          <span />
        </div>
        {item.data}
      </div>
    );
  }

  /* ── Tool Call ──────────────────────────────────────────── */
  if (item.kind === "tool_call") {
    const label = TOOL_LABELS[item.data.name] || `🔧 ${item.data.name}`;
    return (
      <div className="tool-call-card">
        <div className="tool-call-header">
          <span className="tool-call-icon">⚙️</span>
          <span className="tool-call-label">Tool Call</span>
        </div>
        <div className="tool-call-name">{label}</div>
        {item.data.args && Object.keys(item.data.args).length > 0 && (
          <div className="tool-call-args">
            {JSON.stringify(item.data.args, null, 2)}
          </div>
        )}
      </div>
    );
  }

  /* ── Tool Result ────────────────────────────────────────── */
  if (item.kind === "tool_result") {
    return (
      <div className="tool-result-card">
        <div className="tool-result-header">
          <span className="tool-call-icon">✅</span>
          <span className="tool-result-label">Result received</span>
        </div>
        <div className="tool-result-data">
          {typeof item.data.result === "string"
            ? item.data.result.slice(0, 500)
            : JSON.stringify(item.data.result, null, 2).slice(0, 500)}
        </div>
      </div>
    );
  }

  /* ── Message ────────────────────────────────────────────── */
  if (item.kind === "message") {
    const msg = item.data;
    const isUser = msg.role === "user";

    return (
      <div className={`message-row ${isUser ? "user" : "ai"}`}>
        <div className={`message-avatar ${isUser ? "user" : "ai"}`}>
          {isUser ? "👤" : "A"}
        </div>
        <div className={`message-bubble ${isUser ? "user" : "ai"}`}>
          {isUser ? (
            <p>{msg.content}</p>
          ) : (
            <ReactMarkdown>{msg.content}</ReactMarkdown>
          )}
        </div>
      </div>
    );
  }

  return null;
}
