"""ПР №13: «Золотое Яблоко» сайтының регрессия тесттері (Flask test client, сервер қосу қажет емес)."""
import pytest

import app as site
from conftest import cart_info


def add(client, pid, qty=1):
    return client.post(f"/cart/add/{pid}", data={"qty": qty})


def in_stock_id():
    return next(p["id"] for p in site.PRODUCTS if p["in_stock"])


class TestPages:
    @pytest.mark.smoke
    @pytest.mark.parametrize("url", ["/", "/catalog", "/cart", "/favorites", "/orders"])
    def test_page_opens(self, client, url):
        assert client.get(url).status_code == 200

    @pytest.mark.smoke
    def test_product_page(self, client):
        assert client.get(f"/product/{in_stock_id()}").status_code == 200

    @pytest.mark.negative
    def test_unknown_page_404(self, client):
        assert client.get("/no-such-page").status_code == 404


class TestApi:
    @pytest.mark.smoke
    def test_health(self, client):
        assert client.get("/api/health").get_json() == {"status": "ok"}

    @pytest.mark.smoke
    def test_products_list(self, client):
        data = client.get("/api/products").get_json()
        assert len(data) == 50 and "price" in data[0]

    @pytest.mark.edge
    @pytest.mark.parametrize("pid, code", [(1, 200), (200, 200), (201, 404), (0, 404)])
    def test_product_by_id(self, client, pid, code):
        assert client.get(f"/api/products/{pid}").status_code == code

    @pytest.mark.smoke
    def test_search_finds_items(self, client):
        brand = site.PRODUCTS[0]["brand"]
        r = client.get(f"/api/search?q={brand}").get_json()
        assert r["count"] >= 1 and r["query"] == brand

    @pytest.mark.edge
    def test_search_nothing(self, client):
        assert client.get("/api/search?q=zzzzqqq").get_json()["count"] == 0


class TestCart:
    @pytest.mark.smoke
    def test_add_to_cart(self, client, fake_products):
        add(client, 9003, 2)
        rows, sub, *_ = cart_info(client)
        assert sub == 2000 and rows[0][1] == 2

    @pytest.mark.edge
    def test_qty_limit_10_per_add(self, client, fake_products):
        add(client, 9003, 50)
        assert cart_info(client)[0][0][1] == 10

    @pytest.mark.negative
    def test_out_of_stock_cannot_be_added(self, client, fake_products):
        assert add(client, 9005).status_code == 404

    @pytest.mark.edge
    def test_minus_to_zero_removes_item(self, client, fake_products):
        add(client, 9003, 1)
        client.post("/cart/minus/9003")
        assert cart_info(client)[0] == []

    @pytest.mark.smoke
    def test_remove_and_clear(self, client, fake_products):
        add(client, 9003); add(client, 9004)
        client.post("/cart/remove/9003")
        assert len(cart_info(client)[0]) == 1
        client.post("/cart/clear")
        assert cart_info(client)[0] == []


class TestPromo:
    @pytest.mark.smoke
    @pytest.mark.parametrize("code, percent", [("GOLD10", 10), ("STUDENT", 15)])
    def test_valid_promo(self, client, fake_products, code, percent):
        add(client, 9004)
        client.post("/cart/promo", data={"code": code})
        assert cart_info(client)[2] == 10000 * percent // 100

    @pytest.mark.edge
    @pytest.mark.parametrize("code", ["gold10", " GOLD10 ", "Student"])
    def test_promo_case_and_spaces(self, client, fake_products, code):
        add(client, 9004)
        client.post("/cart/promo", data={"code": code})
        assert cart_info(client)[2] > 0

    @pytest.mark.negative
    @pytest.mark.parametrize("code", ["", "FAKE", "GOLD11"])
    def test_invalid_promo(self, client, fake_products, code):
        add(client, 9004)
        client.post("/cart/promo", data={"code": code})
        assert cart_info(client)[2] == 0

    @pytest.mark.new_feature
    @pytest.mark.skipif("NEW20" not in site.PROMO_CODES, reason="NEW20 v2-де қосылады")
    def test_new_promo_new20(self, client, fake_products):
        add(client, 9004)
        client.post("/cart/promo", data={"code": "NEW20"})
        assert cart_info(client)[2] == 2000


class TestShipping:
    @pytest.mark.smoke
    def test_shipping_paid_small_cart(self, client, fake_products):
        add(client, 9003)
        assert cart_info(client)[3] == 999

    @pytest.mark.edge
    def test_free_shipping_exactly_15000(self, client, fake_products):
        add(client, 9001)
        assert cart_info(client)[3] == 0

    @pytest.mark.edge
    def test_shipping_paid_14999(self, client, fake_products):
        add(client, 9002)
        assert cart_info(client)[3] == 990

    @pytest.mark.edge
    def test_empty_cart_no_shipping(self, client):
        assert cart_info(client)[3] == 0


GOOD = {"name": "Назым", "phone": "+7 701 123 45 67", "email": "n@mail.kz",
        "address": "Астана, Қабанбай батыр 1", "delivery": "courier"}


class TestCheckout:
    def order(self, client, **over):
        return client.post("/checkout", data={**GOOD, **over})

    @pytest.mark.smoke
    def test_order_success(self, client, fake_products):
        add(client, 9004)
        r = self.order(client)
        assert r.status_code == 200 and len(site.ORDERS) == 1
        assert cart_info(client)[0] == []

    @pytest.mark.edge
    def test_pickup_has_no_shipping(self, client, fake_products):
        add(client, 9003)
        self.order(client, delivery="pickup", address="")
        assert site.ORDERS[0]["total"] == 1000

    @pytest.mark.negative
    @pytest.mark.parametrize("field, value", [("name", "A1"), ("phone", "12345"),
                                              ("email", "bad@mail"), ("address", "ул")])
    def test_validation_errors(self, client, fake_products, field, value):
        add(client, 9004)
        self.order(client, **{field: value})
        assert site.ORDERS == []

    @pytest.mark.negative
    def test_empty_cart_redirects(self, client):
        assert client.get("/checkout").status_code == 302
