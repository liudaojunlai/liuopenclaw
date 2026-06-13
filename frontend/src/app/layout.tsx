import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Mini-OpenClaw",
  description: "A lightweight AI Agent with file-based memory",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN" className="h-full antialiased">
      <body className="h-full bg-[#fafafa]">{children}</body>
    </html>
  );
}
