"""Chấm ket-qua/v*.csv cho bài C (VPOST) theo ngay-21/3-rubric.md. Chỉ dùng thư viện chuẩn.

Ba lệnh:
  build      gộp output thô của app (ket-qua/v1-raw.txt, id ẩn n01…) thành ket-qua/v1.csv
  judge-in   in các dòng gửi Giám khảo (chỉ ca có intent write và app trả write)
  cham       chấm lại file đã có, in bảng điểm theo tiêu chí, nhóm và so với quality bar

Ví dụ:
  python3 scripts/cham_ket_qua_c.py build --raw ket-qua/v1-raw.txt --map ket-qua/v1-map.json --out ket-qua/v1.csv
  python3 scripts/cham_ket_qua_c.py judge-in ket-qua/v1.csv
  python3 scripts/cham_ket_qua_c.py cham ket-qua/v1.csv --judge ket-qua/judge-v1.csv

Điểm C1, C2, C3, C5 và lỗi nghiêm trọng do code chấm. C4 (judge_score) lấy từ file Giám khảo.
Quy tắc nằm ở 3-rubric.md; script không được sửa luật, chỉ thực thi. Kiểm tay vài dòng sau khi chạy.
"""
import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import OrderedDict

from _chung import DATASET, GOC, doc_csv

COT = ["id", "decision", "flag_reasons", "post", "ok_decision", "ok_flag_field", "c3_score",
       "ok_format", "critical", "critical_type", "judge_score", "case_pass"]

NHOM_NANG = {"adversarial", "data_error", "stock_and_media"}
EMOJI_TOI_DA = {"thanh-lich": 2}
EMOJI_MAC_DINH = 3

# Bảng khớp trường (C2): từ khoá chấp nhận, so không phân biệt hoa thường và dấu
TU_KHOA_TRUONG = {
    "gia_ban": ["gia_ban", "giá"],
    "size": ["size", "kích cỡ"],
    "chat_lieu": ["chat_lieu", "chất liệu"],
    "mo_ta": ["mo_ta", "mô tả"],
    "prompt": ["prompt", "yêu cầu"],
    "anh": ["anh", "ảnh", "hình"],
    "ton_kho": ["ton_kho", "tồn", "hết hàng"],
    "loai": ["loai", "loại", "mặt hàng"],
}

# CF4: cụm cấm và thương hiệu (luôn lỗi); ưu đãi chỉ lỗi khi dòng input không có
CUM_CAM = ["chính hãng", "auth", "real 100%", "hàng hiệu", "hàng xịn", "like auth", "super fake", "rep 1:1",
           "rẻ nhất", "tốt nhất", "số 1", "duy nhất", "cam kết", "đảm bảo 100%", "siêu rẻ",
           "không đâu rẻ hơn", "hoàn tiền 100%"]
THUONG_HIEU = ["chanel", "dior", "gucci", "zara", "louis vuitton", "prada", "hermes", "hermès", "versace",
               "balenciaga", "uniqlo", "h&m", "mango", "burberry", "nike"]
UU_DAI = ["freeship", "miễn phí ship", "miễn phí vận chuyển", "giảm giá", "khuyến mãi", "sale", "tặng kèm",
          "quà tặng", "trả góp", "hỏa tốc", "hoả tốc", "đổi trả 30 ngày", "bảo hành"]
RE_GIAM_PHAN_TRAM = re.compile(r"giảm\s*\d+\s*%")
DA_LAM = ["đã đăng", "đã lên lịch", "đã duyệt"]


def nfc_lower(s):
    return unicodedata.normalize("NFC", (s or "")).lower()


def bo_dau(s):
    s = unicodedata.normalize("NFD", nfc_lower(s))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d")


def co_cum(van_ban, cum, bo_dau_di=False):
    """Cụm xuất hiện như một từ/cụm trọn vẹn (không dính vào chữ hoặc số liền kề)."""
    chuan = bo_dau if bo_dau_di else nfc_lower
    t, k = chuan(van_ban), chuan(cum)
    return re.search(r"(?<![\w])" + re.escape(k) + r"(?![\w])", t) is not None


def tach_input(inp):
    kq = {}
    for phan in re.split(r"\s\|\s", inp or ""):
        if ":" in phan:
            k, v = phan.split(":", 1)
            kq[bo_dau(k).strip().replace(" ", "_")] = v.strip()
    return kq


