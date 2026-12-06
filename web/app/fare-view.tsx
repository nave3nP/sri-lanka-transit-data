import type { FareEdition } from "../lib/fare-data";
import { fareLabel, formatDate, serviceLabels, services } from "../lib/presentation";

export function FareAmounts({ edition }: { edition: FareEdition }) {
  return (
    <dl className="fare-grid">
      {services.map((service) => (
        <div key={service}>
          <dt>{serviceLabels[service]}</dt>
          <dd>{edition.fares[service] === null
            ? <span className="missing">— <span className="sr-only">ගාස්තුව සඳහන් කර නැහැ</span></span>
            : fareLabel(edition.fares[service])}</dd>
        </div>
      ))}
    </dl>
  );
}

export function FareSource({ edition }: { edition: FareEdition }) {
  return (
    <div className="source-line">
      <span>ක්‍රියාත්මක දිනය <time dateTime={edition.effective_from}>{formatDate(edition.effective_from)}</time></span>
      <a href={edition.source_url}>නිල ගාස්තු වගුව</a>
    </div>
  );
}

export function DataUnavailable() {
  return (
    <main className="container content">
      <h1>බස් ගාස්තු</h1>
      <p className="notice error" role="alert">ගාස්තු දත්ත ලබාගන්න බැරි වුණා. කරුණාකර පිටුව නැවත පූරණය කරන්න.</p>
    </main>
  );
}
