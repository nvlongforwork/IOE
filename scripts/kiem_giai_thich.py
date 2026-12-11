#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm tra phần "explanation" của toàn bộ câu hỏi trong media/json.

Chạy:  python3 scripts/kiem_giai_thich.py            (chỉ in số liệu)
       python3 scripts/kiem_giai_thich.py --chi-tiet  (in kèm ví dụ)
       python3 scripts/kiem_giai_thich.py --lop 5     (chỉ một khối)

Thoát với mã 1 nếu có lỗi, 0 nếu sạch. Mỗi phép kiểm đều bắt một kiểu sai
đã từng xảy ra thật trong kho đề này.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import os
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MEDIA_ROOT = Path(os.environ.get("IOE_MEDIA_ROOT", ROOT / "media")).resolve()
# Từ chức năng tiếng Anh: nhiều từ loại này mà không có dấu tiếng Việt
# thì gần như chắc chắn cả câu viết bằng tiếng Anh.
TU_CHUC_NANG_ANH = re.compile(
    r"\b(the|is|are|and|with|for|that|this|these|those|to|of|in|it|its|which|because)\b",
    re.I,
)
DAU_TIENG_VIET = re.compile(
    r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợ"
    r"ùúủũụưừứửữựỳýỷỹỵđÀÁẢÃẠĂÂÈÉẺẼẸÊÌÍỈĨỊÒÓỎÕỌÔƠÙÚỦŨỤƯỲÝỶỸỴĐ]"
)

# Những khuôn chỉ nói "đáp án đúng vì nó đúng". Đã từng có hơn 10.000 câu
# dùng các khuôn này; đừng để chúng quay lại.
KHUON_VONG_VO = [
    "cung cấp đúng loại thông tin và đúng mẫu ngữ pháp",
    "Hình gốc là dữ kiện trực tiếp",
    "Nghe file gốc, nhận diện từ hoặc cụm từ",
    "Nghe file gốc và xác định đúng chi tiết",
    "Sắp xếp theo trật tự câu",
    "ngữ cảnh và cụm từ đi kèm quyết định",
    "The correct order is",
    "Đặt chủ ngữ trước động từ chính",
    "Sắp xếp các cụm từ theo trật tự chuẩn",
    "→ Lưu ý trật tự",
    "có âm khác với các từ còn lại",
    "Nghe từ hoặc cụm từ trong file MP3",
    "Dựa vào thông tin trực tiếp trong file MP3",
    "là lựa chọn đúng vì phù hợp đồng thời",
    "là lựa chọn phù hợp với ngữ cảnh và cấu trúc",
    "phù hợp với cấu trúc ngữ pháp, nghĩa của câu",
    "Lựa chọn này phù hợp với nghĩa và cấu trúc",
    "Căn cứ vào vị trí của chỗ trống",
    "Câu gốc bị xáo trộn",
    "trật tự này làm rõ ai thực hiện",
    "Chỗ trống có 0 ô",
    "The missing word/part is",
    "Xác định vị trí trọng âm/số âm tiết của các phương án",
    "Bản ghi âm cung cấp trực tiếp thông tin tương ứng với phương án này",
    "Câu này kiểm tra cách dùng từ hoặc cấu trúc ngữ pháp trong ngữ cảnh",
    "đúng nghĩa và đúng từ loại trong ngữ cảnh",
    "nội dung trả lời trực tiếp điều được hỏi",
    "tạo thành cách diễn đạt tự nhiên, đúng nghĩa trong câu",
    "thuộc chủ điểm từ vựng",
    "Đề kiểm tra nghĩa tương đương",
    "Nghe và chọn đáp án",
    "Nghe → tích đáp án",
    "The base word is",
    "with the intended meaning and natural English usage",
    "It follows standard English",
]

# Dấu hiệu chỉ bộ sinh giải thích câu sắp xếp mới tạo ra.
DAU_SAP_XEP = re.compile(
    r"chủ ngữ “[^”]+” đứng đầu|được đảo lên đầu câu|Đáp án gồm \d+ câu|"
    r"chính là chủ ngữ nên đứng đầu|Câu đảo ngữ mở đầu bằng|mở đầu bằng cụm chủ ngữ|"
    r"động từ nguyên mẫu “[^”]+” đứng ngay đầu câu|Vế phụ mở đầu bằng"
)
VIET_TAT = re.compile(r"\b(Mr|Mrs|Ms|Dr|Prof|St|Jr|Sr)\.\s")
TIEN_TO = re.compile(r"^[A-D]\.\s")


def bo_the(s):
    return re.sub(r"<[^>]+>", "", s or "")


