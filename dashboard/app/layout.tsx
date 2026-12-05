import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "UI-Vision · Design vs Code checker",
  description: "Checks whether a coded page visually matches its design.",
};

// System fonts only: the dashboard works offline (no font download needed).
export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="flex min-h-full flex-col font-sans">{children}</body>
    </html>
  );
}
