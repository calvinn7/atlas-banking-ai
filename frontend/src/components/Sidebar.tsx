"use client";

import { Account } from "@/lib/types";

interface SidebarProps {
  accounts: Account[];
  selectedAccount: string | null;
  onSelectAccount: (id: string) => void;
  onNewChat: () => void;
}

const FLAG: Record<string, string> = {
  Singapore: "🇸🇬",
  Malaysia: "🇲🇾",
  Indonesia: "🇮🇩",
  Thailand: "🇹🇭",
};

export default function Sidebar({
  accounts,
  selectedAccount,
  onSelectAccount,
  onNewChat,
}: SidebarProps) {
  return (
    <aside className="sidebar">
      {/* Brand */}
      <div className="sidebar-header">
        <div className="sidebar-brand">
          <div className="sidebar-logo">A</div>
          <div>
            <div className="sidebar-title">Atlas Banking</div>
            <div className="sidebar-subtitle">AI Assistant</div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="sidebar-content">
        <button className="new-chat-btn" onClick={onNewChat}>
          + New Conversation
        </button>

        <div className="sidebar-section-label">Demo Accounts</div>
        <div className="account-list">
          {accounts.map((account) => (
            <div
              key={account.account_id}
              className={`account-item ${
                selectedAccount === account.account_id ? "active" : ""
              }`}
              onClick={() => onSelectAccount(account.account_id)}
            >
              <div className="account-item-name">
                <span className="account-item-flag">
                  {FLAG[account.country] || "🏦"}
                </span>
                {account.customer_name}
              </div>
              <div className="account-item-meta">
                {account.account_id} · {account.currency} ·{" "}
                {account.account_type}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <div className="sidebar-footer">
        <div className="sidebar-footer-text">
          Built with LangGraph + Gemini 2.5 Flash
          <br />
          Portfolio demo — not a real bank
        </div>
      </div>
    </aside>
  );
}