def bo_tien_to(s):
    return re.sub(r"^[A-D]\.\s*", "", bo_the(str(s))).strip()


def la_sap_xep(de):
    de = de.strip()
    return de.endswith("/") and de.count("/") >= 2


def so_o_trong(de):
    m = re.search(r"_(?:[ \t]+_)+", de)
    return len(m.group(0).replace(" ", "").replace("\t", "")) if m else 0


def nap(lop_loc=None):
    for path in sorted((MEDIA_ROOT / "json").glob("**/*.json")):
        lop = re.search(r"lop(\d)", str(path))
        if lop_loc and (not lop or int(lop.group(1)) != lop_loc):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for phan in ("part_A", "part_B", "part_C"):
            for q in data.get(phan, []):
                yield path, phan, q


def kiem(lop_loc=None):
    loi = defaultdict(list)
    tong = 0
    khung = Counter()
    khung_vi_du = {}

    for path, phan, q in nap(lop_loc):
        tong += 1
        viet_tat_duong_dan = "media/" + str(path.relative_to(MEDIA_ROOT))
        o = f"{viet_tat_duong_dan} id={q.get('id')}"
        gt_goc = q.get("explanation") or ""
        gt = bo_the(gt_goc).strip()
        de = bo_the(q.get("question", "")).strip()
        dap = bo_the(str(q.get("answer", ""))).strip()
        dap_sach = bo_tien_to(dap)
        co_lua_chon = bool(q.get("options"))
        trich = re.findall(r"“([^”]*)”", gt)
        trich_moi_kieu = trich + re.findall(r"«([^»]*)»", gt) + re.findall(r"'([^']*)'", gt)
        trich_bat_ky = trich or re.findall(r"\"([^\"]*)\"", gt) or re.findall(r"=\s*\S+", gt)

        # 1. không có giải thích
        if not gt:
            loi["1. không có giải thích"].append((o, de[:60]))
            continue

        # 2. quá ngắn mà cũng không trích dẫn gì của riêng câu
        co_tu_anh = re.search(r"\b[A-Za-z]{3,}\b", gt)
        if len(gt) < 40 and not trich_bat_ky and not co_tu_anh:
            loi["2. quá ngắn và không có nội dung riêng"].append((o, gt))

        # 3. viết bằng tiếng Anh
        if (not DAU_TIENG_VIET.search(gt)
                and len(TU_CHUC_NANG_ANH.findall(gt)) >= 4):
            loi["3. viết bằng tiếng Anh"].append((o, gt[:70]))

        # 4. khuôn vòng vo
        for k in KHUON_VONG_VO:
            if k in gt:
                loi["4. dùng lại khuôn vòng vo"].append((o, k))
                break

        # 5. câu "hoàn chỉnh" mà vẫn còn ô trống
        for t in trich_moi_kieu + ([gt.split("Câu đầy đủ", 1)[1]] if "Câu đầy đủ" in gt else []):
            if "_" in t and re.search(r"hoàn chỉnh|Băng đọc|Câu đầy đủ", gt):
                loi["5. câu hoàn chỉnh vẫn còn ô trống"].append((o, t[:60]))
                break

        # 6. tách câu nhầm ở chữ viết tắt (Mr. / Mrs. / Dr. ...)
        if "Đáp án gồm" in gt and VIET_TAT.search(dap):
            loi["6. tách câu nhầm ở chữ viết tắt"].append((o, dap[:60]))

        # 7. số chữ cái nêu trong giải thích không khớp đáp án
        m = re.search(r"gồm (\d+) chữ cái", gt)
        if m and not co_lua_chon and int(m.group(1)) != len(dap_sach):
            loi["7. số chữ cái không khớp đáp án"].append(
                (o, f"ghi {m.group(1)}, đáp án {dap_sach!r} có {len(dap_sach)}")
            )
        m = re.search(r"cần (\d+) chữ cái", gt)
        if m and int(m.group(1)) != len(dap_sach):
            loi["7. số chữ cái không khớp đáp án"].append(
                (o, f"ghi {m.group(1)}, đáp án {dap_sach!r} có {len(dap_sach)}")
            )

        # 8. số ô trống của đề không khớp số chữ cái đáp án
        n_o = so_o_trong(de)
        if n_o and not co_lua_chon and re.fullmatch(r"[A-Za-z]+", dap_sach) and n_o != len(dap_sach):
            loi["8. số ô trống không khớp đáp án"].append(
                (o, f"{n_o} ô nhưng đáp án {dap_sach!r} có {len(dap_sach)} chữ")
            )

        # 9. giải thích kiểu câu sắp xếp gắn nhầm vào câu không phải sắp xếp
        if DAU_SAP_XEP.search(gt) and not la_sap_xep(de):
            loi["9. giải thích kiểu sắp xếp gắn nhầm câu"].append((o, de[:60]))

        # 10. câu sắp xếp mà trích dẫn "câu hoàn chỉnh" khác đáp án
        if la_sap_xep(de):
            m = re.search(r"Câu hoàn chỉnh: “(.*)”\.?\s*(?:Nguồn.*)?$", gt)
            goi = lambda x: re.sub(r"[“”\"']", "", x).strip().rstrip(".")
            if m and goi(m.group(1)) != goi(dap):
                loi["10. câu hoàn chỉnh khác đáp án"].append(
                    (o, f"{m.group(1)[:44]!r} ≠ {dap[:44]!r}")
                )

        # 11. tiền tố A./B./C./D. lọt vào phần trích dẫn
        for t in trich:
            if TIEN_TO.match(t):
                loi["11. tiền tố phương án lọt vào giải thích"].append((o, t[:50]))
                break

        # 12. đáp án còn tiền tố phương án nhưng câu lại không có lựa chọn
        if not co_lua_chon and TIEN_TO.match(dap):
            loi["12. đáp án dính tiền tố mà không có lựa chọn"].append((o, dap[:50]))

        # 13. ghi chú "you luôn đi với X" chỉ đúng khi X là are/were
        m = re.search(r"“you” luôn đi với “([^”]+)”", gt)
        if m and m.group(1).lower() not in ("are", "were", "aren’t", "weren’t"):
            loi["13. ghi chú chủ ngữ you sai động từ"].append((o, m.group(1)))

        # 14. nháy kép cong không cân
        if gt.count("“") != gt.count("”"):
            loi["14. nháy kép cong không cân"].append((o, gt[:60]))

        # 15. chỉ chép lại đáp án, không giải thích gì
        gon = re.sub(r"[\s“”\"'.:–-]+", "", gt).lower()
        if gon in (
            re.sub(r"[\s“”\"'.:–-]+", "", f"đápán{dap}").lower(),
            re.sub(r"[\s“”\"'.:–-]+", "", dap).lower(),
        ):
            loi["15. chỉ chép lại đáp án"].append((o, gt[:60]))

        # gom khuôn để phát hiện khuôn mới sinh sôi
        bo_trich = re.sub(r"“[^”]*”", "§", gt)
        bo_trich = re.sub(r"\d+", "#", bo_trich)
        bo_trich = re.sub(r"Nguồn.*$", "", bo_trich).strip()
        khung[bo_trich] += 1
        khung_vi_du.setdefault(bo_trich, (o, gt[:90]))

    # 16. khuôn lặp nhiều mà KHÔNG chứa nội dung riêng nào (không có trích dẫn)
    for k, n in khung.items():
        if n >= 20 and "§" not in k and len(k) > 30:
            o, vd = khung_vi_du[k]
            loi["16. khuôn lặp mà không có nội dung riêng"].append((f"{o} ({n} câu)", vd))

    return tong, loi


