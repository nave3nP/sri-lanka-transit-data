import Link from "next/link";
import { notFound } from "next/navigation";
import { readFareData, routeSlug } from "../../../lib/fare-data";
import { formatDate, journeyUrl } from "../../../lib/presentation";
import { DataUnavailable, FareAmounts, FareSource } from "../../fare-view";

export const dynamic = "force-dynamic";

export default async function RoutePage({ params }: { params: Promise<{ id: string }> }) {
  const [{ id }, result] = await Promise.all([params, readFareData()]);
  if (!result) return <DataUnavailable />;
  const { dataset } = result;
  const route = dataset.routes.find((item) => routeSlug(item.route_id) === id);
  if (!route) notFound();
  const from = dataset.places.find((place) => place.id === route.origin_id);
  const to = dataset.places.find((place) => place.id === route.destination_id);

  return (
    <main className="container content route-detail">
      <Link className="back-link" href={journeyUrl(route.origin_id, route.destination_id)}>← මාර්ග ප්‍රතිඵල</Link>
      <p className="route-id">මාර්ග අංකය {route.route_number}</p>
      <h1>{from?.name_si} <span className="heading-arrow">→</span> {to?.name_si}</h1>
      <section className="fare-sheet current-sheet" aria-labelledby="current-title">
        <div className="sheet-heading"><h2 id="current-title">වත්මන් සම්පූර්ණ ගාස්තු</h2></div>
        {route.current ? <><FareAmounts edition={route.current} /><FareSource edition={route.current} /></>
          : <p className="sheet-note">වත්මන් ගාස්තුව නිල දත්තවලින් තහවුරු වී නැහැ.</p>}
      </section>
      {([
        { label: "ඉදිරියේ ක්‍රියාත්මක වන ගාස්තු", id: "upcoming", editions: route.upcoming },
        { label: "ගාස්තු සංශෝධන ඉතිහාසය", id: "history", editions: route.history },
      ]).map(({ label, id: sectionId, editions }) => (
        (editions.length > 0 || sectionId === "history") && (
          <section className="revision-section" key={sectionId} aria-labelledby={sectionId}>
            <h2 id={sectionId}>{label}</h2>
            {editions.length === 0 && <p className="notice">තහවුරු කළ ගාස්තු ඉතිහාසයක් හමු වුණේ නැහැ.</p>}
            {editions.map((edition) => (
              <article key={edition.effective_from} className="fare-sheet">
                <div className="sheet-heading"><h3><time dateTime={edition.effective_from}>{formatDate(edition.effective_from)}</time></h3></div>
                <FareAmounts edition={edition} />
                <FareSource edition={edition} />
              </article>
            ))}
          </section>
        )
      ))}
    </main>
  );
}
