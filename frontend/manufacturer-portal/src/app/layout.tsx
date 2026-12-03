import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "India DVA Control Tower", description: "Evidence-led domestic value addition workspace" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
