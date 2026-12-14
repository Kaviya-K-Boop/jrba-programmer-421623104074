import pytest
import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_edge_cases():
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out

def test_chargeable_weight_picks_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8

def test_parse_amount_with_commas_and_spaces():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980

def test_discount_percent_inclusive_thresholds():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10

def test_add_line_avoids_mutable_default_list():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert len(first) == 1
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]

def test_invoice_total_includes_first_line():
    res = billing.invoice_total([{"amount": 3000}, {"amount": 2500}])
    assert res == {"subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([{"amount": 4000}])["total"] == 4720
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}