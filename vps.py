import argparse
import csv
import json
import os
import sys
from algorithms import build_graph, merge_sort, shortest_route
from models import Hub, make_parcel


# AI-assisted (Gemini), checked by me
def load_bookings(path):
    """Read bookings CSV, returning (hub, rejected_rows) without crashing on bad rows."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for line_num, row in enumerate(reader, start=1):
            if line_num == 1:
                continue
            if not row or all(cell.strip() == "" for cell in row):
                continue

            cleaned = [cell.strip() for cell in row]
            if len(cleaned) != 5:
                rejected.append({
                    "line": line_num,
                    "reason": f"Expected 5 values, got {len(cleaned)}",
                })
                continue

            parcel_id, sender, destination, weight_str, service = cleaned
            try:
                weight_kg = float(weight_str)
            except ValueError:
                rejected.append({
                    "line": line_num,
                    "reason": f"Invalid weight_kg: {weight_str}",
                })
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as err:
                rejected.append({
                    "line": line_num,
                    "reason": str(err),
                })

    return hub, rejected


def cmd_summary(bookings_path):
    try:
        hub, rejected = load_bookings(bookings_path)
    except FileNotFoundError:
        print(f"Error: file not found: {bookings_path}", file=sys.stderr)
        return 1

    valid_list = list(hub)
    service_counts = {}
    for p in valid_list:
        service_counts[p.service] = service_counts.get(p.service, 0) + 1

    sorted_services = merge_sort(list(service_counts.keys()))
    service_str = ", ".join(f"{srv}={service_counts[srv]}" for srv in sorted_services)

    print(f"Valid bookings: {len(valid_list)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {service_str}")
    return 0


def cmd_export(bookings_path, output_path):
    try:
        hub, rejected = load_bookings(bookings_path)
    except FileNotFoundError:
        print(f"Error: file not found: {bookings_path}", file=sys.stderr)
        return 1

    valid_list = list(hub)
    payload = {
        "valid_count": len(valid_list),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [p.to_dict() for p in valid_list],
    }

    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    with open(output_path, mode="w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Wrote {output_path} ({len(valid_list)} parcels)")
    return 0


def cmd_route(start, end, roads_path):
    try:
        with open(roads_path, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = [row for i, row in enumerate(reader) if i > 0 and row]
    except FileNotFoundError:
        print(f"Error: file not found: {roads_path}", file=sys.stderr)
        return 1

    graph = build_graph(rows)
    try:
        total_km, path = shortest_route(graph, start, end)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    if total_km is None:
        print(f"No route from {start} to {end}")
    else:
        print(f"{' -> '.join(path)} ({total_km} km)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="vps", description="Vaigai Parcel Service CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_summary = subparsers.add_parser("summary", help="Show booking summary")
    p_summary.add_argument("bookings", help="Path to bookings CSV")

    p_export = subparsers.add_parser("export", help="Export valid bookings to JSON")
    p_export.add_argument("bookings", help="Path to bookings CSV")
    p_export.add_argument("output", help="Path to output JSON file")

    p_route = subparsers.add_parser("route", help="Find shortest route between two towns")
    p_route.add_argument("start", help="Origin town")
    p_route.add_argument("end", help="Destination town")
    p_route.add_argument("--roads", default="data/roads.csv", help="Path to roads CSV")

    args = parser.parse_args(argv)

    if args.command == "summary":
        return cmd_summary(args.bookings)
    elif args.command == "export":
        return cmd_export(args.bookings, args.output)
    elif args.command == "route":
        return cmd_route(args.start, args.end, args.roads)
    return 1


if __name__ == "__main__":
    sys.exit(main())