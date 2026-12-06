import Link from "next/link";
import { readFareData, routeSlug } from "../lib/fare-data";
import { formatDate, journeyUrl, serviceLabels, services, type Service } from "../lib/presentation";
import { DataUnavailable, FareAmounts, FareSource } from "./fare-view";
import { TownSearch } from "./town-search";

export const dynamic = "force-dynamic";

export default async function HomePage({ searchParams }: {
  searchParams: Promise<{ from?: string; to?: string; service?: string }>;
}) {
  const [result, query] = await Promise.all([readFareData(), searchParams]);
  if (!result) return <DataUnavailable />;

  const { dataset, pointer, isSample } = result;
  const towns = new Map(dataset.places.map((place) => [place.id, place]));
  const featured = dataset.routes.find((route) => route.route_id === "1:colombo:kandy" && route.current)
    ?? dataset.routes.find((route) => route.current);
  const requested = query.from !== undefined || query.to !== undefined;
  const from = towns.get(requested ? query.from ?? "" : featured?.origin_id ?? "");
  const to = towns.get(requested ? query.to ?? "" : featured?.destination_id ?? "");
  const valid = Boolean(from && to && from.id !== to.id);
  const service = services.find((key) => key === query.service);
  const matches = valid
    ? dataset.routes.filter((route) => route.origin_id === from?.id && route.destination_id === to?.id)
    : [];
  const results = service
    ? matches.filter((route) => route.current?.fares[service] != null)
      .sort((left, right) => Number(left.current?.fares[service]) - Number(right.current?.fares[service]))
    : matches;

  return (
    <main className="container content">
      <section className="journey-panel" aria-labelledby="page-title">
        <div className="journey-copy">
          <h1 id="page-title">බස් ගාස්තු සොයන්න</h1>
          <p>නගර දෙකක් තෝරලා සම්පූර්ණ බස් මාර්ග ගාස්තු සසඳන්න.</p>
        </div>
        <TownSearch key={`${from?.id}:${to?.id}`} places={dataset.places} from={from?.id ?? ""} to={to?.id ?? ""} />
      </section>

      <section className="results" aria-labelledby="results-title">
        <div className="results-heading">
          <div>
            <h2 id="results-title">{valid ? <>{from?.name_si} <span className="heading-arrow">→</span> {to?.name_si}</> : "බස් මාර්ග"}</h2>
            {valid && <p className="quiet">සම්පූර්ණ මාර්ග ගාස්තු · ප්‍රතිඵල {results.length}ක්</p>}
          </div>
          {isSample && <p className="coverage">සාම්පල දත්ත · මාර්ග {dataset.routes.length}ක්</p>}
        </div>
        {valid && from && to && matches.length > 0 && (
          <nav className="service-filter" aria-label="සේවා වර්ගය">
            {([undefined, ...services] as Array<Service | undefined>).map((option) => (
              <Link key={option ?? "all"} href={journeyUrl(from.id, to.id, option)}
                aria-current={service === option ? "page" : undefined} scroll={false}>
                {option ? serviceLabels[option] : "සියලු සේවා"}
              </Link>
            ))}
          </nav>
        )}
        {!valid && (
          <p className="notice">{requested ? "වෙනස් නගර දෙකක් ලැයිස්තුවෙන් තෝරන්න." : "මාර්ග සෙවීමට නගර දෙකක් තෝරන්න."}</p>
        )}
        {valid && !results.length && (
          <p className="notice" role="status">{matches.length
            ? "තෝරාගත් සේවා වර්ගයට නිල ගාස්තුවක් හමු වුණේ නැහැ."
            : "මේ දිශාවට ගැළපෙන මාර්ගයක් දැනට ඇති නිල දත්තවල හමු වුණේ නැහැ."}</p>
        )}
        <div className="route-list">
          {results.map((route) => (
            <article key={route.route_id} className="fare-sheet">
              <div className="sheet-heading">
                <h3><span>මාර්ග අංකය</span> {route.route_number}</h3>
                <Link href={`/routes/${routeSlug(route.route_id)}`}
                  aria-label={`මාර්ග අංක ${route.route_number} ගාස්තු ඉතිහාසය`}>
                  ගාස්තු ඉතිහාසය <span aria-hidden="true">→</span>
                </Link>
              </div>
              {route.current ? <><FareAmounts edition={route.current} /><FareSource edition={route.current} /></>
                : <p className="sheet-note">වත්මන් ගාස්තුව නිල දත්තවලින් තහවුරු වී නැහැ.</p>}
            </article>
          ))}
        </div>
        <p className="source-status">මූලාශ්‍රය අවසන් වරට පරීක්ෂා කළ දිනය <time dateTime={pointer.last_successful_source_check_at}>{formatDate(pointer.last_successful_source_check_at)}</time></p>
      </section>
    </main>
  );
}
