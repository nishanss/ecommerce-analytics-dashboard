import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Real-Time E-Commerce Analytics Dashboard",
  description: "A real-time e-commerce analytics dashboard: live orders, revenue trends, and system health in one view.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="font-body bg-bg text-ink antialiased">{children}</body>
    </html>
  );
}
