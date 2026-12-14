"""Fetch a bounded, agency-level aggregate from NYC Open Data for the synthetic pilot."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode
import subprocess

ENDPOINT = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
QUERY = {
    "$select": "date_extract_y(created_date) as year, agency, complaint_type, count(*) as requests, "
               "count(closed_date) as closure_stamps",
    "$where": "((created_date >= '2024-01-01T00:00:00' and created_date < '2024-02-01T00:00:00') or "
              "(created_date >= '2025-01-01T00:00:00' and created_date < '2025-02-01T00:00:00')) and "
              "complaint_type in ('Street Condition','Street Light Condition','Water System','Sewer')",
    "$group": "date_extract_y(created_date), agency, complaint_type",
    "$having": "count(*) >= 25",
    "$order": "year, agency, complaint_type",
    "$limit": "50",
}
SOURCE = "https://data.cityofnewyork.us/Social-Services/311-Service-Requests/erm2-nwe9"
TERMS = "https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje/"
PERMISSION = "https://www.nyc.gov/opendata/get-started/FAQs"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--accessed-on", required=True)
    args = parser.parse_args()
    url = ENDPOINT + "?" + urlencode(QUERY)
    raw = subprocess.run(
        ["curl", "--fail", "--silent", "--show-error", "--proto", "=https", "--max-time", "20",
         "--max-filesize", "24000", url],
        capture_output=True, check=True, timeout=23,
    ).stdout
    if len(raw) > 24000:
        raise ValueError("unexpected response size")
    data = json.loads(raw)
    keys = {"year", "agency", "complaint_type", "requests", "closure_stamps"}
    if not isinstance(data, list) or not 1 <= len(data) < 50 or any(
        set(row) != keys or not 25 <= int(row["requests"]) or
        not 0 <= int(row["closure_stamps"]) <= int(row["requests"]) for row in data
    ):
        raise ValueError("unexpected source schema, truncation, or counts")
    result = {
        "source_id": "NYC311-AGG", "dataset": "NYC Open Data 311 Service Requests from 2020 to Present",
        "dataset_url": SOURCE, "terms_url": TERMS, "permissions_url": PERMISSION,
        "accessed_on": args.accessed_on, "url": url, "raw_response_sha256": sha256(raw).hexdigest(),
        "privacy_scope": "Server-side aggregate. No request IDs, addresses, coordinates, or free text. "
                         "Cells with fewer than 25 requests were excluded.",
        "rows": data,
    }
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(f"Verified {len(data)} aggregate groups")


if __name__ == "__main__":
    main()
