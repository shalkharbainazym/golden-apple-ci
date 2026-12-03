"""
Тестілік веб-қосымша: «Золотое Яблоко» интернет-дүкені (Python + Flask), оқу жобасы

Іске қосу:
    pip install flask
    python app.py

Сайт (браузерде):     http://127.0.0.1:5000
API (жүктеме тесті):  http://127.0.0.1:5000/api/products
                      http://127.0.0.1:5000/api/products/5
                      http://127.0.0.1:5000/api/search?q=maybelline
"""
import itertools
import random
import time

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for
from jinja2 import DictLoader

VERSION = "v3"
app = Flask(__name__)
app.secret_key = "golden-apple-study-project"
app.json.ensure_ascii = False
random.seed(7)  # деректер әр іске қосқанда бірдей болуы үшін

# =====================================================================  ДЕРЕКТЕР
TYPES = {
    "Макияж": [("Тушь для ресниц", "mascara", "8 мл"), ("Помада", "lipstick", "4 г"),
               ("Тональный крем", "bottle", "30 мл"), ("Палетка теней", "palette", "18 г"),
               ("Блеск для губ", "gloss", "5 мл")],
    "Уход за лицом": [("Крем для лица", "jar", "50 мл"), ("Сыворотка", "dropper", "30 мл"),
                      ("Маска для лица", "jar", "75 мл"), ("Тоник", "bottle", "200 мл")],
    "Волосы": [("Шампунь", "bottle", "400 мл"), ("Бальзам для волос", "bottle", "400 мл"),
               ("Маска для волос", "jar", "300 мл"), ("Масло для волос", "dropper", "100 мл")],
    "Парфюмерия": [("Туалетная вода", "perfume", "50 мл"), ("Парфюмерная вода", "perfume", "100 мл")],
    "Уход за телом": [("Лосьон для тела", "bottle", "250 мл"), ("Гель для душа", "bottle", "300 мл"),
                      ("Скраб для тела", "jar", "200 мл")],
}
CAT_ICON = {"Макияж": ("lipstick", "#e8577e"), "Уход за лицом": ("jar", "#7fc8a9"),
            "Волосы": ("bottle", "#7a5cc9"), "Парфюмерия": ("perfume", "#d4a52b"),
            "Уход за телом": ("bottle", "#3f9ad1")}
CATEGORIES = list(TYPES)
BRANDS = ["L'Oreal Paris", "Maybelline", "NYX Professional", "Vivienne Sabo", "Garnier",
          "Eveline", "Librederm", "Estel", "Natura Siberica", "Bourjois"]
LINES = ["Velvet", "Hydra Glow", "Pure Care", "Silk Touch", "Golden Line", "Fresh Bloom",
         "Aqua Balance", "Perfect Skin", "Night Repair", "Lash Volume", "Rose Garden", "Vitamin C"]
COLORS = ["#e8577e", "#b0326a", "#c97b4a", "#7a5cc9", "#3f9ad1", "#2fa07a", "#d4a52b", "#e07a5f", "#5b6b8c"]
SHADES = ["#f2c4b3", "#e3a588", "#c47a5a", "#a0522d", "#d9667f", "#b0324f"]
DESCR = {
    "Макияж": "Стойкая формула с насыщенным цветом, которая держится весь день. Лёгкая текстура равномерно ложится и не утяжеляет. Подходит для ежедневного и вечернего макияжа.",
    "Уход за лицом": "Интенсивно увлажняет и питает кожу, восстанавливает защитный барьер и придаёт ей здоровое сияние. Подходит для всех типов кожи, в том числе чувствительной.",
    "Волосы": "Бережно очищает и восстанавливает волосы по всей длине, укрепляет их структуру, придаёт блеск и облегчает расчёсывание.",
    "Парфюмерия": "Лёгкий цветочно-фруктовый аромат. Верхние ноты: бергамот и груша. Ноты сердца: жасмин и пион. Базовые ноты: белый мускус и ваниль.",
    "Уход за телом": "Нежная текстура быстро впитывается, не оставляя липкости, глубоко увлажняет кожу и дарит ей лёгкий аромат на весь день.",
}
USAGE = {
    "Макияж": "Нанесите на чистую кожу лёгкими движениями. Для более насыщенного результата нанесите второй слой.",
    "Уход за лицом": "Нанесите на очищенную кожу лица утром и вечером, распределите лёгкими массажными движениями.",
    "Волосы": "Нанесите на влажные волосы, распределите по длине, оставьте на 1–3 минуты и смойте тёплой водой.",
    "Парфюмерия": "Нанесите на запястья и шею с расстояния 15–20 см.",
    "Уход за телом": "Нанесите на чистую кожу после душа и распределите массажными движениями до полного впитывания.",
}
REVIEWERS = ["Айгерим", "Дана", "Мадина", "Алия", "Камила", "Жанель", "Сабина", "Асель"]
REVIEW_TEXTS = ["Пользуюсь уже месяц, результатом очень довольна!", "Хорошее качество за свою цену, возьму ещё.",
                "Приятный аромат и удобная упаковка.", "Ожидала немного большего, но в целом неплохо.",
                "Отличный продукт, советую всем!", "Доставили быстро, всё целое. Спасибо!"]

PRODUCTS = []
for i in range(1, 201):
    cat = random.choice(CATEGORIES)
    tname, icon, volume = random.choice(TYPES[cat])
    base_price = random.randint(8, 250) * 100 - 10
    discount = random.choice([0, 0, 0, 0, 10, 15, 20, 30, 40])
    PRODUCTS.append({
        "id": i, "brand": random.choice(BRANDS), "type": tname,
        "name": f"{tname} {random.choice(LINES)}", "category": cat, "icon": icon,
        "color": random.choice(COLORS), "volume": volume,
        "price": int(round(base_price * (100 - discount) / 100, -1)),
        "old_price": base_price if discount else None, "discount": discount,
        "rating": round(random.uniform(3.7, 5.0), 1), "reviews": random.randint(3, 2500),
        "in_stock": random.random() > 0.15, "is_new": random.random() < 0.12,
        "description": DESCR[cat], "usage": USAGE[cat],
    })
BY_ID = {p["id"]: p for p in PRODUCTS}
PRICE_MIN = min(p["price"] for p in PRODUCTS)
PRICE_MAX = max(p["price"] for p in PRODUCTS)
PROMO_CODES = {"GOLD10": 10, "STUDENT": 15, "NEW20": 20}  # v2: жаңа промокод NEW20
ORDERS = []


def db_delay():
    """Дерекқорға сұраныс жасау уақытын модельдеу (20–60 мс)."""
    time.sleep(random.uniform(0.02, 0.06))


def search_products(q):
    q = q.lower().strip()
    return [p for p in PRODUCTS if q in p["name"].lower() or q in p["brand"].lower()
            or q in p["category"].lower() or q in p["type"].lower()]


# =====================================================================  СУРЕТТЕР (SVG)
_ids = itertools.count()


