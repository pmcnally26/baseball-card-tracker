import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.parsing.title_parser import parse_title


def test_basic_card():
    result = parse_title("2023 Topps Chrome Mike Trout #1 PSA 10")
    assert result.year == "2023"
    assert result.set_name == "Topps Chrome"
    assert "Trout" in result.player
    assert result.card_number == "1"
    assert result.grading_company == "PSA"
    assert result.grade == "10"


def test_bowman_rookie():
    result = parse_title("2024 Bowman Chrome Paul Skenes #BCP-1 RC Refractor")
    assert result.year == "2024"
    assert result.set_name == "Bowman Chrome"
    assert "Skenes" in result.player
    assert result.card_number == "BCP-1"
    assert result.is_rookie is True
    assert result.parallel == "Refractor"


def test_bgs_grade():
    result = parse_title("1989 Upper Deck Ken Griffey Jr. #1 BGS 9.5")
    assert result.year == "1989"
    assert result.set_name == "Upper Deck"
    assert "Griffey" in result.player
    assert result.grading_company == "BGS"
    assert result.grade == "9.5"


def test_no_grade():
    result = parse_title("2022 Topps Series 1 Julio Rodriguez #659 RC")
    assert result.year == "2022"
    assert result.set_name == "Topps Series 1"
    assert "Rodriguez" in result.player
    assert result.card_number == "659"
    assert result.is_rookie is True
    assert result.grade == ""


def test_parallel_variant():
    result = parse_title("2023 Panini Prizm Gunnar Henderson Gold Refractor #45")
    assert result.year == "2023"
    assert result.set_name == "Panini Prizm"
    assert "Henderson" in result.player
    assert result.parallel == "Gold Refractor"


def test_search_query():
    result = parse_title("2023 Topps Chrome Mike Trout #1 PSA 10")
    query = result.search_query()
    assert "2023" in query
    assert "Trout" in query
    assert "Topps Chrome" in query
    assert "PSA 10" in query


def test_display_name():
    result = parse_title("2024 Bowman Chrome Paul Skenes #BCP-1 RC Refractor")
    name = result.display_name()
    assert "2024" in name
    assert "Bowman Chrome" in name
    assert "Skenes" in name
    assert "RC" in name


def test_empty_title():
    result = parse_title("")
    assert result.player == ""
    assert result.year == ""
    assert result.set_name == ""
