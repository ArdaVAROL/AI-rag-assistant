import type { Metadata } from "next";
import type { ReactNode } from "react";

import { NavBar } from "@/components/nav-bar";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI RAG Assistant",
  description: "Minimal frontend for collections, documents, and chat.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <div className="app-shell">
          <NavBar />
          <main className="page-shell">{children}</main>
        </div>
      </body>
    </html>
  );
}
