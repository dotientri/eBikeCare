import argparse
import html
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


YADEA_STORES_URL = "https://www.yadea.com.vn/cua-hang/"
PHOTON_URL = "https://photon.komoot.io/api/"
USER_AGENT = "ElectricBikeCareCenterImport/1.0"


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=30) as response:
        return response.read()


def decode_text(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", value)).replace("\xa0", " ").strip()


def read_yadea_stores() -> list[dict]:
    page = fetch(YADEA_STORES_URL).decode("utf-8", "replace")
    pattern = re.compile(
        r'<div[^>]*class=["\'][^"\']*vii-store-info__title[^"\']*["\'][^>]*>(.*?)</div>'
        r'\s*<p[^>]*class=["\'][^"\']*vii-store-info__address[^"\']*["\'][^>]*>'
        r'.*?href=["\']([^"\']+)["\'][^>]*>\s*'
        r'<span[^>]*class=["\'][^"\']*icon_txt_address[^"\']*["\'][^>]*>(.*?)</span>.*?</p>'
        r'\s*<p[^>]*class=["\'][^"\']*vii-store-info__phone[^"\']*["\'][^>]*>'
        r'.*?href=["\']tel:([^"\']+)["\']',
        re.IGNORECASE | re.DOTALL,
    )

    stores = []
    seen = set()
    for title, map_url, address, phone in pattern.findall(page):
        name = decode_text(title)
        store_address = decode_text(address)
        identity = (name.casefold(), store_address.casefold())
        if not name or not store_address or identity in seen:
            continue
        seen.add(identity)
        stores.append(
            {
                "id": f"yadea-{len(stores) + 1}",
                "name": name,
                "address": store_address,
                "region": store_address,
                "brand": "YADEA",
                "phoneNumber": phone.strip(),
                "latitude": None,
                "longitude": None,
                "precision": "unmatched",
                "sourceUrl": YADEA_STORES_URL,
                "mapSearchUrl": map_url,
            }
        )
    if not stores:
        raise RuntimeError("No YADEA stores were found on the official directory.")
    return stores


def add_coordinates(store: dict) -> None:
    query = urlencode({"q": store["address"], "limit": 5})
    data = json.loads(fetch(f"{PHOTON_URL}?{query}"))
    candidates = [
        item
        for item in data.get("features", [])
        if item.get("properties", {}).get("countrycode") == "VN"
    ]
    if not candidates:
        return

    feature = candidates[0]
    coordinates = feature.get("geometry", {}).get("coordinates", [])
    if len(coordinates) != 2:
        return

    properties = feature.get("properties", {})
    store["longitude"], store["latitude"] = coordinates
    store["precision"] = (
        "street"
        if properties.get("street")
        else "area"
        if properties.get("district") or properties.get("county")
        else "city"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a public multi-brand service-center catalog."
    )
    parser.add_argument(
        "--output",
        default=str(Path(__file__).resolve().parents[1] / "service_centers.json"),
    )
    parser.add_argument(
        "--geocode-yadea",
        action="store_true",
        help="Estimate YADEA coordinates with Photon; may take several minutes.",
    )
    args = parser.parse_args()

    backend_dir = Path(__file__).resolve().parents[1]
    datbike_file = backend_dir / "datbike_locations.json"
    with datbike_file.open(encoding="utf-8") as file:
        datbike_locations = json.load(file)["locations"]

    centers = [
        {
            **location,
            "brand": "Dat Bike",
            "phoneNumber": None,
            "sourceUrl": location["datbikeUrl"],
        }
        for location in datbike_locations
    ]
    yadea_stores = read_yadea_stores()
    print(f"Found {len(yadea_stores)} YADEA locations in its public directory.")

    if args.geocode_yadea:
        for index, store in enumerate(yadea_stores, start=1):
            try:
                add_coordinates(store)
            except (
                HTTPError,
                URLError,
                TimeoutError,
                json.JSONDecodeError,
                KeyError,
                TypeError,
            ) as error:
                print(f"Could not geocode YADEA location {index}: {error}")
            if index < len(yadea_stores):
                time.sleep(1)
            if index % 50 == 0:
                print(f"Geocoded {index}/{len(yadea_stores)} YADEA locations.")

    centers.extend(yadea_stores)
    output = Path(args.output)
    payload = {
        "sources": [
            "https://dat.bike/store-location/",
            YADEA_STORES_URL,
            "https://photon.komoot.io/",
        ],
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "locations": centers,
    }
    output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    mapped = sum(
        item["latitude"] is not None and item["longitude"] is not None
        for item in yadea_stores
    )
    print(
        f"Imported {len(centers)} centers "
        f"({len(datbike_locations)} Dat Bike, {len(yadea_stores)} YADEA; "
        f"{mapped} YADEA coordinates estimated)."
    )


if __name__ == "__main__":
    main()
