import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Atlas Banking AI — Intelligent Financial Assistant",
  description:
    "AI-powered banking assistant serving Southeast Asia. Check balances, review transactions, calculate loans, and get instant answers to banking queries.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