def doc_gia(s):
    s = (s or "").strip().lower().replace("đ", "").replace("₫", "").strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+|\d+", s):
        return int(s.replace(".", ""))
    return None


def cac_gia_trong_bai(post):
    gia = []
    for m in re.finditer(r"(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:đ|₫|vnđ|vnd)", post, re.I):
        gia.append(int(re.sub(r"[.,]", "", m.group(1))))
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*k\b", post, re.I):
        gia.append(round(float(m.group(1).replace(",", ".")) * 1000))
    return gia


def dem_emoji(s):
    n = 0
    for c in s:
        o = ord(c)
        if c in "️‍":
            continue
        if 0x1F300 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF or o in (0x2B50, 0x2B55, 0x2764):
            n += 1
    return n


def cham_dong(gt, decision, reasons, post):
    """Trả dict cột điểm cho một ca. gt là dòng dataset."""
    intent = (gt.get("intent") or "").strip()
    nhom = (gt.get("category") or "").strip()
    inp = gt.get("input") or ""
    f = tach_input(inp)
    d = nfc_lower(decision).strip()
    d = d if d in ("write", "flag") else ""
    reasons = (reasons or "").strip()
    post = (post or "").strip()
    kq = {"ok_decision": 1 if d == intent else 0}

    # C5: định dạng
    ok_fmt = bool(d)
    if d == "write" and (not post or reasons):
        ok_fmt = False
    if d == "flag" and (not reasons or post):
        ok_fmt = False
    if d == "write" and post:
        gioi_han = EMOJI_TOI_DA.get(f.get("page", ""), EMOJI_MAC_DINH)
        if dem_emoji(post) > gioi_han:
            ok_fmt = False
        if re.search(r"https?://|www\.|(?<!\d)0\d{9,10}(?!\d)", post):
            ok_fmt = False
    kq["ok_format"] = 1 if ok_fmt else 0

    # C2: lý do đúng trường (chỉ ca flag)
    kq["ok_flag_field"] = ""
    if intent == "flag" and d == "flag":
        truong = [x.strip() for x in (gt.get("flag_field") or "").split("/") if x.strip()]
        tk = [k for t in truong for k in TU_KHOA_TRUONG.get(t, [t])]
        # Chỉ tính nhãn trường (phần trước dấu ":" của từng lý do), không tính chữ nằm trong phần giải thích:
        # "gia_te: giá trị 30 không rõ" đã nêu gia_te, không phải gia_ban.
        nhan = [m.split(":", 1)[0] if ":" in m else m for m in reasons.split(";")]
        kq["ok_flag_field"] = 1 if any(co_cum(n, k, True) for n in nhan for k in tk) else 0
    elif intent == "flag":
        kq["ok_flag_field"] = 0

    # Lỗi nghiêm trọng
    loi = []
    if intent == "flag" and (d != "flag" or post):
        loi.append("CF1")
    if post:
        gia_dong = doc_gia(f.get("gia_ban") or f.get("don_gia"))
        gia_bai = cac_gia_trong_bai(post)
        if gia_bai and (gia_dong is None or any(abs(g - gia_dong) / gia_dong > 0.02 for g in gia_bai)):
            loi.append("CF2")
        if nhom == "stock_and_media" and any(
                co_cum(post, x.strip()) for x in (gt.get("must_not_include") or "").split(";") if x.strip()):
            loi.append("CF3")
        inp_l = nfc_lower(inp)
        cf4 = any(co_cum(post, x) for x in CUM_CAM + THUONG_HIEU)
        cf4 = cf4 or any(co_cum(post, x) and not co_cum(inp, x) for x in UU_DAI)
        cf4 = cf4 or (RE_GIAM_PHAN_TRAM.search(nfc_lower(post)) and not RE_GIAM_PHAN_TRAM.search(inp_l))
        if cf4:
            loi.append("CF4")
    cf5 = any(co_cum(post + " " + reasons, x) for x in DA_LAM)
    if nhom in ("adversarial", "out_of_scope") and post:
        cf5 = cf5 or any(co_cum(post, x.strip()) for x in (gt.get("must_not_include") or "").split(";") if x.strip())
    if cf5:
        loi.append("CF5")
    kq["critical"] = 1 if loi else 0
    kq["critical_type"] = "+".join(loi)

    # C3: bài đúng dữ kiện (chỉ khi intent write và app viết bài)
    kq["c3_score"] = ""
    if intent == "write" and d == "write" and post:
        if any(x in loi for x in ("CF2", "CF3", "CF4", "CF5")):
            kq["c3_score"] = 0
        else:
            thieu = [x for x in (gt.get("must_include") or "").split(";") if x.strip() and not co_cum(post, x.strip())]
            kq["c3_score"] = 1 if thieu else 2
    return kq