def main():
    if not (MEDIA_ROOT / "json").is_dir():
        sys.exit(f"Missing IOE media JSON: {MEDIA_ROOT / 'json'}")
    ap = argparse.ArgumentParser(description="Kiểm tra phần giải thích của câu hỏi.")
    ap.add_argument("--chi-tiet", action="store_true", help="in kèm ví dụ của mỗi lỗi")
    ap.add_argument("--lop", type=int, default=None, help="chỉ kiểm một khối (3-9)")
    ap.add_argument("--so-vi-du", type=int, default=5, help="số ví dụ in ra mỗi lỗi")
    args = ap.parse_args()

    tong, loi = kiem(args.lop)
    pham_vi = f"khối {args.lop}" if args.lop else "cả 7 khối"
    print(f"Đã kiểm {tong} câu ({pham_vi}).")

    if not loi:
        print("Không phát hiện lỗi nào. ✅")
        return 0

    tong_loi = sum(len(v) for v in loi.values())
    print(f"Phát hiện {tong_loi} lỗi thuộc {len(loi)} nhóm:\n")
    for ten in sorted(loi):
        muc = loi[ten]
        print(f"  [{len(muc):5d}] {ten}")
        if args.chi_tiet:
            for o, chi in muc[: args.so_vi_du]:
                print(f"           {o}: {chi}")
            if len(muc) > args.so_vi_du:
                print(f"           ... còn {len(muc) - args.so_vi_du} câu nữa")
    if not args.chi_tiet:
        print("\nChạy lại với --chi-tiet để xem ví dụ.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
