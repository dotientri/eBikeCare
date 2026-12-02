import scripts.import_datbike_products as product_import


def test_product_import_reads_official_price_and_featured_image(monkeypatch):
    page = b"""
    <meta property="og:image"
          content="https://dat.bike/wp-content/uploads/part.jpg">
    <div class="product-price-container">500.000 \xe2\x82\xab</div>
    """
    monkeypatch.setattr(product_import, "fetch", lambda _: page)

    assert product_import.get_product_data(
        "https://dat.bike/product/part/"
    ) == (
        500000,
        500000,
        "https://dat.bike/wp-content/uploads/part.jpg",
    )


def test_product_import_ignores_non_datbike_image_hosts(monkeypatch):
    page = b"""
    <meta property="og:image" content="https://untrusted.example/part.jpg">
    <div class="product-price-container">500.000 \xe2\x82\xab</div>
    """
    monkeypatch.setattr(product_import, "fetch", lambda _: page)

    assert product_import.get_product_data(
        "https://dat.bike/product/part/"
    ) == (500000, 500000, None)
