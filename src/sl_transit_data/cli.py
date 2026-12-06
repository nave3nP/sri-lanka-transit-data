import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Annotated
from zoneinfo import ZoneInfo

import typer

from .build import build_current_routes, write_fare_history, write_revision_review
from .publish import publish_dataset, rollback_dataset
from .sources.ntc import SOURCE_PAGES, discover_ntc_links

app = typer.Typer(help="Sri Lanka public transport data tools", no_args_is_help=True)


@app.command()
def discover(
    json_output: bool = typer.Option(False, "--json", help="Output JSON"),
    all_links: bool = typer.Option(False, "--all", help="Include general NTC navigation links"),
) -> None:
    """Discover current public transit resources linked by the NTC."""
    try:
        links = discover_ntc_links(include_navigation=all_links)
    except Exception as exc:  # CLI boundary
        typer.echo(f"Source discovery failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    if json_output:
        typer.echo(json.dumps([item.to_dict() for item in links], indent=2, ensure_ascii=False))
        return

    typer.echo("Official NTC source pages")
    for name, url in SOURCE_PAGES.items():
        typer.echo(f"  {name:15} {url}")

    typer.echo(f"\nDiscovered {len(links)} actionable resources")
    for item in links:
        effective = f" effective={item.effective_from}" if item.effective_from else ""
        typer.echo(f"  [{item.kind:11}] {item.label[:54]:54} {item.url}{effective}")


@app.command("build-routes")
def build_routes(
    output: Annotated[Path, typer.Option("--output", "-o", help="Output directory")] = Path("data/current"),
) -> None:
    """Build current inter-provincial route CSV/JSON from the NTC full-fare PDF."""
    try:
        records, source_url, csv_path, json_path = build_current_routes(output)
    except Exception as exc:  # CLI boundary
        typer.echo(f"Route build failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(f"Source: {source_url}")
    typer.echo(f"Extracted {len(records)} unique inter-provincial routes")
    typer.echo(f"CSV:  {csv_path}")
    typer.echo(f"JSON: {json_path}")


@app.command("build-history")
def build_history(
    sources: Annotated[list[str], typer.Argument(help="Official full-route fare PDF URLs")],
    output: Annotated[Path, typer.Option("--output", "-o")] = Path("data/current/fare-history.json"),
    as_of: Annotated[str | None, typer.Option("--as-of", help="Reference date (YYYY-MM-DD)")] = None,
) -> None:
    """Build fare history from full editions of the same official fare table."""
    try:
        reference_date = (
            date.fromisoformat(as_of) if as_of else datetime.now(ZoneInfo("Asia/Colombo")).date()
        )
        write_fare_history(sources, output, as_of=reference_date)
    except Exception as exc:  # CLI boundary
        typer.echo(f"Fare history build failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Fare history: {output}")


@app.command("review-revision")
def review_fare_revision(
    source: Annotated[str | None, typer.Argument(help="Official PDF URL; defaults to NTC discovery")] = None,
    baseline: Annotated[Path | None, typer.Option("--baseline", help="Accepted review JSON")] = None,
    output: Annotated[Path, typer.Option("--output", "-o")] = Path("data/review/revision.json"),
) -> None:
    """Review an official fare PDF and report changes for manual acceptance."""
    try:
        report = write_revision_review(source, baseline, output)
    except (KeyError, OSError, ValueError) as exc:
        typer.echo(f"Revision review failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Revision review ({report['status']}): {output}")
    if report["status"] == "invalid_candidate":
        typer.echo(str(report["error"]), err=True)
        raise typer.Exit(code=1)


@app.command("publish-dataset")
def publish_fares(
    accepted_reviews: Annotated[list[Path], typer.Argument(help="Manually accepted review JSON files")],
    store: Annotated[Path, typer.Option("--store")] = Path("data/published"),
) -> None:
    """Publish accepted reviews as a versioned web and mobile dataset."""
    try:
        version = publish_dataset(accepted_reviews, store, now=datetime.now(UTC))
    except (KeyError, OSError, ValueError) as exc:
        typer.echo(f"Dataset publish failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Published {version}: {store / 'current.json'}")


@app.command("rollback-dataset")
def rollback_fares(
    version: Annotated[str, typer.Argument(help="Previously published dataset version")],
    store: Annotated[Path, typer.Option("--store")] = Path("data/published"),
) -> None:
    """Switch the current pointer to a previously published dataset."""
    try:
        rollback_dataset(store, version)
    except (KeyError, OSError, ValueError) as exc:
        typer.echo(f"Dataset rollback failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Activated {version}: {store / 'current.json'}")


@app.command()
def stats(
    input_path: Annotated[Path, typer.Option("--input", "-i")] = Path("data/current/routes.json"),
) -> None:
    """Show simple statistics for a generated route dataset."""
    try:
        rows = json.loads(input_path.read_text(encoding="utf-8"))
    except Exception as exc:
        typer.echo(f"Could not read {input_path}: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    origins = {row["origin"] for row in rows}
    destinations = {row["destination"] for row in rows}
    with_normal = sum(row.get("normal_fare_lkr") is not None for row in rows)
    with_semi = sum(row.get("semi_luxury_fare_lkr") is not None for row in rows)
    with_luxury = sum(row.get("luxury_fare_lkr") is not None for row in rows)

    typer.echo(f"Routes:                {len(rows)}")
    typer.echo(f"Unique origins:        {len(origins)}")
    typer.echo(f"Unique destinations:   {len(destinations)}")
    typer.echo(f"Normal fares:          {with_normal}")
    typer.echo(f"Semi-luxury fares:     {with_semi}")
    typer.echo(f"Luxury/AC fares:       {with_luxury}")


if __name__ == "__main__":
    app()
