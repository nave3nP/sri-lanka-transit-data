import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";
import "@fontsource/noto-sans-sinhala/400.css";
import "@fontsource/noto-sans-sinhala/600.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "ශ්‍රී ලංකා බස් ගාස්තු | Sri Lanka Fare Explorer",
  description: "නගර දෙකක් අතර නිල බස් ගාස්තු සහ ගාස්තු සංශෝධන සොයන්න.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="si">
      <body>
        <header className="site-header">
          <div className="container">
            <Link href="/" className="brand">
              <span className="brand-mark" aria-hidden="true"><i /><i /></span>
              <span lang="en">Sri Lanka Fare Explorer</span>
            </Link>
          </div>
        </header>
        {children}
      </body>
    </html>
  );
}
