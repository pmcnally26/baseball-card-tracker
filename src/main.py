import sys

from rich.console import Console

from src.auth import EbayAuth
from src.config import Config, load_config
from src.display import display_arbitrage, display_top_sold
from src.models import ArbitrageOpportunity
from src.parsing.matcher import find_best_match
from src.parsing.title_parser import parse_title
from src.providers.base import ActiveListingsProvider, SoldDataProvider
from src.providers.browse import BrowseApiProvider
from src.providers.scraper import EbaySoldScraper

console = Console()


def create_sold_provider(config: Config) -> SoldDataProvider:
    if config.sold_data_provider == "insights":
        from src.providers.insights import MarketplaceInsightsProvider

        auth = EbayAuth(config)
        return MarketplaceInsightsProvider(config, auth)
    return EbaySoldScraper(config)


def create_active_provider(config: Config) -> ActiveListingsProvider:
    auth = EbayAuth(config)
    return BrowseApiProvider(config, auth)


def run(config: Config) -> None:
    console.print("[bold]Baseball Card Tracker[/bold]")
    console.print(f"Keywords: {config.search_keywords}")
    console.print(f"Looking back: {config.sold_days_back} days")
    console.print()

    # 1. Fetch sold cards
    sold_provider = create_sold_provider(config)
    console.print("[dim]Fetching recently sold cards...[/dim]")
    sold_cards = sold_provider.fetch_sold(
        config.search_keywords, config.sold_days_back
    )

    if not sold_cards:
        console.print("[red]No sold cards found. Try broader keywords.[/red]")
        return

    console.print(f"[dim]Found {len(sold_cards)} sold listings.[/dim]")

    # 2. Parse titles
    for card in sold_cards:
        card.identity = parse_title(card.title)

    # 3. Take top N by price
    top_cards = sold_cards[: config.top_n]

    # 4. Display top sold cards
    display_top_sold(top_cards, config.top_n)

    # 5. Search active listings for each top card and find matches
    active_provider = create_active_provider(config)
    opportunities: list[ArbitrageOpportunity] = []

    console.print()
    console.print("[dim]Searching active listings for arbitrage...[/dim]")

    for card in top_cards:
        if not card.identity:
            continue
        query = card.identity.search_query()
        if not query.strip():
            continue

        active_listings = active_provider.search_active(query, limit=20)

        # Parse active listing titles
        for listing in active_listings:
            listing.identity = parse_title(listing.title)

        best_match, score = find_best_match(
            card, active_listings, config.match_threshold
        )

        if best_match:
            opportunities.append(
                ArbitrageOpportunity(
                    sold_card=card,
                    active_listing=best_match,
                    match_score=score,
                )
            )

    # 6. Sort opportunities by delta percentage (best deals first)
    opportunities.sort(key=lambda o: o.price_delta_pct)

    # 7. Display arbitrage table
    display_arbitrage(opportunities)


def main() -> None:
    try:
        config = load_config()
    except ValueError as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        sys.exit(1)

    try:
        run(config)
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
