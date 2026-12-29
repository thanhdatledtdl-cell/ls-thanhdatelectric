# LS Electric — Thành Đạt Electric (ls.thanhdatelectric.com)

Source repo-ready cho website tĩnh thiết bị điện công nghiệp LS Electric,
chuẩn ChipLED V3, nhân bản từ khung web Schneider. Chưa deploy: chờ tạo
GitHub repo `thanhdatledtdl-cell/ls-thanhdatelectric`, Sheet
`WEB_LS_THANHDATELECTRIC_DB` (ID để trống trong `data/config.csv`), DNS
Cloudflare CNAME `ls` và R2 trên tài khoản thanhdatledtdl@gmail.com.

## Cấu trúc

- `generate.py` — generator Python thuần, đọc `data/*.csv`, sinh HTML tĩnh,
  `sitemap.xml`, `robots.txt`, `CNAME` (ls.thanhdatelectric.com), `404.html`.
  Font Be Vietnam Pro, màu LS đỏ/xám/navy.
- `data/san_pham.csv` (50 SP), `data/bai_viet.csv` (50 bài),
  `data/danh_muc.csv` (12 danh mục), `data/kho_anh.csv`, `data/config.csv`
  — dữ liệu import vào Sheet (tab SAN_PHAM/BAI_VIET/DANH_MUC/Kho_Anh/CONFIG).
- `images/` — 50 ảnh thẻ sản phẩm WebP 900x900 dưới 200KB, nướng dải
  THÀNH ĐẠT ELECTRIC · 0986474671.
- `apps-script/Code.gs` — menu "Đẩy web LS" trong Sheet (Kiểm tra dữ liệu /
  Đẩy web lên GitHub / Xuất sitemap) + API Web App có APP_PIN, token trong
  Script Properties.
- `quan-ly/index.html` — app quản lý web tĩnh LS (mặt tiền điều khiển).
- `HUONG-DAN.md` — hướng dẫn vận hành và bước cài đặt một lần.
- `tools/build_ls.py` — sinh lại CSV + ảnh thẻ; `tools/check_site.py` —
  quét sitemap local lỗi 0.

## 5 mã chủ lực

MC-50a (contactor Metasol), ABN103c (MCCB Susol), SV022iG5A-4 (biến tần
iG5A), XBM-DN32S (PLC XGB), BKN 3P (MCB). 30/50 bài viết xoay quanh 5 mã
này, 20 bài còn lại là bài chọn thiết bị. Lô tuần: 50 sản phẩm + 50 bài,
ưu tiên 2-5 mã chủ lực của thương hiệu.

## Chạy lại

```bash
python3 tools/build_ls.py
python3 generate.py
python3 tools/check_site.py
```

## Lưu ý ảnh và thông số

Ảnh đợt đầu là **ảnh thẻ sản phẩm tạm** (nền sáng, tên nhóm + mã lớn, dải
Thành Đạt Electric + hotline) chờ ảnh hãng/R2 — không phải ảnh chụp sản
phẩm thật, không logo/watermark shop khác. Khi có ảnh hãng sạch, thay file
trong `images/` giữ nguyên tên, upload R2 prefix
`kho-anh-tdl/ls-thanhdatelectric/`, kiểm link 200 rồi mới đổi sang R2.
Đường dẫn R2 trong kho_anh.csv là dự kiến, chưa có domain R2 thật.

Không bịa thông số chi tiết: trang sản phẩm chỉ ghi nhóm/dòng/ứng dụng/tiêu
chí chọn và lưu ý kiểm tra nhãn/catalog LS Electric đúng mã. Giá trống hiện
"Liên hệ báo giá". URL_nguon để trang hãng https://www.ls-electric.com/.
