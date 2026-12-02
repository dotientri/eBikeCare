from uuid import NAMESPACE_URL, UUID, uuid5


_BRANCHES = (
    ("q1", "Quận 1", "Khu vực Bến Thành", 10.7732, 106.6980),
    ("q3", "Quận 3", "Khu vực Võ Thị Sáu", 10.7833, 106.6861),
    ("q5", "Quận 5", "Khu vực Chợ Lớn", 10.7544, 106.6666),
    ("q7", "Quận 7", "Khu vực Tân Phú", 10.7291, 106.7215),
    ("binh-thanh", "Bình Thạnh", "Khu vực Gia Định", 10.8036, 106.7040),
    ("go-vap", "Gò Vấp", "Khu vực Hạnh Thông", 10.8360, 106.6620),
    ("tan-binh", "Tân Bình", "Khu vực Tân Sơn Nhất", 10.8028, 106.6526),
    ("thu-duc", "Thành phố Thủ Đức", "Khu vực Linh Trung", 10.8688, 106.7750),
    ("binh-chanh", "Bình Chánh", "Khu vực Tân Túc", 10.6937, 106.5870),
    ("tan-phu", "Tân Phú", "Khu vực Tây Thạnh", 10.8110, 106.6270),
)

DEMO_BRANCHES = tuple(
    {
        "id": uuid5(NAMESPACE_URL, f"ev-care-hcm-branch-{slug}"),
        "brand": "Đa hãng",
        "store_name": f"EV Care · {district}",
        "address": f"{area}, {district}, TP. Hồ Chí Minh (vị trí mẫu)",
        "latitude": latitude,
        "longitude": longitude,
        "phone_number": None,
        "source_url": None,
        "map_url": (
            "https://www.google.com/maps/search/?api=1&query="
            f"EV+Care+{district.replace(' ', '+')}+TP+Ho+Chi+Minh"
        ),
        "location_precision": "area",
        "status": "OPEN",
    }
    for slug, district, area, latitude, longitude in _BRANCHES
)


def demo_branch_ids() -> set[UUID]:
    return {branch["id"] for branch in DEMO_BRANCHES}
