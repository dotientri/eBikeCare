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


DATBIKE_API = "https://dat.bike/wp-json/wp/v2"
USER_AGENT = "DatBikeCareProductImport/1.0"
VEHICLE_SLUGS = {
    "dat-bike-era-e1",
    "dat-bike-era-e2",
    "dat-bike-quantum-s1-gia-full",
    "dat-bike-quantum-s2-gia-full",
    "dat-bike-quantum-s3-gia-full",
    "quantum-dxdragon-phien-ban-gioi-han",
    "xe-may-dien-quantum-kem-phi-tien-ich",
    "weaver",
    "weaver-2",
    "quantum",
}
GIFT_SLUGS = {"combo-qua-tang", "ao-mua-dat-bike-qua-tang-khong-ban", "mu-bao-hiem-dat-bike"}


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=30) as response:
            return response.read()
    except (HTTPError, URLError) as error:
        raise RuntimeError(f"Dat Bike catalog request failed: {url}") from error


def get_product_data(
    product_url: str,
) -> tuple[int | None, int | None, str | None]:
    page = fetch(product_url).decode("utf-8", "replace")
    match = re.search(
        r'<(?:p|div)[^>]*class=["\'][^"\']*\bproduct-price-container\b[^"\']*["\'][^>]*>(.*?)</(?:p|div)>',
        page,
        re.IGNORECASE | re.DOTALL,
    )
    prices = []
    if match is not None:
        price_text = html.unescape(re.sub(r"<[^>]+>", " ", match.group(1)))
        raw_prices = re.findall(
            r"(?<!\d)([\d][\d,.]*)\s*(?:₫|đ|VND)",
            price_text,
            re.IGNORECASE,
        )
        prices = list(
            dict.fromkeys(int(re.sub(r"\D", "", item)) for item in raw_prices)
        )

    image_match = re.search(
        r'<meta[^>]*property=["\']og:image["\'][^>]*content=["\']([^"\']+)',
        page,
        re.IGNORECASE,
    )
    image_url = html.unescape(image_match.group(1)) if image_match else None
    if image_url is not None and not image_url.startswith("https://dat.bike/"):
        image_url = None

    if not prices:
        return None, None, image_url
    return min(prices), max(prices), image_url


def get_price_range(product_url: str) -> tuple[int | None, int | None]:
    price_min, price_max, _ = get_product_data(product_url)
    return price_min, price_max


def import_products() -> list[dict]:
    query = urlencode(
        {"per_page": 100, "page": 1, "_fields": "id,link,slug,title"}
    )
    products = json.loads(fetch(f"{DATBIKE_API}/product?{query}"))
    result = []

    for index, product in enumerate(products, start=1):
        name = html.unescape(re.sub(r"<[^>]+>", "", product["title"]["rendered"])).strip()
        price_min, price_max, image_url = get_product_data(product["link"])
        if product["slug"] in VEHICLE_SLUGS:
            category = "vehicle"
        elif product["slug"] in GIFT_SLUGS or "quà tặng không bán" in name.casefold():
            category = "gift"
        elif product["slug"] == "goi-bao-hanh-pin":
            category = "service"
        else:
            category = "accessory"

        result.append(
            {
                "id": product["id"],
                "brand": "Dat Bike",
                "slug": product["slug"],
                "name": name,
                "url": product["link"],
                "category": category,
                "priceMin": price_min,
                "priceMax": price_max,
                "imageUrl": image_url,
            }
        )
        print(
            f"[{index}/{len(products)}] {product['slug']}: "
            f"{price_min} - {price_max} VND"
        )
        time.sleep(0.1)

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import public Dat Bike products and prices from Dat Bike's website."
    )
    parser.add_argument(
        "--output",
        default=str(Path(__file__).resolve().parents[1] / "datbike_products.json"),
        help="Path to the JSON file to generate",
    )
    output = Path(parser.parse_args().output)
    products = import_products()
    payload = {
        "source": f"{DATBIKE_API}/product",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "products": products,
    }
    output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Imported {len(products)} official Dat Bike products.")


if __name__ == "__main__":
    main()
