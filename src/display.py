from rich.console import Console
from rich.table import Table

from src.models import ArbitrageOpportunity, SoldCard

console = Console()


def display_top_sold(cards: list[SoldCard], top_n: int = 10) -> None:
    """Display a rich table of the top N recently sold cards."""
    table = Table(
        title=f"Top {top_n} Recently Sold Baseball Cards",
        show_lines=True,
    )
    table.add_column("Rank", justify="right", style="bold", width=5)
    table.add_column("Card", min_width=40)
    table.add_column("Sold Price", justify="right", style="green")
    table.add_column("Date", width=12)
    table.add_column("Grade", width=10)

    for i, card in enumerate(cards[:top_n], 1):
        name = card.identity.display_name() if card.identity else card.title
        date_str = card.sold_date.strftime("%Y-%m-%d") if card.sold_date else "N/A"
        grade = ""
        if card.identity and card.identity.grade:
            grade = f"{card.identity.grading_company} {card.identity.grade}"

        table.add_row(
            str(i),
            name,
            f"${card.price:,.2f}",
            date_str,
            grade,
        )

    console.print()
    console.print(table)


def display_arbitrage(opportunities: list[ArbitrageOpportunity]) -> None:
    """Display a rich table of arbitrage opportunities."""
    if not opportunities:
        console.print("\n[yellow]No arbitrage opportunities found.[/yellow]")
        return

    table = Table(
        title="Arbitrage Opportunities",
        show_lines=True,
    )
    table.add_column("Card", min_width=35)
    table.add_column("Sold Price", justify="right", width=12)
    table.add_column("Active Price", justify="right", width=12)
    table.add_column("Delta ($)", justify="right", width=12)
    table.add_column("Delta (%)", justify="right", width=10)
    table.add_column("Match", justify="right", width=8)

    for opp in opportunities:
        sold_name = (
            opp.sold_card.identity.display_name()
            if opp.sold_card.identity
            else opp.sold_card.title
        )

        delta = opp.price_delta
        delta_pct = opp.price_delta_pct

        # Color coding: green = underpriced (buy opportunity), red = overpriced
        if delta_pct < -15:
            color = "green"
        elif delta_pct > 15:
            color = "red"
        else:
            color = "yellow"

        sign = "+" if delta >= 0 else ""
        pct_sign = "+" if delta_pct >= 0 else ""

        table.add_row(
            sold_name,
            f"${opp.sold_card.price:,.2f}",
            f"${opp.active_listing.price:,.2f}",
            f"[{color}]{sign}${delta:,.2f}[/{color}]",
            f"[{color}]{pct_sign}{delta_pct:.1f}%[/{color}]",
            f"{opp.match_score:.0f}%",
        )

    console.print()
    console.print(table)
    console.print()
    console.print(
        "[dim]Green = active listing underpriced vs recent sale (buy opportunity) | "
        "Red = overpriced | Yellow = fair value[/dim]"
    )
