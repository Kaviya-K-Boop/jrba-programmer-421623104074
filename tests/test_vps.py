import csv
import json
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


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----

def test_round_up_kg_edge_cases():
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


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


def test_merge_sort_stability_and_non_mutation():
    original = [
        ("VPS1003", "Karur"),
        ("VPS1001", "Madurai"),
        ("VPS1002", "Thanjavur"),
        ("VPS1011", "Madurai"),
        ("VPS1005", "Kumbakonam"),
    ]
    snapshot = list(original)
    sorted_list = algorithms.merge_sort(original, key=lambda r: r[1])
    assert original == snapshot
    assert [r[0] for r in sorted_list] == ["VPS1003", "VPS1005", "VPS1001", "VPS1011", "VPS1002"]


def test_find_duplicates_and_top_k_heaviest():
    dups = algorithms.find_duplicates(["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1001"])
    assert dups == ["VPS1002", "VPS1005"]

    parcels = [("VPS1003", 12), ("VPS1012", 18.4), ("VPS1013", 12), ("VPS1002", 0.8)]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []


def test_shortest_route_and_unknown_town():
    with open("data/roads.csv", encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    graph = algorithms.build_graph(rows)
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Trichy", "Madurai")


def test_parcel_validation_errors():
    with pytest.raises(ValueError):
        models.StandardParcel("VPS12", "A", "B", 5)
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "   ", "Madurai", 5)
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "A", "B", True)
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "A", "B", "5")
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", "A", "B", 30.5)
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 5, "overnight")


def test_parcel_subclasses_and_status_transitions():
    exp = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    frag = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    assert exp.charge() == 90
    assert frag.charge() == 305
    assert isinstance(frag, models.StandardParcel)

    with pytest.raises(models.InvalidStatusError):
        exp.mark_returned()

    exp.advance()
    exp.advance()
    exp.advance()
    assert exp.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        exp.advance()


def test_hub_operations_and_revenue():
    hub = models.Hub("Tiruchirappalli")
    p1 = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    p2 = models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express")
    hub.add(p1)
    hub.add(p2)
    assert len(hub) == 2
    assert hub.total_revenue() == 190
    assert hub.find("VPS9999") is None

    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express"))

    p2.advance()
    p2.mark_returned()
    assert hub.total_revenue() == 100
    assert hub.count_by_status() == {"BOOKED": 1, "RETURNED": 1}


def test_vps_export_and_route_cli(tmp_path, capsys):
    out_file = tmp_path / "nested" / "report.json"
    code = vps.main(["export", "data/bookings.csv", str(out_file)])
    assert code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["valid_count"] == 11
    assert len(data["rejected"]) == 7
    assert data["total_charge"] == 2085

    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert "No route from Tiruchirappalli to Rameswaram" in capsys.readouterr().out


def test_vps_cli_errors_return_one(capsys):
    assert vps.main(["summary", "missing_file.csv"]) == 1
    assert "Error: file not found: missing_file.csv" in capsys.readouterr().err

    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err