import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "DVA Auditor Portal", description: "Independent DVA evidence and calculation review" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
