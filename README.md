# Giá Onitsuka ở Pháp

Trang xem giá: https://doanhgudboiz.github.io/gia-onitsuka/

- `track.py` đọc giá và size còn hàng trên web Onitsuka Tiger Pháp, ghi vào `data.json`. GitHub chạy nó 2 lần mỗi ngày (`.github/workflows/gia.yml`).
- `index.html` hiện giá, lọc theo size.
- Giá eBay và Vestiaire Collective ghi tay trong `index.html`, vì hai chỗ này không cho máy đọc giá.
- Thêm mẫu giày: thêm link của mẫu vào `PAGES` trong `track.py`.
- Kiểm tra: `python test_track.py`

Không phải trang của Onitsuka Tiger.
