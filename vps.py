"""Command-line tools for Vaigai Parcel Service."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Codex), checked by me
def load_bookings(path):
    """Load valid bookings and collect rejected rows."""
    hub = Hub("Vaigai Parcel Service")
    rejected = []
    with open(path, newline="", encoding="utf-8") as source:
        reader = csv.reader(source)
        next(reader, None)
        for row in reader:
            line = reader.line_num
            if not row or all(not value.strip() for value in row):
                continue
            values = [value.strip() for value in row]
            if len(values) != 5:
                rejected.append(
                    {
                        "line": line,
                        "reason": f"Expected 5 values, got {len(values)}",
                    }
                )
                continue
            try:
                weight = float(values[3])
            except ValueError:
                rejected.append({"line": line, "reason": "weight is not a number"})
                continue
            try:
                parcel = make_parcel(
                    values[0], values[1], values[2], weight, values[4]
                )
                hub.add(parcel)
            except ValueError as error:
                rejected.append({"line": line, "reason": str(error)})
    return hub, rejected


def _format_number(value):
    """Format a number without unnecessary trailing zeros."""
    return f"{value:g}"


# AI-assisted (Codex), checked by me
def _summary(path):
    """Print the booking summary."""
    hub, rejected = load_bookings(path)
    service_counts = Counter(parcel.service for parcel in hub)
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {_format_number(hub.total_revenue())}")
    print(
        "By service: "
        f"express={service_counts['express']}, "
        f"fragile={service_counts['fragile']}, "
        f"standard={service_counts['standard']}"
    )
    return 0


# AI-assisted (Codex), checked by me
def _export(path, output_path):
    """Write valid bookings and rejected rows to JSON."""
    hub, rejected = load_bookings(path)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],
    }
    with output.open("w", encoding="utf-8") as destination:
        json.dump(report, destination, indent=2)
        destination.write("\n")
    print(f"Wrote {output_path} ({len(hub)} parcels)")
    return 0


# AI-assisted (Codex), checked by me
def _route(start, end, roads_path):
    """Print the shortest route or report that no route exists."""
    with open(roads_path, newline="", encoding="utf-8") as source:
        reader = csv.reader(source)
        next(reader, None)
        rows = []
        for row in reader:
            if row:
                rows.append((row[0].strip(), row[1].strip(), float(row[2].strip())))
    graph = build_graph(rows)
    distance, path = shortest_route(graph, start, end)
    if distance is None:
        print(f"No route from {start} to {end}")
    else:
        route_text = " -> ".join(path)
        print(f"{route_text} ({_format_number(distance)} km)")
    return 0


# AI-assisted (Codex), checked by me
def main(argv=None):
    """Parse CLI arguments and return an exit code."""
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service tools")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("bookings")

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("bookings")
    export_parser.add_argument("output")

    route_parser = subparsers.add_parser("route")
    route_parser.add_argument("start")
    route_parser.add_argument("end")
    route_parser.add_argument("--roads", default="data/roads.csv")

    args = parser.parse_args(argv)
    try:
        if args.command == "summary":
            return _summary(args.bookings)
        if args.command == "export":
            return _export(args.bookings, args.output)
        return _route(args.start, args.end, args.roads)
    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
