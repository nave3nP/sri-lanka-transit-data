import Link from "next/link";

export default function NotFound() {
  return (
    <main className="container content">
      <h1>මාර්ගය හමු වුණේ නැහැ</h1>
      <Link className="back-link" href="/">← බස් මාර්ග සොයන්න</Link>
    </main>
  );
}
