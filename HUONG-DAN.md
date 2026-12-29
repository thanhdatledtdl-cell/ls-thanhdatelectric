# Hướng dẫn vận hành web LS Electric — Thành Đạt Electric

Web: https://ls.thanhdatelectric.com (repo GitHub Pages riêng
`thanhdatledtdl-cell/ls-thanhdatelectric`, Sheet database riêng
`WEB_LS_THANHDATELECTRIC_DB`, không trộn với web Schneider hay web khác).

## Thanh chỉ làm 3 việc trên menu Sheet

Mở Google Sheet của web, menu **Đẩy web LS** ở thanh menu trên cùng:

1. **1. Kiểm tra dữ liệu** — báo lỗi thiếu mã hãng, thiếu ảnh, trùng slug. Sửa hết lỗi mới đẩy.
2. **2. Đẩy web lên GitHub** — tự kiểm tra lại, đẩy `data.json` + `sitemap.xml` lên repo, ghi tab LOG. GitHub Pages cập nhật sau ít phút.
3. **3. Xuất sitemap** — đếm URL sitemap trước khi đẩy.

Thanh không cần vào GitHub, không cần sửa code.

## Thêm sản phẩm / bài viết

- Thêm dòng vào tab `SAN_PHAM` / `BAI_VIET`, giữ đúng cột. `Trang_thai = Dang` mới hiện trên web.
- Mã hiển thị dạng `TDL-LS-<mã hãng>`, ví dụ `TDL-LS-MC-50a`.
- Giá để trống sẽ hiện **Liên hệ báo giá**. Không ghi giá đối thủ.
- Ảnh: file WebP đã nướng dải Thành Đạt Electric + hotline, ghi tên file vào `Anh_chinh`, ghi kho ảnh vào tab `Kho_Anh`. Ảnh thẻ tạm chờ thay ảnh hãng/R2.
- Lô tuần 50 sản phẩm + 50 bài, ưu tiên 2-5 mã chủ lực: MC-50a, ABN103c, SV022iG5A-4, XBM-DN32S, BKN 3P.
- Sau khi thêm/sửa: bấm Kiểm tra dữ liệu → Đẩy web lên GitHub.

## Cài đặt một lần (người kỹ thuật làm, Thanh chỉ đăng nhập khi được hỏi)

1. Tạo repo GitHub `thanhdatledtdl-cell/ls-thanhdatelectric`, bật Pages từ nhánh `main`, đặt Custom domain `ls.thanhdatelectric.com`.
2. Cloudflare: tạo bản ghi CNAME `ls` → `thanhdatledtdl-cell.github.io`, để **DNS only (mây xám)**.
3. Sheet: tạo `WEB_LS_THANHDATELECTRIC_DB` với các tab `SAN_PHAM`, `BAI_VIET`, `DANH_MUC`, `Kho_Anh`, `CONFIG`, `LOG`, nhập dữ liệu từ `data/*.csv`, điền ID vào CONFIG `SHEET_DB_ID`.
4. Tab `CONFIG` (cột `Khoa`, `Gia_tri`): theo `data/config.csv` — `GITHUB_OWNER=thanhdatledtdl-cell`, `GITHUB_REPO_NAME=ls-thanhdatelectric`, `GITHUB_BRANCH=main`, `R2_PREFIX=kho-anh-tdl/ls-thanhdatelectric/`.
5. Apps Script: dán `apps-script/Code.gs`, Project Settings → Script Properties thêm `GITHUB_TOKEN` (chỉ quyền Contents cho đúng repo này) và `APP_PIN`. **Không dán token/PIN vào Sheet hay code.**
6. Chạy menu Kiểm tra dữ liệu một lần, cấp quyền khi Google hỏi; deploy Web App `/exec` rồi nối URL + PIN vào app quản lý.
7. Đẩy toàn bộ source tĩnh (HTML, `images/`, `sitemap.xml`, `robots.txt`, `CNAME`) lên repo; kiểm tra trang live HTTPS, rồi thêm Search Console + gửi sitemap.

## Sinh lại web tĩnh từ dữ liệu (kỹ thuật)

```bash
python3 tools/build_ls.py     # sinh lại CSV + ảnh thẻ tạm
python3 generate.py           # sinh HTML + sitemap.xml + robots.txt + CNAME
python3 tools/check_site.py   # quét sitemap local, H1, alt, CTA, link hỏng
```

## Quy tắc không đổi

- Hotline duy nhất 0919931213; đúng một bộ CTA Nhắn Zalo / Gọi ngay / Chat AI.
- Không bịa SKU, giá, thông số, bảo hành, chứng nhận. Thông số chi tiết kiểm tra nhãn/catalog LS Electric đúng mã.
- Ảnh chỉ dùng ảnh hãng đã kiểm từng link, không logo/watermark shop khác; nướng dải thương hiệu Thành Đạt Electric trước khi đăng.
- Repo workflow quá 40 ngày chưa commit thì commit giữ nhịp trước mốc 60 ngày.