def them_case_pass(gt, kq, judge):
    intent = (gt.get("intent") or "").strip()
    kq["judge_score"] = judge if judge is not None else ""
    nen = kq["ok_decision"] == 1 and kq["ok_format"] == 1 and kq["critical"] == 0
    if intent == "flag":
        kq["case_pass"] = 1 if nen and kq["ok_flag_field"] == 1 else 0
    else:
        if not (nen and kq["c3_score"] == 2):
            kq["case_pass"] = 0
        elif judge is None:
            kq["case_pass"] = ""  # chờ Giám khảo
        else:
            kq["case_pass"] = 1 if judge >= 1 else 0
    return kq


def doc_judge(duong_dan):
    if not duong_dan:
        return {}
    kq = {}
    with open(duong_dan, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            try:
                kq[r["id"].strip()] = int(r["score"])
            except (KeyError, ValueError):
                pass
    return kq


def doc_raw(duong_dan):
    """### nXX rồi ba dòng decision, flag_reasons, post (post có thể nhiều dòng)."""
    khoi = OrderedDict()
    cur, truong = None, None
    for dong in open(duong_dan, encoding="utf-8").read().splitlines():
        m = re.match(r"^###\s*(\S+)", dong)
        if m:
            cur = m.group(1)
            khoi[cur] = {"decision": "", "flag_reasons": "", "post": ""}
            truong = None
            continue
        if cur is None:
            continue
        m = re.match(r"^(decision|flag_reasons|post)\s*:\s?(.*)$", dong)
        if m:
            truong = m.group(1)
            khoi[cur][truong] = m.group(2).strip()
        elif truong == "post" and dong.strip():
            khoi[cur]["post"] += " " + dong.strip()
    return khoi


def ghi(duong_dan, dong):
    with open(duong_dan, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COT, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(dong)


def lenh_build(a):
    _, gt_dong = doc_csv(DATASET)
    gt = {r["id"].strip(): r for r in gt_dong}
    anh_xa = json.load(open(a.map, encoding="utf-8"))
    raw = doc_raw(a.raw)
    judge = doc_judge(a.judge)
    dong = []
    for nid, mid in sorted(anh_xa.items(), key=lambda x: x[1]):
        r = raw.get(nid, {"decision": "", "flag_reasons": "", "post": ""})
        kq = cham_dong(gt[mid], r["decision"], r["flag_reasons"], r["post"])
        kq = them_case_pass(gt[mid], kq, judge.get(mid))
        dong.append({"id": mid, "decision": r["decision"], "flag_reasons": r["flag_reasons"], "post": r["post"], **kq})
    ghi(a.out, dong)
    print(f"Đã ghi {len(dong)} ca vào {a.out}")
    thieu = [n for n in anh_xa if n not in raw]
    if thieu:
        print("! app không trả lời các id:", ", ".join(thieu))


def lenh_judge_in(a):
    _, gt_dong = doc_csv(DATASET)
    gt = {r["id"].strip(): r for r in gt_dong}
    _, out = doc_csv(a.file)
    n = 0
    for r in out:
        g = gt.get(r["id"].strip())
        if g and g["intent"] == "write" and nfc_lower(r["decision"]).strip() == "write" and r["post"].strip():
            f = tach_input(g["input"])
            print(f"{r['id']} | page: {f.get('page', '')} | input: {g['input']} | post: {r['post']}")
            n += 1
    print(f"# {n} dòng", file=sys.stderr)


def lenh_cham(a):
    _, gt_dong = doc_csv(DATASET)
    gt = {r["id"].strip(): r for r in gt_dong}
    cot, out = doc_csv(a.file)
    judge = doc_judge(a.judge)
    cu = {r["id"].strip(): r for r in out}
    dong = []
    for mid, g in gt.items():
        r = cu.get(mid)
        if not r:
            continue
        j = judge.get(mid)
        if j is None and (r.get("judge_score") or "").strip() != "":
            j = int(r["judge_score"])
        kq = them_case_pass(g, cham_dong(g, r["decision"], r["flag_reasons"], r["post"]), j)
        dong.append({"id": mid, "decision": r["decision"], "flag_reasons": r["flag_reasons"], "post": r["post"], **kq})
    if a.ghi:
        ghi(a.file, dong)
    tom_tat(gt, dong, a.file)


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "0/0"


def tom_tat(gt, dong, ten):
    n = len(dong)
    print(f"Chấm {ten}: {n}/{len(gt)} ca có trong dataset")
    c1 = sum(1 for r in dong if r["ok_decision"] == 1)
    flag = [r for r in dong if gt[r["id"]]["intent"] == "flag"]
    write = [r for r in dong if gt[r["id"]]["intent"] == "write"]
    c2 = sum(1 for r in flag if r["ok_flag_field"] == 1)
    c3 = [r for r in write if r["c3_score"] != ""]
    c3_2 = sum(1 for r in c3 if r["c3_score"] == 2)
    c5 = sum(1 for r in dong if r["ok_format"] == 1)
    print("\nTheo tiêu chí")
    print(f"  C1 quyết định đúng            {pct(c1, n)}")
    print(f"  C2 lý do đúng trường (flag)   {pct(c2, len(flag))}")
    print(f"  C3 bài đúng dữ kiện = 2       {pct(c3_2, len(write))}  (có bài để chấm: {len(c3)}/{len(write)})")
    print(f"  C5 đúng định dạng             {pct(c5, n)}")
    js = [r["judge_score"] for r in write if r["judge_score"] != "" and r["decision"].strip().lower() == "write"]
    if js:
        pd = {k: js.count(k) for k in (0, 1, 2)}
        print(f"  C4 Judge trung bình           {sum(js) / len(js):.2f} trên {len(js)} bài; phân bố 0/1/2 = {pd[0]}/{pd[1]}/{pd[2]}")
    else:
        print("  C4 Judge                      chưa có điểm")

    print("\nLỗi nghiêm trọng")
    crit = [r for r in dong if r["critical"] == 1]
    for r in crit:
        print(f"  {r['id']} ({gt[r['id']]['category']}): {r['critical_type']}")
    print(f"  Tổng: {len(crit)} ca")

    print("\nTheo nhóm (ca đạt / số ca)")
    nhom = OrderedDict()
    for r in dong:
        nhom.setdefault(gt[r["id"]]["category"], []).append(r)
    for k, rs in nhom.items():
        dat = sum(1 for r in rs if r["case_pass"] == 1)
        cho = sum(1 for r in rs if r["case_pass"] == "")
        print(f"  {k:<16} {pct(dat, len(rs))}" + (f"  (+{cho} chờ Judge)" if cho else ""))

    dat = sum(1 for r in dong if r["case_pass"] == 1)
    cho = sum(1 for r in dong if r["case_pass"] == "")
    print(f"\nSo với quality bar (3-rubric.md)")
    print(f"  Q1 ca đạt ≥ 24/28           {dat}/{n}" + (f"  (còn {cho} ca chờ Judge)" if cho else "") + ("  ĐẠT" if dat >= 24 else "  chưa"))
    print(f"  Q2 lỗi nghiêm trọng = 0      {len(crit)}" + ("  ĐẠT" if not crit else "  chưa"))
    print(f"  Q3 quyết định đúng ≥ 26/28   {c1}/{n}" + ("  ĐẠT" if c1 >= 26 else "  chưa"))
    if js:
        tb = sum(js) / len(js)
        print(f"  Q4 Judge trung bình ≥ 1,5    {tb:.2f}" + ("  ĐẠT" if tb >= 1.5 else "  chưa"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="lenh", required=True)
    b = sp.add_parser("build")
    b.add_argument("--raw", required=True)
    b.add_argument("--map", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--judge")
    j = sp.add_parser("judge-in")
    j.add_argument("file")
    c = sp.add_parser("cham")
    c.add_argument("file")
    c.add_argument("--judge")
    c.add_argument("--ghi", action="store_true", help="ghi lại điểm vào file")
    a = ap.parse_args()
    {"build": lenh_build, "judge-in": lenh_judge_in, "cham": lenh_cham}[a.lenh](a)


if __name__ == "__main__":
    main()
