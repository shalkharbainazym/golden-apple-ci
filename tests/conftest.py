import pytest

import app as site


@pytest.fixture
def client():
    site.app.config["TESTING"] = True
    site.ORDERS.clear()
    with site.app.test_client() as c:
        yield c


@pytest.fixture
def fake_products(monkeypatch):
    """Дәл бағасы бар жасанды тауарлар (шекаралық мәндерді тексеру үшін)."""
    base = {"name": "Тест", "brand": "T", "type": "T", "category": "Макияж", "icon": "jar", "color": "#fff",
            "volume": "1 мл", "old_price": None, "discount": 0, "rating": 4.5, "reviews": 1,
            "in_stock": True, "is_new": False, "description": "d", "usage": "u"}
    items = {9001: 15000, 9002: 14999, 9003: 1000, 9004: 10000}
    by_id = dict(site.BY_ID)
    for pid, price in items.items():
        by_id[pid] = {**base, "id": pid, "price": price}
    by_id[9005] = {**base, "id": 9005, "price": 500, "in_stock": False}
    monkeypatch.setattr(site, "BY_ID", by_id)
    return items


def cart_info(client):
    """Себет бетіндегі жасырын мәндерді емес, функцияны қолданады."""
    with client.application.test_request_context():
        pass
    with client.session_transaction() as s:
        sess = dict(s)
    with site.app.test_request_context():
        from flask import session
        session.update(sess)
        return site.cart_rows()
