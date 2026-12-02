import argparse
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


DATBIKE_API = "https://dat.bike/wp-json/wp/v2"
PHOTON_API = "https://photon.komoot.io/api/"
USER_AGENT = "DatBikeCareLocationImport/1.0"
STOP_WORDS = {
    "bike",
    "city",
    "dat",
    "store",
    "the",
    "va",
    "xe",
    "dien",
    "motor",
}


def fetch_json(url: str) -> tuple[object, dict[str, str]]:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response), {
                key.lower(): value for key, value in response.headers.items()
            }
    except (HTTPError, URLError) as error:
        raise RuntimeError(f"Location source request failed: {url}") from error


def normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    ascii_text = "".join(
        character
        for character in decomposed
        if not unicodedata.combining(character)
    )
    return re.sub(r"[^a-z0-9]+", " ", ascii_text).strip()


def get_terms() -> dict[int, dict]:
    terms: dict[int, dict] = {}
    for page in range(1, 10):
        data, headers = fetch_json(
            f"{DATBIKE_API}/store_region?"
            + urlencode(
                {
                    "per_page": 100,
                    "page": page,
                    "_fields": "id,name,parent",
                }
            )
        )
        terms.update({item["id"]: item for item in data})
        if page >= int(headers.get("x-wp-totalpages", "1")):
            break
    return terms


def get_candidate(
    query: str,
    branch_name: str,
    region_terms: list[dict],
) -> tuple[dict | None, str]:
    params = urlencode({"q": query, "limit": 10})
    data, _ = fetch_json(f"{PHOTON_API}?{params}")
    expected_city_terms = [
        normalize(term["name"])
        for term in region_terms
        if term.get("parent", 0) == 0
    ]
    expected_area_terms = [
        normalize(re.sub(r"^(phuong|xa)\s+", "", term["name"]))
        for term in region_terms
        if term.get("parent", 0) != 0
    ]
    branch_terms = [
        token
        for token in normalize(
            re.sub(r"^STORE\s+DAT\s+BIKE\s+", "", branch_name, flags=re.IGNORECASE)
        ).split()
        if len(token) >= 3 and token not in STOP_WORDS
    ]
    suffixes = [
        " ".join(branch_terms[-length:])
        for length in (4, 3, 2)
        if len(branch_terms) >= length
    ]

    best: tuple[int, dict, str] | None = None
    for feature in data.get("features", []):
        props = feature.get("properties", {})
        if props.get("countrycode") != "VN":
            continue

        city_text = normalize(
            " ".join(
                str(props.get(key, ""))
                for key in ("city", "state", "county", "district")
            )
        )
        city_match = any(
            city and (city in city_text or city_text in city)
            for city in expected_city_terms
        )
        if expected_city_terms and not city_match:
            continue

        area_match = any(
            area and area in city_text for area in expected_area_terms
        )
        street = normalize(str(props.get("street", "")))
        matched_suffix = next(
            (suffix for suffix in suffixes if suffix in street),
            "",
        )
        street_match = bool(matched_suffix)
        place_name = normalize(str(props.get("name", "")))
        name_match = any(suffix == place_name for suffix in suffixes)
        precision = "street" if street_match else "area" if name_match or area_match else "city"
        score = (
            100 * int(street_match)
            + 70 * int(name_match)
            + 30 * int(area_match)
            + len(matched_suffix.split())
        )
        if best is None or score > best[0]:
            best = (score, feature, precision)

    return (best[1], best[2]) if best else (None, "unmatched")


def import_locations() -> list[dict]:
    data, _ = fetch_json(
        f"{DATBIKE_API}/store_location?"
        + urlencode(
            {
                "per_page": 100,
                "page": 1,
                "_fields": "id,title,link,store_region",
            }
        )
    )
    terms = get_terms()
    locations = []

    for index, item in enumerate(data):
        regions = [terms[term_id] for term_id in item["store_region"] if term_id in terms]
        region_names = [term["name"] for term in regions]
        branch_name = item["title"]["rendered"].strip()
        search_name = re.sub(
            r"^STORE\s+DAT\s+BIKE\s+",
            "",
            branch_name,
            flags=re.IGNORECASE,
        )
        root_region = next(
            (term["name"] for term in regions if term.get("parent", 0) == 0),
            "",
        )
        area_region = next(
            (term["name"] for term in regions if term.get("parent", 0) != 0),
            "",
        )
        query = " ".join(part for part in (search_name, area_region, root_region) if part)
        feature, precision = get_candidate(query, branch_name, regions)
        props = feature.get("properties", {}) if feature else {}
        coordinates = feature.get("geometry", {}).get("coordinates", []) if feature else []
        longitude, latitude = coordinates if len(coordinates) == 2 else (None, None)
        street = props.get("street") if precision == "street" else None
        address = (
            ", ".join(part for part in (street, ", ".join(region_names)) if part)
            if precision != "unmatched"
            else None
        )

        locations.append(
            {
                "id": item["id"],
                "name": branch_name,
                "address": address,
                "region": ", ".join(region_names),
                "latitude": latitude,
                "longitude": longitude,
                "precision": precision,
                "datbikeUrl": item["link"],
                "mapSearchUrl": (
                    "https://www.google.com/maps/search/?"
                    + urlencode(
                        {
                            "api": 1,
                            "query": f"{branch_name} {', '.join(region_names)}",
                        }
                    )
                ),
                "osmType": props.get("osm_type"),
                "osmId": props.get("osm_id"),
            }
        )
        print(f"[{index + 1}/{len(data)}] {normalize(branch_name)}: {precision}")
        time.sleep(0.2)

    return locations


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import Dat Bike's public store directory and geocode locations."
    )
    parser.add_argument("output", help="Path to the JSON asset to generate")
    args = parser.parse_args()

    locations = import_locations()
    payload = {
        "source": "https://dat.bike/store-location/",
        "geocoder": "https://photon.komoot.io/",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "locations": locations,
    }
    output_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    output_path = Path(args.output)
    output_path.write_text(output_text, encoding="utf-8")

    backend_copy = Path(__file__).resolve().parents[1] / "datbike_locations.json"
    if output_path.resolve() != backend_copy.resolve():
        backend_copy.write_text(output_text, encoding="utf-8")

    counts = {}
    for location in locations:
        counts[location["precision"]] = counts.get(location["precision"], 0) + 1
    print(f"Imported {len(locations)} locations: {counts}")


if __name__ == "__main__":
    main()
