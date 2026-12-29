#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh data CSV + ảnh thẻ WebP cho web LS Electric (ls.thanhdatelectric.com).
Không bịa thông số chi tiết: chỉ nhóm/dòng/ứng dụng/tiêu chí chọn + lưu ý
kiểm tra nhãn/catalog đúng mã. Ảnh là thẻ sản phẩm tạm chờ ảnh hãng/R2.
Chạy: python3 tools/build_ls.py
"""
import csv, json, os, re, unicodedata
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOTLINE = "0986474671"
NGAY = "2026-12-29"
URL_HANG = "https://www.ls-electric.com/"

CATEGORIES = [
    ("mcb", "MCB LS BKN, BKH", "Aptomat tép MCB LS dòng BKN, BKH bảo vệ quá tải, ngắn mạch cho tủ điện công nghiệp và dân dụng."),
    ("elcb", "ELCB chống rò LS RKN, RKP", "Aptomat chống rò ELCB LS dòng RKN, RKP bảo vệ người và chống cháy do rò điện."),
    ("mccb", "MCCB LS Susol ABN, ABS, ABE", "Aptomat khối MCCB LS Susol ABN, ABS, ABE cho tủ tổng, tủ phân phối nhà xưởng."),
    ("acb", "ACB LS Susol", "Máy cắt không khí ACB LS Susol cho tủ MSB dòng lớn, bảo vệ chọn lọc hệ thống điện nhà máy."),
    ("contactor", "Contactor LS Metasol MC", "Khởi động từ contactor LS Metasol MC-9b đến MC-100a điều khiển động cơ và tải công nghiệp."),
    ("relay-nhiet", "Relay nhiệt LS MT", "Relay nhiệt LS dòng MT bảo vệ quá tải cho động cơ, lắp kèm contactor Metasol."),
    ("bien-tan", "Biến tần LS iG5A, iS7, G100, S100, H100, M100", "Biến tần LS iG5A, iS7, G100, S100, H100, M100 điều khiển tốc độ động cơ, tiết kiệm điện."),
    ("plc", "PLC LS XGB XBM, XBC", "PLC LS XGB dòng XBM, XBC cho tự động hóa máy, băng tải, tủ điều khiển nhà xưởng."),
    ("hmi", "Màn hình HMI LS iXP", "Màn hình cảm ứng HMI LS iXP giám sát, vận hành máy và dây chuyền sản xuất."),
    ("servo", "Servo LS L7", "Servo drive và động cơ servo LS dòng L7 cho máy đóng gói, CNC, tự động hóa chính xác."),
    ("bao-ve-dong-co", "Relay bảo vệ động cơ LS GMP", "Relay bảo vệ động cơ LS GMP giám sát quá tải, mất pha, kẹt rô-to cho động cơ công nghiệp."),
    ("phu-kien", "Phụ kiện LS cho MCCB, contactor", "Tiếp điểm phụ, cuộn cắt phụ kiện LS lắp kèm MCCB Susol và contactor Metasol."),
]
CAT = {c[0]: c for c in CATEGORIES}

# (mã hãng, tên nhóm, danh mục, dòng, ứng dụng, tiêu chí chọn) — 5 mã chủ lực đầu tiên
P = [
    ("MC-50a", "Contactor", "contactor", "Metasol MC", "điều khiển đóng cắt động cơ, bơm, quạt và tải công nghiệp trong tủ điện", "dòng tải động cơ, điện áp cuộn hút, số tiếp điểm phụ và relay nhiệt MT lắp kèm"),
    ("ABN103c", "MCCB", "mccb", "Susol ABN", "aptomat khối cho tủ tổng, tủ phân phối nhà xưởng và nhánh tải lớn", "dòng định mức theo tải, số cực, khả năng cắt và phụ kiện đi kèm theo catalog đúng mã"),
    ("SV022iG5A-4", "Biến tần", "bien-tan", "iG5A", "điều khiển tốc độ động cơ bơm, quạt, băng tải, máy công nghiệp phổ thông", "công suất và dòng định mức động cơ, điện áp nguồn, chế độ tải và nhu cầu truyền thông"),
    ("XBM-DN32S", "PLC", "plc", "XGB XBM", "điều khiển tự động máy, băng tải, tủ điều khiển quy mô vừa và nhỏ", "số ngõ vào/ra cần dùng, loại ngõ ra, module mở rộng và truyền thông theo catalog đúng mã"),
    ("BKN 3P", "MCB 3 cực", "mcb", "BKN", "bảo vệ quá tải, ngắn mạch cho nhánh tải 3 pha trong tủ điện công nghiệp", "dòng định mức theo tải và dây dẫn, đường cong cắt, khả năng cắt theo catalog đúng mã"),
    ("BKN 1P", "MCB 1 cực", "mcb", "BKN", "bảo vệ nhánh tải 1 pha, chiếu sáng, ổ cắm trong tủ điện", "dòng định mức theo tải và tiết diện dây, đường cong cắt theo catalog đúng mã"),
    ("BKN 2P", "MCB 2 cực", "mcb", "BKN", "bảo vệ nhánh tải 1 pha có cắt cả dây trung tính", "dòng định mức theo tải, nhu cầu cắt trung tính và đường cong cắt"),
    ("BKH 1P", "MCB 1 cực", "mcb", "BKH", "bảo vệ nhánh tải 1 pha trong tủ phân phối", "dòng định mức, khả năng cắt yêu cầu và đường cong cắt theo catalog đúng mã"),
    ("BKH 3P", "MCB 3 cực", "mcb", "BKH", "bảo vệ nhánh tải 3 pha, động cơ nhỏ và tủ máy", "dòng định mức theo tải, khả năng cắt và phối hợp bảo vệ với MCCB phía trên"),
    ("RKN 2P", "ELCB chống rò 2 cực", "elcb", "RKN", "chống rò điện bảo vệ người cho nhánh tải 1 pha", "dòng định mức, dòng rò tác động và thời gian tác động theo catalog đúng mã"),
    ("RKN 4P", "ELCB chống rò 4 cực", "elcb", "RKN", "chống rò điện cho tủ phân phối 3 pha, khu vực ẩm ướt", "dòng định mức, dòng rò tác động và phối hợp với MCB/MCCB bảo vệ quá tải"),
    ("RKP 2P", "ELCB chống rò 2 cực", "elcb", "RKP", "chống rò điện cho mạch ổ cắm, thiết bị cầm tay, khu vực sản xuất", "dòng định mức, dòng rò tác động theo yêu cầu an toàn của khu vực lắp đặt"),
    ("ABN53c", "MCCB", "mccb", "Susol ABN", "aptomat khối cho nhánh phân phối và tủ máy", "dòng định mức theo tải, số cực và khả năng cắt theo catalog đúng mã"),
    ("ABN203c", "MCCB", "mccb", "Susol ABN", "aptomat khối cho tủ phân phối dòng lớn hơn trong nhà xưởng", "dòng định mức, khả năng cắt, kích thước lắp đặt và phụ kiện đi kèm"),
    ("ABS103b", "MCCB", "mccb", "Susol ABS", "aptomat khối cho tủ tổng, tủ phân phối yêu cầu khả năng cắt cao hơn", "dòng định mức, khả năng cắt tại điểm lắp và phối hợp chọn lọc với thiết bị phía dưới"),
    ("ABS203b", "MCCB", "mccb", "Susol ABS", "aptomat khối dòng lớn cho tủ phân phối nhà máy", "dòng định mức theo phụ tải tính toán, khả năng cắt và không gian tủ"),
    ("ABE103b", "MCCB", "mccb", "Susol ABE", "aptomat khối cho tủ phân phối và bảo vệ nhánh tải công nghiệp", "dòng định mức, số cực, khả năng cắt và phụ kiện theo catalog đúng mã"),
    ("ABE203b", "MCCB", "mccb", "Susol ABE", "aptomat khối cho tủ tổng quy mô vừa", "dòng định mức, khả năng cắt và điều kiện lắp đặt trong tủ"),
    ("AS-16E3", "ACB máy cắt không khí", "acb", "Susol AS", "máy cắt tổng tủ MSB, bảo vệ chọn lọc hệ thống điện nhà máy", "dòng định mức theo máy biến áp/phụ tải, khả năng cắt, bộ điều khiển bảo vệ và kiểu lắp đặt"),
    ("AS-20E3", "ACB máy cắt không khí", "acb", "Susol AS", "máy cắt tổng dòng lớn cho nhà máy, tòa nhà, trạm phân phối nội bộ", "dòng định mức, khả năng cắt, chức năng bảo vệ và phụ kiện đo lường đi kèm"),
    ("MC-9b", "Contactor", "contactor", "Metasol MC", "đóng cắt động cơ nhỏ, bơm, quạt, chiếu sáng công nghiệp", "dòng tải, điện áp cuộn hút và tần suất đóng cắt"),
    ("MC-18b", "Contactor", "contactor", "Metasol MC", "khởi động động cơ, bơm nước, máy nén khí nhỏ", "dòng định mức theo động cơ, điện áp cuộn hút và relay nhiệt lắp kèm"),
    ("MC-25b", "Contactor", "contactor", "Metasol MC", "điều khiển động cơ, tủ bơm, tủ quạt thông gió", "dòng tải, chế độ khởi động trực tiếp hay sao tam giác, điện áp cuộn hút"),
    ("MC-32a", "Contactor", "contactor", "Metasol MC", "đóng cắt động cơ và tải nhiệt, tủ điều khiển máy", "dòng tải liên tục, điện áp cuộn hút và không gian lắp trong tủ"),
    ("MC-40a", "Contactor", "contactor", "Metasol MC", "khởi động động cơ công suất trung bình, bơm và quạt công nghiệp", "dòng định mức theo động cơ, điện áp cuộn hút, tiếp điểm phụ"),
    ("MC-65a", "Contactor", "contactor", "Metasol MC", "điều khiển động cơ lớn, tủ bơm, hệ thống HVAC", "dòng tải, điện áp cuộn hút, relay nhiệt và MCCB bảo vệ phía trên"),
    ("MC-85a", "Contactor", "contactor", "Metasol MC", "đóng cắt động cơ và tải công nghiệp dòng lớn", "dòng định mức, chế độ làm việc và phụ kiện tiếp điểm phụ"),
    ("MC-100a", "Contactor", "contactor", "Metasol MC", "khởi động động cơ lớn, tủ điều khiển trung tâm", "dòng tải động cơ, điện áp cuộn hút, phối hợp relay nhiệt MT và MCCB"),
    ("MT-32", "Relay nhiệt", "relay-nhiet", "MT", "bảo vệ quá tải động cơ lắp kèm contactor Metasol khung nhỏ", "dải chỉnh dòng theo dòng định mức động cơ và khung contactor lắp kèm"),
    ("MT-63", "Relay nhiệt", "relay-nhiet", "MT", "bảo vệ quá tải động cơ lắp kèm contactor Metasol khung trung bình", "dải chỉnh dòng, cách reset và tiếp điểm báo lỗi cần dùng"),
    ("MT-95", "Relay nhiệt", "relay-nhiet", "MT", "bảo vệ quá tải động cơ lắp kèm contactor Metasol khung lớn", "dải chỉnh dòng theo nhãn động cơ và tương thích khung contactor"),
    ("MT-150", "Relay nhiệt", "relay-nhiet", "MT", "bảo vệ quá tải động cơ lớn trong tủ điều khiển trung tâm", "dải chỉnh dòng, kiểu lắp đặt và phối hợp với MCCB bảo vệ ngắn mạch"),
    ("SV015iG5A-4", "Biến tần", "bien-tan", "iG5A", "điều khiển bơm, quạt, băng tải và máy công nghiệp phổ thông", "dòng định mức động cơ, chế độ tải và môi trường lắp đặt"),
    ("SV037iG5A-4", "Biến tần", "bien-tan", "iG5A", "điều khiển động cơ bơm, quạt, máy nén và dây chuyền sản xuất", "công suất động cơ, dòng tải, nhu cầu điện trở phanh và truyền thông"),
    ("SV055iG5A-4", "Biến tần", "bien-tan", "iG5A", "điều khiển tốc độ động cơ công nghiệp quy mô trung bình", "dòng định mức, chế độ tải nặng/nhẹ và tản nhiệt trong tủ"),
    ("SV110iS7-4", "Biến tần", "bien-tan", "iS7", "điều khiển động cơ yêu cầu mô-men và độ chính xác cao hơn", "công suất/dòng động cơ, chế độ điều khiển và card truyền thông cần dùng"),
    ("LSLV0022G100-4", "Biến tần", "bien-tan", "G100", "điều khiển bơm, quạt, HVAC và máy công nghiệp phổ thông", "công suất động cơ, điện áp nguồn, chức năng bảo vệ và truyền thông"),
    ("LSLV0075S100-4", "Biến tần", "bien-tan", "S100", "điều khiển động cơ máy công nghiệp, băng tải, hệ thống nâng hạ", "dòng định mức, chế độ tải và phụ kiện lọc, phanh đi kèm"),
    ("LSLV0150H100-4", "Biến tần", "bien-tan", "H100", "điều khiển bơm, quạt HVAC, hệ thống cấp nước và xử lý nước", "công suất động cơ, chức năng điều khiển bơm/quạt và truyền thông tòa nhà"),
    ("XBM-DN16S", "PLC", "plc", "XGB XBM", "điều khiển máy nhỏ, tủ điều khiển đơn giản, tự động hóa cục bộ", "số ngõ vào/ra, loại ngõ ra và khả năng mở rộng"),
    ("XBC-DN32H", "PLC", "plc", "XGB XBC", "điều khiển dây chuyền, băng tải, máy đóng gói quy mô vừa", "số điểm vào/ra, module analog/truyền thông và tốc độ xử lý yêu cầu"),
    ("XBC-DN64H", "PLC", "plc", "XGB XBC", "điều khiển hệ thống nhiều điểm vào/ra trong nhà xưởng", "tổng điểm vào/ra dự phòng, module mở rộng và mạng truyền thông"),
    ("iXP70-TTA", "Màn hình HMI", "hmi", "iXP", "giám sát và vận hành máy, tủ điều khiển PLC", "kích thước màn hình, cổng truyền thông với PLC và điều kiện môi trường"),
    ("iXP80-TTA", "Màn hình HMI", "hmi", "iXP", "giám sát dây chuyền, hiển thị thông số và cảnh báo vận hành", "kích thước hiển thị, giao thức kết nối và phần mềm lập trình đi kèm"),
    ("L7SA004B", "Servo drive", "servo", "L7", "điều khiển servo cho máy đóng gói, cấp liệu, định vị", "công suất động cơ servo đi kèm, encoder, chế độ điều khiển và truyền thông"),
    ("L7SA010B", "Servo drive", "servo", "L7", "điều khiển servo trục máy công nghiệp yêu cầu đáp ứng nhanh", "động cơ servo tương thích, mô-men yêu cầu và giao diện điều khiển"),
    ("GMP22", "Relay bảo vệ động cơ", "bao-ve-dong-co", "GMP", "giám sát và bảo vệ động cơ bơm, quạt, máy nén", "dải dòng giám sát, chức năng bảo vệ cần dùng và ngõ ra báo lỗi"),
    ("GMP60", "Relay bảo vệ động cơ", "bao-ve-dong-co", "GMP", "bảo vệ động cơ công nghiệp, cảnh báo sự cố về tủ điều khiển", "dải dòng, chức năng mất pha/quá tải và cách đấu nối biến dòng nếu có"),
    ("AU-1", "Tiếp điểm phụ", "phu-kien", "Phụ kiện Metasol/Susol", "bổ sung tiếp điểm phụ báo trạng thái cho contactor/MCCB", "thiết bị chính lắp kèm, số tiếp điểm và kiểu lắp theo catalog đúng mã"),
    ("SHT", "Cuộn cắt shunt trip", "phu-kien", "Phụ kiện Susol", "cắt MCCB/ACB từ xa bằng tín hiệu điều khiển, liên động an toàn", "thiết bị chính lắp kèm, điện áp điều khiển và sơ đồ đấu nối theo catalog"),
]

def slugify(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def faq_sp(ma, nhom):
    return json.dumps([
        {"q": f"{ma} giá bao nhiêu tại Thành Đạt Electric?",
         "a": f"Giá {ma} báo theo số lượng và thời điểm đặt. Gửi mã {ma} qua Zalo hoặc gọi {HOTLINE} để nhận báo giá."},
        {"q": f"Chọn {ma} cần kiểm tra thông tin gì?",
         "a": f"Kiểm tra dòng tải, điện áp, số cực hoặc điện áp điều khiển và phụ kiện đi kèm theo nhãn/catalog LS Electric đúng mã {ma} trước khi đặt."},
        {"q": f"{ma} có phải hàng LS Electric chính hãng không?",
         "a": f"Sản phẩm bán theo mã hãng LS Electric {ma}, khách đối chiếu nhãn và mã trên thiết bị khi nhận hàng."},
        {"q": "Thành Đạt Electric giao hàng ở đâu?",
         "a": "Thành Đạt Electric tại Hà Đông, Hà Nội, giao hàng toàn quốc cho nhà xưởng, công trình và tủ điện."},
    ], ensure_ascii=False)

def build_products():
    rows, kho = [], []
    for ma, nhom, cat, dong, ung_dung, tieu_chi in P:
        ten = f"{nhom} LS {dong} {ma}"
        slug = slugify(ten)
        anh = f"ls-{slugify(ma)}.webp"
        alt = f"{ten} chính hãng LS Electric"
        mo_ta = (f"{ten} dùng cho {ung_dung}. Thiết bị điện công nghiệp LS Electric "
                 f"bán theo mã hãng {ma}, tư vấn chọn đúng tải và báo giá tại Thành Đạt Electric, hotline {HOTLINE}.")
        thong_so = (f"Mã hãng LS Electric: {ma}; Dòng sản phẩm: {dong}; Nhóm thiết bị: {nhom}; "
                    f"Ứng dụng: {ung_dung}; Tiêu chí chọn: {tieu_chi}; "
                    f"Lưu ý: kiểm tra nhãn và catalog LS Electric đúng mã {ma} trước khi lắp đặt, không suy thông số từ mã tương tự")
        rows.append({
            "Ma_TDL": f"TDL-LS-{ma}", "Ma_hang": ma, "Ten_san_pham": ten, "Danh_muc": cat,
            "Dong_san_pham": dong, "Gia": "", "Mo_ta_ngan": mo_ta, "Thong_so": thong_so,
            "Anh_chinh": anh, "Anh_phu": "", "Alt": alt, "YouTube": "",
            "URL_nguon": URL_HANG, "Trang_thai": "Dang", "Ngay_dang": NGAY, "Slug": slug,
            "SEO_title": f"{ten} | Thành Đạt Electric",
            "Meta_description": f"{ten}: {ung_dung}. Giá liên hệ báo giá theo số lượng, hotline/Zalo {HOTLINE}, giao toàn quốc.",
            "FAQ": faq_sp(ma, nhom),
        })
        kho.append({"Ma_TDL": f"TDL-LS-{ma}", "Ma_hang": ma, "File_anh": anh,
                    "URL_R2_du_kien": f"kho-anh-tdl/ls-thanhdatelectric/{anh}",
                    "URL_nguon": "", "Alt": alt,
                    "Trang_thai": "Anh_the_tam_cho_anh_hang_R2"})
    return rows, kho

CHU_LUC = ["MC-50a", "ABN103c", "SV022iG5A-4", "XBM-DN32S", "BKN 3P"]
GOC_CHU_LUC = [
    ("Cách chọn {ma} đúng tải cho tủ điện công nghiệp", "chọn đúng tải, tránh chọn thừa hoặc thiếu gây nhảy bảo vệ và tốn chi phí"),
    ("{ma} dùng cho ứng dụng nào, khi nào nên chọn", "nhận diện đúng ứng dụng thực tế trước khi quyết định mua"),
    ("Lỗi thường gặp khi lắp và vận hành {ma}", "tránh các lỗi đấu nối, cài đặt và phối hợp bảo vệ hay gặp tại công trình"),
    ("So sánh {ma} với mã lân cận cùng dòng LS", "cân nhắc giữa các mã gần nhau theo tải thật thay vì chọn theo cảm tính"),
    ("Checklist kiểm tra {ma} trước khi đặt hàng và nghiệm thu", "đối chiếu nhãn, mã hãng, phụ kiện và điều kiện lắp đặt trước khi thanh toán"),
    ("Báo giá {ma} tại Hà Đông, Hà Nội và giao toàn quốc", "cách gửi mã, số lượng để nhận báo giá nhanh và đúng cấu hình"),
]
BAI_CHON = [
    ("Cách chọn MCB LS BKN, BKH cho tủ điện công nghiệp", "mcb"),
    ("Cách chọn MCCB LS Susol ABN, ABS, ABE theo phụ tải", "mccb"),
    ("Phân biệt MCB, MCCB và ACB LS trong tủ phân phối", "mccb"),
    ("Cách chọn contactor LS Metasol MC theo động cơ", "contactor"),
    ("Chọn relay nhiệt LS MT lắp kèm contactor Metasol", "relay-nhiet"),
    ("Khởi động sao tam giác bằng contactor LS Metasol cần lưu ý gì", "contactor"),
    ("Cách chọn biến tần LS iG5A cho bơm, quạt, băng tải", "bien-tan"),
    ("So sánh biến tần LS iG5A, iS7, G100, S100, H100, M100", "bien-tan"),
    ("Biến tần LS H100 cho HVAC và hệ thống bơm nước", "bien-tan"),
    ("Biến tần LS M100 cho máy nhỏ và thiết bị OEM", "bien-tan"),
    ("Cách chọn PLC LS XGB XBM, XBC theo số điểm vào ra", "plc"),
    ("Kết nối PLC LS XGB với HMI iXP trong tủ điều khiển", "hmi"),
    ("Cách chọn màn hình HMI LS iXP cho máy công nghiệp", "hmi"),
    ("Servo LS L7 dùng cho máy đóng gói và định vị", "servo"),
    ("ELCB LS RKN, RKP chống rò điện chọn dòng rò thế nào", "elcb"),
    ("Relay bảo vệ động cơ LS GMP khác relay nhiệt MT ở điểm nào", "bao-ve-dong-co"),
    ("Phối hợp bảo vệ chọn lọc MCB, MCCB, ACB LS trong nhà xưởng", "acb"),
    ("ACB LS Susol cho tủ MSB: tiêu chí chọn và nghiệm thu", "acb"),
    ("Phụ kiện tiếp điểm phụ và cuộn cắt LS lắp kèm MCCB", "phu-kien"),
    ("Quy trình gửi mã thiết bị LS để báo giá đúng và nhanh", "contactor"),
]

def noi_dung_bai(tieu_de, trong_tam, sp, cat_slug):
    ma = sp["Ma_hang"] if sp else "thiết bị LS"
    link_sp = (f'<a href="/san-pham/{sp["Slug"]}/">{sp["Ten_san_pham"]}</a>' if sp else "thiết bị LS Electric")
    cat_name = CAT[cat_slug][1]
    return f"""<p>{tieu_de} là nội dung Thành Đạt Electric tư vấn thường xuyên cho khách làm tủ điện nhà xưởng, tủ máy và cải tạo hệ thống cũ. Trọng tâm của bài là {trong_tam}. Nguyên tắc xuyên suốt: chọn thiết bị theo tải thật, điện áp thật và điều kiện lắp đặt thật, đối chiếu nhãn và catalog LS Electric đúng mã trước khi đặt hàng, không chọn theo cảm tính hay chỉ nhìn giá rẻ nhất.</p>
