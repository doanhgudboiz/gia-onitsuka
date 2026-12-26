"""Đọc giá và size còn hàng trên web Onitsuka Tiger Pháp, ghi vào data.json."""

import html
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://www.onitsukatiger.com/fr/fr-fr/"
# Mỗi trang có đủ mọi màu của mẫu đó.
PAGES = [
    "mexico-66/p/1183c102-200.html",
    "mexico-66-slip-on/p/1183a360-401.html",
    "mexico-66-paraty/p/1183a437-200.html",
    "serrano/p/1183b400-001.html",
    "mexico-66-sd/p/1183a872-200.html",
]
DATA = Path(__file__).with_name("data.json")


def read_shoes(page):
    title = re.search(r'data-ui-id="page-title-wrapper"[^>]*>([^<]+)', page)
    start = re.search(r'"jsonConfig":\s*(?={")', page)
    if not title or not start:
        raise ValueError("trang không có dữ liệu giá")
    config, _ = json.JSONDecoder().raw_decode(page, start.end())
    options = {a["code"]: a["options"] for a in config["attributes"].values()}
    size_of = {p: float(o["label"]) for o in options["ot_size"] for p in o["products"]}
    url_of = {p: url for urls in config["productUrl"].values() for p, url in urls.items() if url.startswith("https://")}

    shoes = []
    for color in options["color"]:
        products = color["products"]
        in_stock = config["isInStock"].get(color["id"], {})
        cheapest = min((config["optionPrices"][p] for p in products), key=lambda price: price["finalPrice"]["amount"])
        shoes.append({
            "sku": config["styleCodes"][products[0]],
            "model": html.unescape(title[1]).strip(),
            "color": color["label"],
            "url": next((url_of[p] for p in products if p in url_of), None),
            "image": next((config["images"][p][0]["img"].split("?")[0] for p in products if config["images"].get(p)), None),
            "price": cheapest["finalPrice"]["amount"],
            "full_price": cheapest["oldPrice"]["amount"],
            "sizes": sorted({size_of[p] for p in products if in_stock.get(p)}),
        })
    return shoes


def merge(old, new, today):
    """Giữ lịch sử giá cũ, chỉ thêm dòng khi giá đổi."""
    history_of = {shoe["sku"]: shoe["history"] for shoe in old}
    merged = []
    for shoe in new:
        history = history_of.get(shoe["sku"], [])
        if not history or history[-1][1] != shoe["price"]:
            history = [*history, [today, shoe["price"]]]
        merged.append({**shoe, "history": history})
    return merged


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "gia-onitsuka/1.0 (+https://github.com/doanhgudboiz/gia-onitsuka)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def main():
    now = datetime.now(timezone.utc)
    pages = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}
    failed = False
    for path in PAGES:
        try:
            shoes = read_shoes(fetch(BASE + path))
        except (OSError, ValueError, KeyError) as error:
            print(f"LỖI {path}: {error!r}")  # giữ giá cũ của mẫu này, trang web ghi ngày đọc cũ
            failed = True
        else:
            old = pages.get(path, {}).get("shoes", [])
            pages[path] = {"checked": now.isoformat(timespec="minutes"), "shoes": merge(old, shoes, now.date().isoformat())}
            print(f"{path}: {len(shoes)} màu")
        time.sleep(2)
    DATA.write_text(json.dumps(pages, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return failed


if __name__ == "__main__":
    sys.exit(main())
