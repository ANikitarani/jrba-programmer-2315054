import json

import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel(
        "VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard"
    )
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_chargeable_weight_uses_maximum():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_handles_rs_and_commas():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_uses_inclusive_thresholds():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_uses_fresh_list_when_no_lines_given():
    billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_includes_first_line():
    assert billing.invoice_total(
        [{"amount": 3000}, {"amount": 2500}]
    ) == {"subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([]) == {
        "subtotal": 0, "discount": 0, "gst": 0, "total": 0
    }


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----
def test_binary_search_missing_and_empty():
    assert algorithms.binary_search([3, 8, 15, 21], 9) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_is_stable_and_does_not_modify_input():
    items = [("VPS1003", "Karur"), ("VPS1001", "Madurai"),
             ("VPS1002", "Thanjavur"), ("VPS1011", "Madurai")]
    original = list(items)
    result = algorithms.merge_sort(items, key=lambda row: row[1])
    assert result == [
        ("VPS1003", "Karur"),
        ("VPS1001", "Madurai"),
        ("VPS1011", "Madurai"),
        ("VPS1002", "Thanjavur"),
    ]
    assert items == original


def test_find_duplicates_is_sorted():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]


def test_top_k_heaviest_ties_use_smaller_id():
    parcels = [("VPS1003", 12), ("VPS1013", 12), ("VPS1012", 18.4)]
    assert algorithms.top_k_heaviest(parcels, 2) == ["VPS1012", "VPS1003"]
    assert algorithms.top_k_heaviest(parcels, 0) == []


def test_build_graph_and_shortest_route():
    graph = algorithms.build_graph(
        [("A", "B", 4), ("B", "C", 3), ("A", "C", 9)]
    )
    assert graph == {"A": {"B": 4, "C": 9}, "B": {"A": 4, "C": 3},
                     "C": {"B": 3, "A": 9}}
    assert algorithms.shortest_route(graph, "A", "C") == (7, ["A", "B", "C"])


def test_shortest_route_no_route_same_and_unknown():
    graph = algorithms.build_graph([("A", "B", 2), ("C", "D", 3)])
    assert algorithms.shortest_route(graph, "A", "D") == (None, [])
    assert algorithms.shortest_route(graph, "A", "A") == (0, ["A"])
    with pytest.raises(ValueError, match="Unknown town: Z"):
        algorithms.shortest_route(graph, "Z", "A")


@pytest.mark.parametrize(
    "parcel_id,sender,destination,weight",
    [
        ("VPS12", "A", "B", 2),
        ("VPS1001", "", "B", 2),
        ("VPS1001", "A", " ", 2),
        ("VPS1001", "A", "B", True),
        ("VPS1001", "A", "B", "5"),
        ("VPS1001", "A", "B", 0),
        ("VPS1001", "A", "B", 30.5),
    ],
)
def test_parcel_constructor_rejects_bad_input(
    parcel_id, sender, destination, weight
):
    with pytest.raises(ValueError):
        models.StandardParcel(parcel_id, sender, destination, weight)


def test_parcel_status_history_and_invalid_change():
    parcel = models.make_parcel(
        "VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard"
    )
    parcel.advance()
    parcel.advance()
    parcel.advance()
    assert parcel.history == [
        "BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"
    ]
    with pytest.raises(models.InvalidStatusError):
        parcel.advance()
    returned = models.make_parcel(
        "VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express"
    )
    with pytest.raises(models.InvalidStatusError):
        returned.mark_returned()


def test_make_parcel_dict_repr_and_unknown_service():
    parcel = models.make_parcel(
        "VPS1003", "Arul Pharma", "Karur", 12, "fragile"
    )
    assert isinstance(parcel, models.StandardParcel)
    assert parcel.charge() == 305
    assert parcel.to_dict()["charge"] == 305
    assert repr(parcel) == (
        "FragileParcel('VPS1003', 'Karur', 12 kg, BOOKED)"
    )
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1004", "A", "B", 1, "overnight")


def test_hub_operations():
    hub = models.Hub("VPS")
    standard = models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard")
    express = models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express")
    fragile = models.make_parcel("VPS1003", "C", "Karur", 12, "fragile")
    for parcel in (standard, express, fragile):
        hub.add(parcel)
    assert len(hub) == 3
    assert hub.find("VPS9999") is None
    assert hub.parcels_for("Madurai") == [standard]
    assert hub.total_revenue() == 495
    assert hub.count_by_status() == {"BOOKED": 3}
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(express)


def test_load_bookings_uses_physical_line_numbers():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"


def test_export_writes_required_json(tmp_path):
    output = tmp_path / "nested" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(output)]) == 0
    report = json.loads(output.read_text(encoding="utf-8"))
    assert list(report) == ["valid_count", "rejected", "total_charge", "parcels"]
    assert report["valid_count"] == 11
    assert report["total_charge"] == 2085
    assert report["parcels"][0]["parcel_id"] == "VPS1001"


def test_route_no_route_and_missing_file(capsys):
    assert vps.main(
        ["route", "Tiruchirappalli", "Rameswaram"]
    ) == 0
    assert capsys.readouterr().out == (
        "No route from Tiruchirappalli to Rameswaram\n"
    )
    assert vps.main(["summary", "missing.csv"]) == 1
    assert capsys.readouterr().err == "Error: file not found: missing.csv\n"


def test_unknown_town_error(capsys):
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert capsys.readouterr().err == "Error: Unknown town: Trichy\n"