<h2>Nguyên tắc chọn đúng ngay từ đầu</h2>
<p>Trước hết cần xác định rõ tải: dòng điện làm việc, điện áp nguồn, số pha, chế độ khởi động và thời gian vận hành liên tục. Với {link_sp}, hãy ghi lại mã hãng đầy đủ trên nhãn thiết bị cũ hoặc trong bản vẽ tủ điện, chụp ảnh nhãn và ảnh vị trí lắp đặt để đối chiếu. Các thông số chi tiết như khả năng cắt, dải chỉnh dòng hay điện áp điều khiển phải kiểm tra trên catalog LS Electric đúng mã {ma}, không suy ra từ mã tương tự của hãng khác.</p>
<h2>Tiêu chí kiểm tra tại công trình</h2>
<p>Kiểm tra không gian lắp đặt trong tủ, khoảng cách tản nhiệt, tiết diện dây dẫn và đầu cốt đấu nối. Thiết bị bảo vệ phía trên và phía dưới cần phối hợp chọn lọc để sự cố nhánh nhỏ không làm mất điện toàn bộ tủ. Nếu thay thế thiết bị cũ khác hãng, cần so sánh kích thước, cách đấu nối và phụ kiện đi kèm, không chỉ so dòng định mức ghi trên vỏ.</p>
<h2>Lỗi thường gặp và cách tránh</h2>
<p>Lỗi phổ biến nhất là chọn dòng định mức quá sát tải khiến thiết bị tác động khi khởi động, hoặc chọn quá lớn khiến bảo vệ không còn ý nghĩa với dây dẫn. Lỗi thứ hai là bỏ qua điện áp điều khiển của cuộn hút, cuộn cắt và tiếp điểm phụ. Lỗi thứ ba là không kiểm tra phụ kiện đi kèm như relay nhiệt, tiếp điểm phụ, module truyền thông. Xem thêm nhóm <a href="/danh-muc/{cat_slug}/">{cat_name}</a> để chọn đúng dòng sản phẩm trước khi chốt mã.</p>
<h2>Kết luận và cách đặt hàng</h2>
<p>Khi đã xác định được mã, gửi mã hãng kèm số lượng và ảnh nhãn qua Zalo hoặc gọi {HOTLINE} để Thành Đạt Electric tại Hà Đông, Hà Nội kiểm tra cấu hình và báo giá. Giá báo theo số lượng và thời điểm đặt, giao hàng toàn quốc cho nhà xưởng, công trình và tủ điện.</p>"""

def faq_bai(tieu_de, ma):
    return json.dumps([
        {"q": f"{tieu_de} cần chuẩn bị thông tin gì?",
         "a": f"Chuẩn bị mã hãng {ma} nếu đã có, dòng tải, điện áp nguồn, số lượng và ảnh nhãn thiết bị cũ hoặc ảnh tủ điện để đối chiếu đúng cấu hình."},
        {"q": "Thông số chi tiết của thiết bị LS kiểm tra ở đâu?",
         "a": "Kiểm tra nhãn trên thiết bị và catalog LS Electric đúng mã hãng. Không suy thông số từ mã tương tự hoặc từ trang bán hàng của shop khác."},
        {"q": "Thành Đạt Electric báo giá và giao hàng thế nào?",
         "a": f"Gửi mã và số lượng qua Zalo hoặc gọi {HOTLINE} để nhận báo giá theo thời điểm đặt. Thành Đạt Electric tại Hà Đông, Hà Nội, giao hàng toàn quốc."},
    ], ensure_ascii=False)

def build_articles(products):
    by_ma = {p["Ma_hang"]: p for p in products}
    rows = []
    for ma in CHU_LUC:
        sp = by_ma[ma]
        for mau_tieu_de, trong_tam in GOC_CHU_LUC:
            tieu_de = mau_tieu_de.format(ma=ma)
            rows.append((tieu_de, trong_tam, sp, sp["Danh_muc"]))
    for tieu_de, cat_slug in BAI_CHON:
        sp = next((p for p in products if p["Danh_muc"] == cat_slug), products[0])
        rows.append((tieu_de, "chọn đúng nhóm thiết bị LS theo tải và ứng dụng thực tế", sp, cat_slug))
    out = []
    for i, (tieu_de, trong_tam, sp, cat_slug) in enumerate(rows):
        slug = slugify(tieu_de)
        out.append({
            "Slug": slug, "Tieu_de": tieu_de, "Danh_muc": CAT[cat_slug][1],
            "Mo_ta_ngan": f"{tieu_de}: nguyên tắc chọn, lỗi thường gặp và trình tự kiểm tra trước khi đặt hàng, tư vấn bởi Thành Đạt Electric, hotline {HOTLINE}.",
            "Noi_dung": noi_dung_bai(tieu_de, trong_tam, sp, cat_slug),
            "Anh_hero": sp["Anh_chinh"], "Alt": f"{tieu_de} - thiết bị điện LS Electric tại Thành Đạt Electric",
            "YouTube": "", "Trang_thai": "Dang", "Ngay_dang": NGAY,
            "SEO_title": f"{tieu_de} | Thành Đạt Electric",
            "Meta_description": f"{tieu_de}. Tư vấn theo mã hãng LS Electric, báo giá theo số lượng, hotline/Zalo {HOTLINE}, giao toàn quốc.",
            "FAQ": faq_bai(tieu_de, sp["Ma_hang"]),
        })
    assert len({r["Slug"] for r in out}) == len(out), "trùng slug bài viết"
    return out

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NAVY, RED, GREY = (10, 42, 74), (200, 16, 46), (90, 107, 122)

def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def center(draw, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text(((900 - w) / 2, y), text, font=font, fill=fill)
    return y + font.size + 14

def make_image(p):
    img = Image.new("RGB", (900, 900), (244, 246, 248))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 900, 18], fill=RED)
    # thẻ thiết bị sạch: khối máy xám/navy + cực đấu nối, không giả ảnh hãng
    d.rounded_rectangle([300, 120, 600, 500], radius=28, fill=(226, 232, 238), outline=GREY, width=4)
    d.rectangle([300, 120, 600, 190], fill=NAVY)
    center(d, 132, "LS Electric", ImageFont.truetype(FONT_B, 40), (255, 255, 255))
    for x in (345, 435, 525):
        d.ellipse([x - 22, 235, x + 22, 279], outline=GREY, width=5)
        d.ellipse([x - 22, 405, x + 22, 449], outline=GREY, width=5)
    d.rectangle([325, 305, 575, 375], fill=RED)
    center(d, 322, p["Dong_san_pham"][:18], ImageFont.truetype(FONT_B, 30), (255, 255, 255))
    y = 545
    for line in wrap(d, p["Ten_san_pham"].rsplit(" ", 1)[0] if " " in p["Ma_hang"] else p["Ten_san_pham"].replace(p["Ma_hang"], "").strip(),
                     ImageFont.truetype(FONT_B, 44), 800)[:2]:
        y = center(d, y, line, ImageFont.truetype(FONT_B, 44), NAVY)
    ma_font = ImageFont.truetype(FONT_B, 72 if len(p["Ma_hang"]) <= 12 else 56)
    y = center(d, y + 6, p["Ma_hang"], ma_font, RED)
    center(d, y + 2, f"Mã TDL: {p['Ma_TDL']} · Liên hệ báo giá", ImageFont.truetype(FONT_R, 32), GREY)
    d.rectangle([0, 812, 900, 900], fill=NAVY)
    center(d, 838, f"THÀNH ĐẠT ELECTRIC · {HOTLINE}", ImageFont.truetype(FONT_B, 40), (255, 255, 255))
    path = os.path.join(BASE, "images", p["Anh_chinh"])
    img.save(path, "WEBP", quality=82, method=6)
    return os.path.getsize(path)

def write_csv(name, rows, fields):
    with open(os.path.join(BASE, "data", name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)

def main():
    os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
    os.makedirs(os.path.join(BASE, "images"), exist_ok=True)
    products, kho = build_products()
    assert len(products) == 50 and len({p["Slug"] for p in products}) == 50
    articles = build_articles(products)
    assert len(articles) == 50
    sizes = [make_image(p) for p in products]
    write_csv("san_pham.csv", products, list(products[0].keys()))
    write_csv("bai_viet.csv", articles, list(articles[0].keys()))
    write_csv("kho_anh.csv", kho, list(kho[0].keys()))
    write_csv("danh_muc.csv",
              [{"Slug": s, "Ten_danh_muc": n, "Mo_ta": m, "Thu_tu": i + 1, "Trang_thai": "Dang"}
               for i, (s, n, m) in enumerate(CATEGORIES)],
              ["Slug", "Ten_danh_muc", "Mo_ta", "Thu_tu", "Trang_thai"])
    config = [
        ("DOMAIN", "ls.thanhdatelectric.com"),
        ("BRAND", "LS Electric"),
        ("HOTLINE", HOTLINE),
        ("EMAIL_CHU", "thanhdatledtdl@gmail.com"),
        ("SHEET_DB_NAME", "WEB_LS_THANHDATELECTRIC_DB"),
        ("SHEET_DB_ID", ""),
        ("GITHUB_OWNER", "thanhdatledtdl-cell"),
        ("GITHUB_REPO_NAME", "ls-thanhdatelectric"),
        ("GITHUB_REPO", "thanhdatledtdl-cell/ls-thanhdatelectric"),
        ("GITHUB_BRANCH", "main"),
        ("GITHUB_PAGES_URL", "https://thanhdatledtdl-cell.github.io/ls-thanhdatelectric/"),
        ("R2_BUCKET", "tdl-images"),
        ("R2_PREFIX", "kho-anh-tdl/ls-thanhdatelectric/"),
        ("R2_PUBLIC_BASE", ""),
    ]
    write_csv("config.csv", [{"Khoa": k, "Gia_tri": v} for k, v in config], ["Khoa", "Gia_tri"])
    print(f"OK: {len(products)} SP, {len(articles)} bài, {len(CATEGORIES)} danh mục, "
          f"50 ảnh WebP lớn nhất {max(sizes)//1024}KB")

if __name__ == "__main__":
    main()