def svg(icon, color, size=160, bg=None):
    """Тауар түріне қарай өзі салынатын сурет."""
    g = f"g{next(_ids)}"
    defs = (f'<defs><linearGradient id="{g}" x1="0" x2="1"><stop offset="0" stop-color="{color}"/>'
            f'<stop offset=".55" stop-color="{color}" stop-opacity=".85"/><stop offset="1" stop-color="{color}" stop-opacity=".65"/>'
            f'</linearGradient><linearGradient id="{g}k" x1="0" x2="1"><stop offset="0" stop-color="#3a3a3a"/>'
            f'<stop offset=".5" stop-color="#111"/><stop offset="1" stop-color="#2a2a2a"/></linearGradient>'
            f'<linearGradient id="{g}o" x1="0" x2="1"><stop offset="0" stop-color="#f3d27a"/><stop offset="1" stop-color="#b8892c"/></linearGradient></defs>')
    F, K, O = f"url(#{g})", f"url(#{g}k)", f"url(#{g}o)"
    shine = '<rect x="{x}" y="{y}" width="5" height="{h}" rx="2.5" fill="#fff" opacity=".35"/>'
    label = '<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#fff" opacity=".9"/><rect x="{x2}" y="{y2}" width="{w2}" height="3" rx="1.5" fill="#bbb"/><rect x="{x2}" y="{y3}" width="{w3}" height="3" rx="1.5" fill="#ddd"/>'
    shapes = {
        "mascara": f'<rect x="71" y="14" width="18" height="70" rx="4" fill="{K}"/><rect x="66" y="80" width="28" height="98" rx="7" fill="{F}"/><rect x="66" y="80" width="28" height="10" fill="{O}"/>' + shine.format(x=70, y=95, h=70),
        "lipstick": f'<path d="M68 44 Q70 28 92 22 L92 92 L68 92 Z" fill="{F}"/><rect x="64" y="88" width="32" height="24" rx="2" fill="{O}"/><rect x="58" y="110" width="44" height="70" rx="5" fill="{K}"/>' + shine.format(x=63, y=116, h=56),
        "gloss": f'<rect x="72" y="10" width="16" height="56" rx="5" fill="{K}"/><rect x="66" y="62" width="28" height="116" rx="12" fill="{F}" opacity=".9"/>' + shine.format(x=71, y=72, h=94) + label.format(x=72, y=110, w=16, h=36, x2=74, y2=118, w2=12, y3=126, w3=8),
        "bottle": f'<rect x="69" y="12" width="22" height="30" rx="4" fill="{K}"/><rect x="50" y="40" width="60" height="140" rx="18" fill="{F}"/>' + shine.format(x=57, y=54, h=110) + label.format(x=62, y=92, w=36, h=46, x2=68, y2=104, w2=24, y3=114, w3=16),
        "jar": f'<rect x="34" y="66" width="92" height="24" rx="7" fill="{K}"/><rect x="38" y="88" width="84" height="86" rx="14" fill="{F}"/>' + shine.format(x=46, y=98, h=64) + label.format(x=56, y=112, w=48, h=36, x2=64, y2=122, w2=32, y3=132, w3=22),
        "dropper": f'<ellipse cx="80" cy="24" rx="11" ry="13" fill="{K}"/><rect x="71" y="34" width="18" height="24" fill="{O}"/><rect x="54" y="56" width="52" height="124" rx="12" fill="{F}" opacity=".92"/>' + shine.format(x=60, y=66, h=100) + label.format(x=63, y=96, w=34, h=40, x2=68, y2=106, w2=22, y3=116, w3=16),
        "perfume": f'<rect x="68" y="16" width="24" height="24" rx="3" fill="{O}"/><rect x="74" y="38" width="12" height="16" fill="#c9c9c9"/><rect x="36" y="52" width="88" height="124" rx="22" fill="{F}" opacity=".88"/>' + shine.format(x=46, y=66, h=96) + label.format(x=56, y=98, w=48, h=40, x2=62, y2=108, w2=34, y3=118, w3=24),
        "palette": f'<rect x="22" y="56" width="116" height="88" rx="12" fill="{K}"/><rect x="28" y="62" width="104" height="10" rx="4" fill="#fff" opacity=".12"/>' + "".join(
            f'<circle cx="{50 + 30 * (k % 3)}" cy="{88 + 32 * (k // 3)}" r="12" fill="{c}"/>'
            for k, c in enumerate([color, "#e9c3a5", "#a86b4c", "#6b3f2e", "#d98fa0", "#c7a27a"])),
    }
    back = f'<rect width="160" height="190" fill="{bg}"/>' if bg else ""
    return (f'<svg viewBox="0 0 160 190" width="{size}" height="{int(size * 1.19)}" xmlns="http://www.w3.org/2000/svg">'
            f'{defs}{back}<ellipse cx="80" cy="182" rx="46" ry="5" fill="#000" opacity=".08"/>{shapes[icon]}</svg>')


LOGO = ('<svg width="34" height="36" viewBox="0 0 34 36"><path d="M17 8 C8 2 0 10 3 21 C6 31 13 35 17 32 C21 35 28 31 31 21 '
        'C34 10 26 2 17 8Z" fill="#c9f227"/><path d="M17 8 Q19 2 24 1" stroke="#c9f227" stroke-width="2.5" fill="none"/></svg>')
ICONS = {
    "search": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>',
    "heart": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 20s-7-4.5-9-9a4.8 4.8 0 0 1 9-3 4.8 4.8 0 0 1 9 3c-2 4.5-9 9-9 9z"/></svg>',
    "heartf": '<svg width="22" height="22" viewBox="0 0 24 24" fill="#e8577e" stroke="#e8577e" stroke-width="1.8"><path d="M12 20s-7-4.5-9-9a4.8 4.8 0 0 1 9-3 4.8 4.8 0 0 1 9 3c-2 4.5-9 9-9 9z"/></svg>',
    "user": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-6.5 8-6.5s7 2 8 6.5"/></svg>',
    "cart": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M6 7h12l-1 13H7z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>',
    "truck": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 6h11v10H2zM13 10h5l3 3v3h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "shop": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 9l2-5h14l2 5M4 9v11h16V9M9 20v-6h6v6"/></svg>',
    "back": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 12a8 8 0 1 0 3-6.3M4 4v4h4"/></svg>',
}


@app.template_filter("money")
def money(v):
    return f"{int(v):,}".replace(",", " ") + " ₸"


@app.context_processor
def inject():
    cart = session.get("cart", {})
    return {"svg": svg, "LOGO": LOGO, "I": ICONS, "CATEGORIES": CATEGORIES, "CAT_ICON": CAT_ICON,
            "BRANDS": BRANDS, "cart_count": sum(cart.values()), "fav_ids": set(session.get("fav", []))}


