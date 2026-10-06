import json

import typer

from .sources.ntc import SOURCE_PAGES, discover_ntc_links

app = typer.Typer(help="Sri Lanka public transport data tools")


@app.command()
def discover(
    json_output: bool = typer.Option(False, "--json", help="Output JSON"),
) -> None:
    """Discover current public transit resources linked by the NTC."""
    try:
        links = discover_ntc_links()
    except Exception as exc:  # CLI boundary: show actionable network/server errors
        typer.echo(f"Source discovery failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    if json_output:
        typer.echo(json.dumps([item.to_dict() for item in links], indent=2, ensure_ascii=False))
        return

    typer.echo("Official NTC source pages")
    for name, url in SOURCE_PAGES.items():
        typer.echo(f"  {name:15} {url}")

    typer.echo(f"\nDiscovered {len(links)} linked resources")
    for item in links:
        typer.echo(f"  [{item.kind:9}] {item.label[:60]:60} {item.url}")


if __name__ == "__main__":
    app()
