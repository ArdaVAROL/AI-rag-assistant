"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/", label: "Dashboard" },
  { href: "/collections", label: "Collections" },
  { href: "/documents", label: "Documents" },
  { href: "/chat", label: "Chat" },
];

export function NavBar() {
  const pathname = usePathname();

  return (
    <nav className="nav">
      <div className="brand">
        <span className="brand-mark">AR</span>
        <div>
          <p>AI RAG Assistant</p>
          <span>Local-first knowledge workspace</span>
        </div>
      </div>
      <div className="nav-links">
        {links.map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className={pathname === link.href ? "nav-link active" : "nav-link"}
          >
            {link.label}
          </Link>
        ))}
      </div>
    </nav>
  );
}