# =====================================================================  ШАБЛОНДАР
T = {}
T["base.html"] = r"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{% block title %}{% endblock %} – Золотое Яблоко</title>
<style>
:root{--lime:#c9f227;--ink:#111;--gray:#8a8a8a;--line:#ececec;--bg:#fafafa;--pink:#e8577e}
*{box-sizing:border-box} body{margin:0;font-family:"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}
a{color:inherit;text-decoration:none} button{font-family:inherit}
.wrap{max-width:1280px;margin:0 auto;padding:0 32px}
.top{background:#f1f1f1;font-size:13px;color:#555} .top .wrap{display:flex;gap:26px;height:34px;align-items:center}
.top .r{margin-left:auto;display:flex;gap:20px}
header.main{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:10}
header.main .wrap{display:flex;align-items:center;gap:28px;height:78px}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:2px;font-size:19px}
.logo span{background:#000;color:var(--lime);padding:6px 10px}
.search{flex:1;display:flex;border:2px solid #000;height:44px}
.search input{flex:1;border:0;padding:0 16px;font-size:15px;outline:0} .search button{border:0;background:#000;color:#fff;width:56px;cursor:pointer}
.icons{display:flex;gap:22px} .ic{display:flex;flex-direction:column;align-items:center;font-size:11px;color:#333;position:relative}
.ic .cnt{position:absolute;top:-6px;right:-2px;background:var(--lime);color:#000;font-weight:700;font-size:11px;border-radius:10px;padding:1px 6px}
nav.cats{background:#fff;border-bottom:1px solid var(--line)} nav.cats .wrap{display:flex;gap:30px;height:48px;align-items:center;font-size:15px}
nav.cats a:hover{color:var(--pink)} nav.cats .sale{color:#e0322f;font-weight:700}
main{min-height:60vh;padding-bottom:40px}
.hero{display:grid;grid-template-columns:1.6fr 1fr;gap:20px;margin:24px 0}
.banner{border-radius:4px;padding:40px 48px;position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:center;min-height:330px}
.banner h1{font-size:46px;line-height:1.05;margin:0 0 14px;max-width:420px} .banner p{font-size:17px;max-width:360px;margin:0 0 24px}
.banner .art{position:absolute;right:30px;bottom:10px;display:flex;align-items:flex-end;gap:4px}
.small{min-height:155px;padding:26px 30px} .small h2{margin:0 0 8px;font-size:26px} .small .art{right:14px;bottom:4px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:#000;color:#fff;border:0;padding:15px 28px;
 font-weight:700;letter-spacing:1.5px;font-size:13px;text-transform:uppercase;cursor:pointer;transition:.15s}
.btn:hover{background:#333} .btn.lime{background:var(--lime);color:#000} .btn.out{background:#fff;color:#000;border:1.5px solid #000}
.btn:disabled{background:#bbb;cursor:default} .btn.w{width:100%}
.circles{display:flex;justify-content:center;gap:34px;margin:30px 0 10px}
.circle{display:flex;flex-direction:column;align-items:center;gap:8px;font-size:14px;width:110px;text-align:center}
.circle .c{width:96px;height:96px;border-radius:50%;background:#fff;border:2px solid #000;display:flex;align-items:center;justify-content:center;overflow:hidden;transition:.15s}
.circle:hover .c{border-color:var(--pink);transform:scale(1.05)}
.sec-h{display:flex;align-items:baseline;justify-content:space-between;margin:44px 0 18px}
.sec-h h2{font-size:30px;margin:0} .sec-h a{font-size:14px;border-bottom:1px solid}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:18px} .grid.g4{grid-template-columns:repeat(4,1fr)}
.card{background:#fff;position:relative;display:flex;flex-direction:column;transition:.18s;border:1px solid transparent}
.card:hover{box-shadow:0 8px 24px rgba(0,0,0,.09);border-color:var(--line)}
.card .pic{background:#f2f2f2;display:flex;justify-content:center;align-items:center;height:230px}
.card .info{padding:12px 14px 16px;display:flex;flex-direction:column;flex:1}
.tags{position:absolute;top:10px;left:10px;display:flex;gap:4px}
.tag{font-size:11px;font-weight:800;padding:3px 6px;background:var(--lime)} .tag.new{background:#000;color:#fff} .tag.hit{background:#ffe14d}
.fav{position:absolute;top:8px;right:8px;background:none;border:0;cursor:pointer;color:#333;padding:4px}
.brand{font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:var(--gray);margin-bottom:4px}
.pname{font-size:15px;font-weight:600;line-height:1.3;min-height:39px}
.stars{color:#f0a500;font-size:13px;margin:6px 0} .stars span{color:var(--gray)}
.price{font-size:18px;font-weight:800;margin-top:auto} .old{color:#aaa;text-decoration:line-through;font-weight:400;font-size:14px;margin-left:6px}
.oos{color:#c0392b;font-size:13px;margin-top:4px} .ins{color:#2e8b57;font-size:13px;margin-top:4px}
.addq{margin-top:10px} .addq .btn{width:100%;padding:11px;font-size:12px}
.brands{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.brands a{background:#fff;border:1px solid var(--line);height:70px;display:flex;align-items:center;justify-content:center;font-weight:800;letter-spacing:1px;font-size:15px;text-transform:uppercase}
.brands a:hover{border-color:#000}
.benefits{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:44px}
.benefits>div{background:#fff;padding:22px;display:flex;gap:14px;align-items:center;border:1px solid var(--line)}
.crumbs{color:var(--gray);font-size:13px;margin:22px 0} .crumbs a:hover{color:#000}
.cat-layout{display:grid;grid-template-columns:250px 1fr;gap:30px}
.filters{background:#fff;padding:20px;border:1px solid var(--line);align-self:start;position:sticky;top:96px}
.filters h4{margin:18px 0 10px;font-size:13px;letter-spacing:1px;text-transform:uppercase} .filters h4:first-child{margin-top:0}
.filters label{display:flex;gap:8px;align-items:center;font-size:14px;margin:7px 0;cursor:pointer}
.filters .row{display:flex;gap:8px} .filters input[type=number]{width:100%;padding:8px;border:1px solid #ccc}
.toolbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.toolbar h1{margin:0;font-size:32px} select{padding:9px 12px;border:1px solid #ccc;background:#fff;font-size:14px}
.pager{display:flex;gap:6px;justify-content:center;margin-top:30px}
.pager a,.pager b{min-width:40px;height:40px;display:flex;align-items:center;justify-content:center;border:1px solid #ddd;background:#fff}
.pager b{background:#000;color:#fff;border-color:#000}
.empty{background:#fff;padding:60px;text-align:center;border:1px solid var(--line)}
.pp{display:grid;grid-template-columns:90px 1fr 1fr;gap:26px;background:#fff;padding:30px;border:1px solid var(--line)}
.thumbs{display:flex;flex-direction:column;gap:10px} .thumbs div{border:1px solid var(--line);cursor:pointer} .thumbs div.on{border-color:#000}
.mainpic{background:#f2f2f2;display:flex;align-items:center;justify-content:center;min-height:520px;position:relative}
.pp h1{font-size:32px;margin:6px 0 10px;line-height:1.15} .pp .price{font-size:32px;margin:22px 0 4px}
.save{color:#2e8b57;font-size:14px}
.shades{display:flex;gap:10px;margin:14px 0} .shades span{width:34px;height:34px;border-radius:50%;border:2px solid #fff;outline:1px solid #ccc;cursor:pointer}
.shades span.on{outline:2px solid #000}
.buy{display:flex;gap:10px;margin:22px 0} .buy .btn{flex:1}
.qty{display:flex;border:1.5px solid #000} .qty button{width:42px;border:0;background:#fff;font-size:20px;cursor:pointer}
.qty input{width:46px;border:0;text-align:center;font-size:16px}
.favbtn{width:54px;border:1.5px solid #000;background:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center}
.deliv{border:1px solid var(--line);margin-top:10px} .deliv div{display:flex;gap:12px;padding:14px;border-bottom:1px solid var(--line);font-size:14px;align-items:center}
.deliv div:last-child{border:0} .deliv small{display:block;color:var(--gray)}
.tabs{background:#fff;border:1px solid var(--line);margin-top:24px;padding:0 30px 26px}
.tabs .tb{display:flex;gap:30px;border-bottom:1px solid var(--line);margin-bottom:20px}
.tabs .tb button{background:none;border:0;padding:18px 0;font-size:16px;cursor:pointer;border-bottom:2px solid transparent;color:#777}
.tabs .tb button.on{border-color:#000;color:#000;font-weight:700} .pane{display:none;line-height:1.6} .pane.on{display:block}
table.props td{padding:9px 40px 9px 0;border-bottom:1px solid var(--line)} table.props td:first-child{color:var(--gray)}
.review{border-bottom:1px solid var(--line);padding:14px 0} .review b{margin-right:10px}
.cart-l{display:grid;grid-template-columns:1fr 360px;gap:26px;align-items:start}
.citem{display:grid;grid-template-columns:100px 1fr 130px 120px 30px;gap:18px;align-items:center;background:#fff;padding:16px;border:1px solid var(--line);margin-bottom:10px}
.citem .pic{background:#f2f2f2;display:flex;justify-content:center}
.x{background:none;border:0;cursor:pointer;font-size:20px;color:#999} .x:hover{color:#c00}
.summary{background:#fff;padding:24px;border:1px solid var(--line);position:sticky;top:96px}
.summary .l{display:flex;justify-content:space-between;margin:10px 0;font-size:15px} .summary .tot{font-size:22px;font-weight:800;border-top:1px solid var(--line);padding-top:14px}
.promo{display:flex;margin:16px 0} .promo input{flex:1;padding:10px;border:1px solid #ccc} .promo button{border:0;background:#000;color:#fff;padding:0 16px;cursor:pointer}
.form{background:#fff;padding:28px;border:1px solid var(--line)} .form h3{margin-top:0}
.form label{display:block;font-size:13px;color:#666;margin:14px 0 6px} .form input,.form textarea{width:100%;padding:12px;border:1px solid #ccc;font-size:15px;font-family:inherit}
.form .two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.opt input{width:auto!important;margin-top:3px} .form .opt{display:flex;color:#111;font-size:15px;gap:10px;align-items:flex-start;border:1px solid #ddd;padding:14px;margin:8px 0;cursor:pointer} .opt small{color:var(--gray);display:block}
.err{color:#c0392b;font-size:13px;margin-top:4px} .msg{padding:12px 16px;margin:16px 0;border-left:4px solid}
.msg.ok{background:#eef9e0;border-color:#8bc34a} .msg.bad{background:#fdecea;border-color:#e57373}
.success{background:#fff;text-align:center;padding:60px;border:1px solid var(--line)} .success .tick{font-size:60px}
.toast{position:fixed;right:24px;bottom:24px;background:#000;color:#fff;padding:16px 22px;display:flex;gap:16px;align-items:center;z-index:50;animation:pop .3s}
.toast a{color:var(--lime);font-weight:700} @keyframes pop{from{transform:translateY(20px);opacity:0}}
footer{background:#000;color:#bbb;margin-top:40px} footer .wrap{display:grid;grid-template-columns:1.3fr 1fr 1fr 1fr;gap:30px;padding:44px 32px}
footer h4{color:#fff;margin:0 0 14px;font-size:14px;letter-spacing:1px;text-transform:uppercase} footer a{display:block;margin:8px 0;font-size:14px}
footer a:hover{color:var(--lime)} .copy{border-top:1px solid #222;text-align:center;padding:16px;font-size:12px;color:#777}
</style></head><body>
<div class="top"><div class="wrap"><span>📍 Астана</span><span>Бесплатная доставка от 15 000 ₸</span>
<div class="r"><span>Магазины</span><span>Доставка и оплата</span><span>+7 (700) 000-00-00</span></div></div></div>
<header class="main"><div class="wrap">
 <a class="logo" href="/">{{ LOGO|safe }}<span>ЗОЛОТОЕ ЯБЛОКО</span></a>
 <form class="search" action="/catalog"><input name="q" placeholder="хочу купить..." value="{{ request.args.get('q','') }}"><button aria-label="Найти">{{ I.search|safe }}</button></form>
 <div class="icons">
  <a class="ic" href="/favorites">{{ I.heart|safe }}Избранное{% if fav_ids %}<span class="cnt">{{ fav_ids|length }}</span>{% endif %}</a>
  <a class="ic" href="/orders">{{ I.user|safe }}Заказы</a>
  <a class="ic" href="/cart">{{ I.cart|safe }}Корзина{% if cart_count %}<span class="cnt">{{ cart_count }}</span>{% endif %}</a>
 </div></div></header>
<nav class="cats"><div class="wrap"><a href="/catalog"><b>Каталог</b></a>{% for c in CATEGORIES %}<a href="/catalog?cat={{ c }}">{{ c }}</a>{% endfor %}
<a href="/catalog?sort=new">Новинки</a><a class="sale" href="/catalog?sale=1">Акции %</a></div></nav>
<main><div class="wrap">{% block body %}{% endblock %}</div></main>
{% if request.args.get('added') %}<div class="toast" id="toast">✔ Товар добавлен в корзину <a href="/cart">Перейти →</a></div>
<script>setTimeout(()=>{const t=document.getElementById('toast');if(t)t.remove()},4000)</script>{% endif %}
<footer><div class="wrap">
 <div><a class="logo" href="/" style="color:#fff">{{ LOGO|safe }}<span>ЗОЛОТОЕ ЯБЛОКО</span></a><p style="font-size:14px;line-height:1.6">Косметика, парфюмерия и уход.<br>Более 200 товаров от любимых брендов.</p></div>
 <div><h4>Покупателям</h4><a href="/catalog">Каталог</a><a href="/catalog?sale=1">Акции</a><a href="/cart">Корзина</a><a href="/orders">Мои заказы</a></div>
 <div><h4>Категории</h4>{% for c in CATEGORIES %}<a href="/catalog?cat={{ c }}">{{ c }}</a>{% endfor %}</div>
 <div><h4>Помощь</h4><a>Доставка и оплата</a><a>Возврат товара</a><a>Промокод: GOLD10</a><a>+7 (700) 000-00-00</a></div>
</div><div class="copy">© 2026 «Золотое Яблоко» – учебное веб-приложение для нагрузочного тестирования (Flask). API: /api/products · /api/products/&lt;id&gt; · /api/search?q=</div></footer>
</body></html>"""

T["card.html"] = r"""{% macro card(p, big=False) %}<div class="card">
 <div class="tags">{% if p.discount %}<span class="tag">-{{ p.discount }}%</span>{% endif %}{% if p.is_new %}<span class="tag new">NEW</span>{% endif %}{% if p.reviews > 1800 %}<span class="tag hit">HIT</span>{% endif %}</div>
 <form method="post" action="/fav/{{ p.id }}"><input type="hidden" name="next" value="{{ request.full_path }}"><button class="fav" title="В избранное">{{ (I.heartf if p.id in fav_ids else I.heart)|safe }}</button></form>
 <a class="pic" href="/product/{{ p.id }}">{{ svg(p.icon, p.color, 150)|safe }}</a>
 <div class="info"><div class="brand">{{ p.brand }}</div><a class="pname" href="/product/{{ p.id }}">{{ p.name }}</a>
 <div class="stars">★ {{ p.rating }} <span>({{ p.reviews }})</span></div>
 <div class="price">{{ p.price|money }}{% if p.old_price %}<span class="old">{{ p.old_price|money }}</span>{% endif %}</div>
 {% if p.in_stock %}<form class="addq" method="post" action="/cart/add/{{ p.id }}"><input type="hidden" name="next" value="{{ request.full_path }}"><button class="btn">В корзину</button></form>
 {% else %}<div class="oos">нет в наличии</div>{% endif %}</div></div>{% endmacro %}"""

T["home.html"] = r"""{% extends "base.html" %}{% from "card.html" import card with context %}{% block title %}Интернет-магазин косметики{% endblock %}{% block body %}
<div class="hero">
 <div class="banner" style="background:linear-gradient(120deg,#ffd9e6,#f7b5cb)">
  <div style="font-weight:700;letter-spacing:2px;font-size:13px">РАСПРОДАЖА НЕДЕЛИ</div><h1>Скидки до&nbsp;40% на&nbsp;макияж</h1>
  <p>Тушь, помады, палетки и тональные средства любимых брендов</p><div><a class="btn" href="/catalog?cat=Макияж&sale=1">Смотреть все</a></div>
  <div class="art">{{ svg('lipstick','#d63a6a',150)|safe }}{{ svg('palette','#b0326a',190)|safe }}{{ svg('mascara','#5b2a86',130)|safe }}</div></div>
 <div style="display:grid;gap:20px">
  <div class="banner small" style="background:linear-gradient(120deg,#e3f7c0,#c9f227)"><h2>Уход за&nbsp;лицом</h2><p style="font-size:14px">Сыворотки и кремы</p>
   <div><a class="btn" href="/catalog?cat=Уход за лицом">Выбрать</a></div><div class="art">{{ svg('dropper','#2fa07a',95)|safe }}{{ svg('jar','#7fc8a9',105)|safe }}</div></div>
  <div class="banner small" style="background:linear-gradient(120deg,#ece5ff,#c8b7f5)"><h2>Ароматы осени</h2><p style="font-size:14px">Парфюмерия −15%</p>
   <div><a class="btn" href="/catalog?cat=Парфюмерия">Выбрать</a></div><div class="art">{{ svg('perfume','#7a5cc9',100)|safe }}{{ svg('perfume','#d4a52b',80)|safe }}</div></div>
 </div></div>
<div class="circles">{% for c in CATEGORIES %}<a class="circle" href="/catalog?cat={{ c }}"><div class="c">{{ svg(CAT_ICON[c][0], CAT_ICON[c][1], 70)|safe }}</div>{{ c }}</a>{% endfor %}
<a class="circle" href="/catalog?sale=1"><div class="c" style="background:var(--lime);font-size:34px;font-weight:800">%</div>Акции</a></div>
<div class="sec-h"><h2>Хиты продаж</h2><a href="/catalog?sort=popular">Смотреть все</a></div>
<div class="grid">{% for p in hits %}{{ card(p) }}{% endfor %}</div>
<div class="sec-h"><h2>Скидки</h2><a href="/catalog?sale=1">Все акции</a></div>
<div class="grid">{% for p in sale %}{{ card(p) }}{% endfor %}</div>
<div class="sec-h"><h2>Новинки</h2><a href="/catalog?sort=new">Смотреть все</a></div>
<div class="grid">{% for p in new %}{{ card(p) }}{% endfor %}</div>
<div class="sec-h"><h2>Бренды</h2></div>
<div class="brands">{% for b in BRANDS %}<a href="/catalog?brand={{ b }}">{{ b }}</a>{% endfor %}</div>
<div class="benefits"><div>{{ I.truck|safe }}<div><b>Бесплатная доставка</b><br><small>при заказе от 15 000 ₸</small></div></div>
<div>{{ I.shop|safe }}<div><b>Самовывоз из магазина</b><br><small>в день заказа</small></div></div>
<div>{{ I.back|safe }}<div><b>Возврат 14 дней</b><br><small>без лишних вопросов</small></div></div></div>
{% endblock %}"""

T["catalog.html"] = r"""{% extends "base.html" %}{% from "card.html" import card with context %}{% block title %}{{ heading }}{% endblock %}{% block body %}
<div class="crumbs"><a href="/">Главная</a> / <a href="/catalog">Каталог</a>{% if a.cat %} / {{ a.cat }}{% endif %}</div>
<div class="cat-layout">
<form class="filters" method="get" action="/catalog">
 {% if a.q %}<input type="hidden" name="q" value="{{ a.q }}">{% endif %}
 <h4>Категория</h4>
 <label><input type="radio" name="cat" value="" {% if not a.cat %}checked{% endif %}> Все</label>
 {% for c in CATEGORIES %}<label><input type="radio" name="cat" value="{{ c }}" {% if a.cat == c %}checked{% endif %}> {{ c }}</label>{% endfor %}
 <h4>Цена, ₸</h4><div class="row"><input type="number" name="min" placeholder="от {{ pmin }}" value="{{ a.min }}"><input type="number" name="max" placeholder="до {{ pmax }}" value="{{ a.max }}"></div>
 <h4>Бренд</h4>{% for b in BRANDS %}<label><input type="checkbox" name="brand" value="{{ b }}" {% if b in a.brands %}checked{% endif %}> {{ b }}</label>{% endfor %}
 <h4>Наличие</h4><label><input type="checkbox" name="stock" value="1" {% if a.stock %}checked{% endif %}> Только в наличии</label>
 <label><input type="checkbox" name="sale" value="1" {% if a.sale %}checked{% endif %}> Со скидкой</label>
 <input type="hidden" name="sort" value="{{ a.sort }}">
 <button class="btn w" style="margin-top:18px">Показать</button>
 <a href="/catalog" style="display:block;text-align:center;margin-top:12px;font-size:13px;color:#888">Сбросить фильтры</a>
</form>
<div>
 <div class="toolbar"><div><h1>{{ heading }}</h1><div style="color:#888;margin-top:4px">{{ total }} товаров</div></div>
  <form method="get">{% for k, vs in request.args.lists() if k not in ('sort','page') %}{% for v in vs %}<input type="hidden" name="{{ k }}" value="{{ v }}">{% endfor %}{% endfor %}
  <select name="sort" onchange="this.form.submit()">
   {% for v, t in [('popular','По популярности'),('cheap','Сначала дешёвые'),('expensive','Сначала дорогие'),('rating','По рейтингу'),('new','Новинки'),('discount','По размеру скидки')] %}
   <option value="{{ v }}" {% if a.sort == v %}selected{% endif %}>{{ t }}</option>{% endfor %}</select></form></div>
 {% if items %}<div class="grid g4">{% for p in items %}{{ card(p) }}{% endfor %}</div>
 {% if pages > 1 %}<div class="pager">{% for n in range(1, pages + 1) %}{% if n == page %}<b>{{ n }}</b>{% else %}<a href="{{ page_url(n) }}">{{ n }}</a>{% endif %}{% endfor %}</div>{% endif %}
 {% else %}<div class="empty"><div style="font-size:48px">🔍</div><h2>Сожалеем, но ничего не найдено</h2><p style="color:#888">Попробуйте изменить запрос или сбросить фильтры</p><a class="btn" href="/catalog">В каталог</a></div>{% endif %}
</div></div>{% endblock %}"""

T["product.html"] = r"""{% extends "base.html" %}{% from "card.html" import card with context %}{% block title %}{{ p.name }}{% endblock %}{% block body %}
<div class="crumbs"><a href="/">Главная</a> / <a href="/catalog?cat={{ p.category }}">{{ p.category }}</a> / <a href="/catalog?q={{ p.type }}">{{ p.type }}</a> / {{ p.name }}</div>
<div class="pp">
 <div class="thumbs">{% for bg in ['#f2f2f2','#fde7ee','#eef6e0'] %}<div class="{{ 'on' if loop.first }}" onclick="sw({{ loop.index0 }},this)">{{ svg(p.icon, p.color, 86, bg)|safe }}</div>{% endfor %}</div>
 <div class="mainpic" id="mp">
  <div class="tags">{% if p.discount %}<span class="tag">-{{ p.discount }}%</span>{% endif %}{% if p.is_new %}<span class="tag new">NEW</span>{% endif %}</div>
  {% for bg in ['#f2f2f2','#fde7ee','#eef6e0'] %}<div class="v" style="{{ '' if loop.first else 'display:none' }};background:{{ bg }};width:100%;min-height:520px;display:{{ 'flex' if loop.first else 'none' }};align-items:center;justify-content:center">{{ svg(p.icon, p.color, 340)|safe }}</div>{% endfor %}
 </div>
 <div>
  <div class="brand"><a href="/catalog?brand={{ p.brand }}">{{ p.brand }}</a></div><h1>{{ p.name }}</h1>
  <div class="stars">★★★★★ {{ p.rating }} <span>· {{ p.reviews }} отзывов · артикул GA-{{ "%05d"|format(p.id) }}</span></div>
  {% if p.category == 'Макияж' %}<div style="margin-top:16px;font-size:14px">Оттенок: <b id="sh">01</b></div>
  <div class="shades">{% for c in shades %}<span style="background:{{ c }}" class="{{ 'on' if loop.first }}" onclick="document.querySelectorAll('.shades span').forEach(s=>s.classList.remove('on'));this.classList.add('on');document.getElementById('sh').textContent='0{{ loop.index }}'"></span>{% endfor %}</div>{% endif %}
  <div style="font-size:14px;margin-top:10px">Объём: <b>{{ p.volume }}</b></div>
  <div class="price">{{ p.price|money }}{% if p.old_price %}<span class="old">{{ p.old_price|money }}</span>{% endif %}</div>
  {% if p.old_price %}<div class="save">Вы экономите {{ (p.old_price - p.price)|money }}</div>{% endif %}
  {% if p.in_stock %}<div class="ins" style="margin-top:10px">● в наличии</div>
  <form class="buy" method="post" action="/cart/add/{{ p.id }}"><input type="hidden" name="next" value="/product/{{ p.id }}">
   <div class="qty"><button type="button" onclick="q(-1)">−</button><input id="qn" name="qty" value="1" readonly><button type="button" onclick="q(1)">+</button></div>
   <button class="btn">Добавить в корзину</button></form>
  {% else %}<div class="oos" style="margin-top:10px">● нет в наличии</div><div class="buy"><button class="btn" disabled>Нет в наличии</button></div>{% endif %}
  <form method="post" action="/fav/{{ p.id }}" style="margin-top:-6px"><input type="hidden" name="next" value="/product/{{ p.id }}">
   <button class="btn out w">{{ (I.heartf if p.id in fav_ids else I.heart)|safe }} {{ 'В избранном' if p.id in fav_ids else 'Добавить в избранное' }}</button></form>
  <div class="deliv"><div>{{ I.truck|safe }}<span>Доставка курьером, 1–2 дня<small>{{ 'бесплатно' if p.price >= 15000 else 'от 990 ₸, бесплатно от 15 000 ₸' }}</small></span></div>
  <div>{{ I.shop|safe }}<span>Самовывоз из магазина<small>сегодня, бесплатно</small></span></div></div>
 </div></div>
<div class="tabs"><div class="tb"><button class="on" onclick="tab(0,this)">Описание</button><button onclick="tab(1,this)">Применение</button><button onclick="tab(2,this)">Характеристики</button><button onclick="tab(3,this)">Отзывы ({{ revs|length }})</button></div>
 <div class="pane on">{{ p.description }}</div><div class="pane">{{ p.usage }}</div>
 <div class="pane"><table class="props"><tr><td>Бренд</td><td>{{ p.brand }}</td></tr><tr><td>Категория</td><td>{{ p.category }}</td></tr><tr><td>Тип продукта</td><td>{{ p.type }}</td></tr><tr><td>Объём</td><td>{{ p.volume }}</td></tr><tr><td>Артикул</td><td>GA-{{ "%05d"|format(p.id) }}</td></tr></table></div>
 <div class="pane">{% for r in revs %}<div class="review"><b>{{ r.name }}</b><span class="stars">{{ '★' * r.stars }}{{ '☆' * (5 - r.stars) }}</span><div>{{ r.text }}</div></div>{% endfor %}</div></div>
<div class="sec-h"><h2>Похожие товары</h2></div><div class="grid">{% for x in similar %}{{ card(x) }}{% endfor %}</div>
<script>
function q(d){const i=document.getElementById('qn');i.value=Math.max(1,Math.min(10,+i.value+d))}
function tab(n,b){document.querySelectorAll('.tb button').forEach(x=>x.classList.remove('on'));b.classList.add('on');document.querySelectorAll('.pane').forEach((x,k)=>x.classList.toggle('on',k===n))}
function sw(n,el){document.querySelectorAll('.thumbs div').forEach(x=>x.classList.remove('on'));el.classList.add('on');document.querySelectorAll('#mp .v').forEach((x,k)=>x.style.display=k===n?'flex':'none')}
</script>{% endblock %}"""

T["cart.html"] = r"""{% extends "base.html" %}{% block title %}Корзина{% endblock %}{% block body %}
<div class="crumbs"><a href="/">Главная</a> / Корзина</div><h1 style="font-size:34px;margin:0 0 20px">Корзина {% if rows %}<span style="color:#888;font-size:20px">{{ count }} шт.</span>{% endif %}</h1>
{% if msg %}<div class="msg {{ 'ok' if ok else 'bad' }}">{{ msg }}</div>{% endif %}
{% if not rows %}<div class="empty"><div style="font-size:48px">🛒</div><h2>В корзине пока пусто</h2><p style="color:#888">Загляните в каталог — там много интересного</p><a class="btn" href="/catalog">Перейти в каталог</a></div>
{% else %}<div class="cart-l"><div>
{% for p, n in rows %}<div class="citem"><a class="pic" href="/product/{{ p.id }}">{{ svg(p.icon, p.color, 80)|safe }}</a>
 <div><div class="brand">{{ p.brand }}</div><a href="/product/{{ p.id }}" style="font-weight:600">{{ p.name }}</a><div style="color:#888;font-size:13px;margin-top:4px">{{ p.volume }} · {{ p.price|money }} / шт.</div></div>
 <div class="qty" style="width:max-content"><form method="post" action="/cart/minus/{{ p.id }}"><button style="height:40px">−</button></form><input value="{{ n }}" readonly style="height:40px"><form method="post" action="/cart/add/{{ p.id }}"><input type="hidden" name="next" value="/cart"><button style="height:40px">+</button></form></div>
 <div style="font-weight:800;font-size:18px;text-align:right">{{ (p.price * n)|money }}</div>
 <form method="post" action="/cart/remove/{{ p.id }}"><button class="x" title="Удалить">✕</button></form></div>{% endfor %}
<form method="post" action="/cart/clear"><button class="x" style="font-size:14px">Очистить корзину</button></form></div>
<div class="summary"><h3 style="margin-top:0">Ваш заказ</h3>
 <div class="l"><span>Товары ({{ count }})</span><span>{{ sub|money }}</span></div>
 {% if disc %}<div class="l" style="color:#2e8b57"><span>Промокод {{ promo }}</span><span>−{{ disc|money }}</span></div>{% endif %}
 <div class="l"><span>Доставка</span><span>{{ 'бесплатно' if not ship else ship|money }}</span></div>
 {% if ship %}<div style="font-size:12px;color:#888">До бесплатной доставки: {{ (15000 - sub + disc)|money }}</div>{% endif %}
 <form class="promo" method="post" action="/cart/promo"><input name="code" placeholder="Промокод" value="{{ promo or '' }}"><button>OK</button></form>
 <div class="l tot"><span>Итого</span><span>{{ total|money }}</span></div>
 <a class="btn w" href="/checkout" style="margin-top:12px">Оформить заказ</a></div></div>{% endif %}{% endblock %}"""

T["checkout.html"] = r"""{% extends "base.html" %}{% block title %}Оформление заказа{% endblock %}{% block body %}
<div class="crumbs"><a href="/">Главная</a> / <a href="/cart">Корзина</a> / Оформление</div><h1 style="font-size:34px;margin:0 0 20px">Оформление заказа</h1>
<form method="post" class="cart-l" novalidate><div class="form">
 <h3>1. Покупатель</h3><div class="two">
  <div><label>Имя *</label><input name="name" value="{{ f.name }}">{% if e.name %}<div class="err">{{ e.name }}</div>{% endif %}</div>
  <div><label>Телефон *</label><input name="phone" placeholder="+7 7XX XXX XX XX" value="{{ f.phone }}">{% if e.phone %}<div class="err">{{ e.phone }}</div>{% endif %}</div></div>
 <label>Email</label><input name="email" value="{{ f.email }}">{% if e.email %}<div class="err">{{ e.email }}</div>{% endif %}
 <h3 style="margin-top:28px">2. Доставка</h3>
 <label class="opt"><input type="radio" name="delivery" value="courier" {{ 'checked' if f.delivery != 'pickup' }}><span><b>Курьером</b><small>1–2 дня, бесплатно от 15 000 ₸</small></span></label>
 <label class="opt"><input type="radio" name="delivery" value="pickup" {{ 'checked' if f.delivery == 'pickup' }}><span><b>Самовывоз из магазина</b><small>сегодня, бесплатно</small></span></label>
 <label>Адрес доставки</label><input name="address" placeholder="Город, улица, дом, квартира" value="{{ f.address }}">{% if e.address %}<div class="err">{{ e.address }}</div>{% endif %}
 <h3 style="margin-top:28px">3. Оплата</h3>
 <label class="opt"><input type="radio" name="pay" value="card" checked><span><b>Картой онлайн</b></span></label>
 <label class="opt"><input type="radio" name="pay" value="cash"><span><b>При получении</b></span></label>
 <label>Комментарий</label><textarea name="comment" rows="3">{{ f.comment }}</textarea></div>
<div class="summary"><h3 style="margin-top:0">Ваш заказ</h3>{% for p, n in rows %}<div class="l" style="font-size:14px"><span>{{ p.name }} × {{ n }}</span><span>{{ (p.price*n)|money }}</span></div>{% endfor %}
 {% if disc %}<div class="l" style="color:#2e8b57"><span>Промокод</span><span>−{{ disc|money }}</span></div>{% endif %}
 <div class="l"><span>Доставка</span><span>{{ 'бесплатно' if not ship else ship|money }}</span></div>
 <div class="l tot"><span>Итого</span><span>{{ total|money }}</span></div><button class="btn w lime" style="margin-top:12px">Подтвердить заказ</button></div></form>{% endblock %}"""

T["success.html"] = r"""{% extends "base.html" %}{% block title %}Заказ оформлен{% endblock %}{% block body %}
<div class="success" style="margin-top:30px"><div class="tick">✅</div><h1>Спасибо! Заказ №{{ o.no }} оформлен</h1>
<p>Сумма заказа: <b>{{ o.total|money }}</b> · {{ o.count }} товаров · {{ 'Курьером' if o.delivery == 'courier' else 'Самовывоз' }}</p>
<p style="color:#888">Мы отправим SMS на номер {{ o.phone }}, когда заказ будет готов.</p>
<a class="btn" href="/catalog">Продолжить покупки</a> <a class="btn out" href="/orders">Мои заказы</a></div>{% endblock %}"""

T["orders.html"] = r"""{% extends "base.html" %}{% block title %}Мои заказы{% endblock %}{% block body %}
<div class="crumbs"><a href="/">Главная</a> / Мои заказы</div><h1 style="font-size:34px;margin:0 0 20px">Мои заказы</h1>
{% if not orders %}<div class="empty"><div style="font-size:48px">📦</div><h2>Заказов пока нет</h2><a class="btn" href="/catalog">В каталог</a></div>
{% else %}{% for o in orders %}<div class="citem" style="grid-template-columns:1fr 1fr 1fr 1fr"><div><b>Заказ №{{ o.no }}</b><div style="color:#888;font-size:13px">{{ o.date }}</div></div>
<div>{{ o.count }} товаров</div><div><b>{{ o.total|money }}</b></div><div><span class="tag" style="padding:5px 10px">Принят</span></div></div>{% endfor %}{% endif %}{% endblock %}"""

T["favorites.html"] = r"""{% extends "base.html" %}{% from "card.html" import card with context %}{% block title %}Избранное{% endblock %}{% block body %}
<div class="crumbs"><a href="/">Главная</a> / Избранное</div><h1 style="font-size:34px;margin:0 0 20px">Избранное</h1>
{% if items %}<div class="grid">{% for p in items %}{{ card(p) }}{% endfor %}</div>
{% else %}<div class="empty"><div style="font-size:48px">♡</div><h2>В избранном пока пусто</h2><p style="color:#888">Нажмите ♡ на карточке товара, чтобы сохранить его</p><a class="btn" href="/catalog">В каталог</a></div>{% endif %}{% endblock %}"""

T["404.html"] = r"""{% extends "base.html" %}{% block title %}Страница не найдена{% endblock %}{% block body %}
<div class="empty" style="margin-top:30px"><div style="font-size:70px;font-weight:800">404</div><h2>Страница не найдена</h2><a class="btn" href="/">На главную</a></div>{% endblock %}"""

app.jinja_loader = DictLoader(T)


# =====================================================================  БЕТТЕР
@app.get("/")
def home():
    hits = sorted(PRODUCTS, key=lambda p: -p["reviews"])[:5]
    sale = sorted([p for p in PRODUCTS if p["discount"]], key=lambda p: -p["discount"])[:5]
    new = [p for p in PRODUCTS if p["is_new"]][:5]
    return render_template("home.html", hits=hits, sale=sale, new=new)


@app.get("/catalog")
def catalog():
    a = {"q": request.args.get("q", "").strip(), "cat": request.args.get("cat", ""),
         "brands": request.args.getlist("brand"), "min": request.args.get("min", ""),
         "max": request.args.get("max", ""), "stock": request.args.get("stock"),
         "sale": request.args.get("sale"), "sort": request.args.get("sort", "popular")}
    items = search_products(a["q"]) if a["q"] else list(PRODUCTS)
    if a["cat"]:
        items = [p for p in items if p["category"] == a["cat"]]
    if a["brands"]:
        items = [p for p in items if p["brand"] in a["brands"]]
    if a["min"].isdigit():
        items = [p for p in items if p["price"] >= int(a["min"])]
    if a["max"].isdigit():
        items = [p for p in items if p["price"] <= int(a["max"])]
    if a["stock"]:
        items = [p for p in items if p["in_stock"]]
    if a["sale"]:
        items = [p for p in items if p["discount"]]
    sorts = {"popular": lambda p: -p["reviews"], "cheap": lambda p: p["price"], "expensive": lambda p: -p["price"],
             "rating": lambda p: -p["rating"], "new": lambda p: (not p["is_new"], -p["id"]), "discount": lambda p: -p["discount"]}
    items.sort(key=sorts.get(a["sort"], sorts["popular"]))
    per = 24
    pages = max(1, -(-len(items) // per))
    page = min(max(1, request.args.get("page", 1, type=int)), pages)

    def page_url(n):
        args = request.args.to_dict(flat=False)
        args["page"] = [str(n)]
        return url_for("catalog", **args)

    heading = f"Поиск: «{a['q']}»" if a["q"] else (a["cat"] or ("Акции" if a["sale"] else "Каталог"))
    return render_template("catalog.html", a=a, items=items[(page - 1) * per: page * per], total=len(items),
                           page=page, pages=pages, page_url=page_url, heading=heading, pmin=PRICE_MIN, pmax=PRICE_MAX)


@app.get("/product/<int:pid>")
def product_page(pid):
    p = BY_ID.get(pid) or abort(404)
    similar = [x for x in PRODUCTS if x["category"] == p["category"] and x["id"] != pid][:5]
    rnd = random.Random(pid)
    revs = [{"name": rnd.choice(REVIEWERS), "stars": rnd.randint(4, 5) if k else rnd.randint(3, 5),
             "text": rnd.choice(REVIEW_TEXTS)} for k in range(3)]
    return render_template("product.html", p=p, similar=similar, revs=revs, shades=SHADES)


# ---------- себет
def cart_rows():
    cart = session.get("cart", {})
    rows = [(BY_ID[int(k)], n) for k, n in cart.items() if int(k) in BY_ID]
    sub = sum(p["price"] * n for p, n in rows)
    promo = session.get("promo")
    disc = round(sub * PROMO_CODES.get(promo, 0) / 100)
    ship = 0 if sub - disc >= 15000 or not rows else 990  # v3: түзетілді
    return rows, sub, disc, ship, sub - disc + ship, promo


def back(default):
    nxt = request.form.get("next") or default
    return nxt if nxt.startswith("/") else default


@app.post("/cart/add/<int:pid>")
def cart_add(pid):
    p = BY_ID.get(pid)
    if not p or not p["in_stock"]:
        abort(404)
    qty = max(1, min(10, request.form.get("qty", 1, type=int)))
    cart = session.get("cart", {})
    cart[str(pid)] = min(99, cart.get(str(pid), 0) + qty)
    session["cart"] = cart
    nxt = back("/cart")
    if nxt == "/cart":
        return redirect(nxt)
    return redirect(nxt + ("&" if "?" in nxt else "?") + "added=1")


@app.post("/cart/minus/<int:pid>")
def cart_minus(pid):
    cart = session.get("cart", {})
    if str(pid) in cart:
        cart[str(pid)] -= 1
        if cart[str(pid)] <= 0:  # v3: түзетілді
            del cart[str(pid)]
    session["cart"] = cart
    return redirect("/cart")


@app.post("/cart/remove/<int:pid>")
def cart_remove(pid):
    cart = session.get("cart", {})
    cart.pop(str(pid), None)
    session["cart"] = cart
    return redirect("/cart")


@app.post("/cart/clear")
def cart_clear():
    session["cart"] = {}
    session.pop("promo", None)
    return redirect("/cart")


@app.post("/cart/promo")
def cart_promo():
    code = request.form.get("code", "").strip().upper()  # v3: түзетілді
    if code in PROMO_CODES:
        session["promo"] = code
        session["msg"] = (f"Промокод {code} применён: скидка {PROMO_CODES[code]}%", True)
    else:
        session.pop("promo", None)
        session["msg"] = ("Промокод не найден", False)
    return redirect("/cart")


@app.get("/cart")
def cart_page():
    rows, sub, disc, ship, total, promo = cart_rows()
    msg, ok = session.pop("msg", (None, True))
    return render_template("cart.html", rows=rows, sub=sub, disc=disc, ship=ship, total=total, promo=promo,
                           count=sum(n for _, n in rows), msg=msg, ok=ok)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    rows, sub, disc, ship, total, promo = cart_rows()
    if not rows:
        return redirect("/cart")
    f = {k: request.form.get(k, "").strip() for k in ("name", "phone", "email", "address", "comment", "delivery")}
    e = {}
    if request.method == "POST":
        digits = "".join(ch for ch in f["phone"] if ch.isdigit())
        if len(f["name"]) < 2 or any(ch.isdigit() for ch in f["name"]):
            e["name"] = "Введите имя (только буквы)"
        if not (len(digits) == 11 and digits[0] in "78" and digits[1] == "7"):
            e["phone"] = "Введите номер в формате +7 7XX XXX XX XX"
        if f["email"] and ("@" not in f["email"] or "." not in f["email"].split("@")[-1]):
            e["email"] = "Email указан с ошибкой"
        if f["delivery"] != "pickup" and (len(f["address"]) < 8 or not any(ch.isalpha() for ch in f["address"])):
            e["address"] = "Укажите полный адрес доставки"
        if not e:
            if f["delivery"] == "pickup":
                total -= ship
            o = {"no": 10000 + len(ORDERS) + 1, "total": total, "count": sum(n for _, n in rows),
                 "delivery": f["delivery"] or "courier", "phone": f["phone"], "date": time.strftime("%d.%m.%Y %H:%M")}
            ORDERS.append(o)
            session.setdefault("orders", [])
            session["orders"] = session["orders"] + [o["no"]]
            session["cart"] = {}
            session.pop("promo", None)
            return render_template("success.html", o=o)
    return render_template("checkout.html", rows=rows, disc=disc, ship=ship, total=total, f=f, e=e)


@app.get("/orders")
def orders():
    mine = [o for o in ORDERS if o["no"] in session.get("orders", [])][::-1]
    return render_template("orders.html", orders=mine)


# ---------- таңдаулылар
@app.post("/fav/<int:pid>")
def fav(pid):
    favs = session.get("fav", [])
    favs = [x for x in favs if x != pid] if pid in favs else favs + [pid]
    session["fav"] = favs
    return redirect(back("/favorites"))


@app.get("/favorites")
def favorites():
    return render_template("favorites.html", items=[BY_ID[i] for i in session.get("fav", []) if i in BY_ID])


@app.errorhandler(404)
def not_found(_):
    if request.path.startswith("/api/"):
        return jsonify({"error": "not found"}), 404
    return render_template("404.html"), 404


# =====================================================================  API (жүктеме тесттері осыған беріледі)
@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/products")
def api_products():
    db_delay()
    return jsonify(PRODUCTS[:50])


@app.get("/api/products/<int:pid>")
def api_product(pid):
    db_delay()
    p = BY_ID.get(pid)
    if p is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(p)


@app.get("/api/search")
def api_search():
    q = request.args.get("q", "")
    db_delay()
    found = search_products(q)
    return jsonify({"query": q, "count": len(found), "items": found[:20]})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True)
