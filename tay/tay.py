# -*- coding: utf-8 -*-
"""
TAY - tiến trình duy nhất chạy trên máy ở Lào Cai, cánh tay của Claude (Bạn chốt 30/9/2026, Giai đoạn 1).

Thay cho: GitHub runner (phải đăng ký, hay rớt), Task Scheduler 18h, lượt online (cổng chặn máy chủ nước
ngoài) và 5 workflow chạy trên máy. TAY tự kéo việc từ GitHub, không có gì để "already configured".

Vòng lặp mỗi CHU_KY phút:
  1. tự cập nhật: tay.py và bot-data360x.py trên main đổi thì tải về rồi khởi động lại chính mình
  2. việc theo lịch (giờ Việt Nam, tính trên máy). Cổng mặc định egov1.laocai.gov.vn từ 29/10/2026
     (Data360X nếu config.json "he_thong": "data360x"):
       - giữ phiên mỗi giờ 07-17h thứ Hai-Bảy (Chrome thu nhỏ ~20 giây)
       - SÁNG SỚM 05:50 thứ Hai-Sáu (Bạn yêu cầu 29/10/2026: "7h30 có bản tin, máy chạy trong đêm"): việc chờ xử lý
         (Văn bản đến Chưa/Chờ/Đang xử lý -> toàn văn vào theo-doi/viec-cho-xu-ly/<ngày>/, thay vOffice) rồi quét 7 ngày;
         Routine Claude 07:03 đọc và ra bản tin trước 07:30. Máy phải bật qua đêm (TAY chạy ẩn).
       - quét 30 ngày thứ Tư từ 11:30, hoặc bất cứ lúc nào trong giờ làm việc nếu đã quá 7 ngày chưa quét
       - quét 7 ngày mỗi chiều thứ Hai-Sáu từ 16:30 -> Routine Claude 21:07 nâng cấp plugin
       - mỗi đêm 22:15 -> 05:30 (cả cuối tuần): bê văn bản cũ trên egov1 vào kho (bot --lay-lui, 30/10/2026)
       - 0.5.5 (Bạn chốt 05/12/2026): thêm ban ngày thứ Bảy, Chủ nhật 07:30 -> 21:30; hai máy cùng bật thì máy thứ hai
         nhận khóa "lay-lui-2" và mỗi máy bê một nửa hàng; lượt bê không nhường cho yêu cầu "lay" TỰ ĐỘNG (bù văn bản đi,
         bù giấy phép - chính lượt bê cũng lấy các văn bản đó), vẫn nhường yêu cầu Bạn/Claude gửi; thứ tự lấy theo danh
         sách ưu tiên uu-tien-lay.json (nhánh chi-muc kho riêng tư) rồi lĩnh vực, giấy mời / nhân sự / thi đua sau cùng
  3. hàng đợi yêu cầu: kho riêng tư vlncn-laocai, thư mục yeu-cau/*.json, trang_thai "cho" -> nhận (ghi
     "dang" bằng sha cũ, hai máy không tranh nhau) -> làm -> đẩy kết quả -> ghi "xong"/"loi"
  4. nhịp tim trang-thai/tay.json (nhiều nhất mỗi giờ một lần, và ngay sau mỗi việc)

Tệp yêu cầu (Claude hoặc workflow yeu-cau.yml ghi):
  {"loai": "lay",  "yeu_cau": "5511/SCT-CN; tiêu chí lựa chọn chủ đầu tư", "ngay": 60, "luu": "theo-doi/yeu-cau/<ten>"}
  {"loai": "tim",  "ho_so": "<thư mục trong du-thao/>"}          # tìm văn bản viện dẫn của dự thảo
  {"loai": "quet", "ngay": 30}
  {"loai": "viec", "ngay": 30}                                     # việc chờ xử lý trên egov1
  {"loai": "khao-sat"}                                             # ghi cấu trúc egov1 lên theo-doi/egov/soi/
  {"loai": "day-tep-goc", "phut": 30}                              # đẩy bù tệp gốc trên máy lên kho tệp gốc riêng tư
  {"loai": "lay-lui", "tu_ngay": "01/01/2025"}                     # bê văn bản cũ (mặc định chạy mỗi đêm 22:15-05:30)
  {"loai": "giu-phien"}
  {"loai": "lich-lanh-dao"}                                        # tải Lịch Lãnh đạo Sở (tự chạy 06:20 thứ Hai–Sáu)
  {"loai": "nhat-ky", "ly_do": "..."}                              # đẩy đuôi nhật ký lên theo-doi/tay/nhat-ky/ (09/11/2026)
  {"loai": "ket-thuc-nv", "viec": [{"id": "<workId>", "so": "<số ký hiệu>"}], "y_kien": "..."}  # Bạn cho phép 05/11/2026
  {"loai": "phoi-hop", "toi_da": 3, "chup_anh": 3}                 # ô Phối hợp: tải rồi bấm Hoàn thành phối hợp (11/11/2026)
  {"loai": "phoi-hop", "bat_lich": true}                           # Bạn duyệt lượt thử -> làm hết, bật lịch hằng sáng
  {"loai": "phoi-hop", "chi_bam": ["<id hoặc số ký hiệu>"]}        # 19/11/2026: CHỈ bấm việc trong danh sách; không có thì chỉ tải
  {"loai": "man-hinh", "tren_may": "<tên máy>", "buoc": [{"lam": "chup"}, {"lam": "bam", "x": 640, "y": 300}],
   "het_han": "2026-11-22T10:45:00+07:00", "cho_ranh": 20}         # 22/11/2026: điều khiển màn hình (man_hinh.py), xem lam_man_hinh
Hàng đợi có CHUÔNG (0.5.1): giữa hai vòng 10 phút, cứ NGHE_GIAY giây hỏi GitHub thư mục yeu-cau/ có đổi không (ETag, 304 không tính
giới hạn gọi API); đổi thì làm vòng mới ngay -> Claude trên web gửi việc khoảng 20 giây sau là TAY nhận.
Kết quả về đúng thư mục "luu" trong kho riêng tư (README.md + .md/.pdf), tệp yêu cầu được cập nhật
trang_thai, may, luc, tom_tat.

Chạy: python tay.py                  vòng lặp vô hạn (Task Scheduler gọi qua tay-an.vbs, cửa sổ ẩn)
      python tay.py --mot-lan         một vòng rồi thoát (chạy tay để thử)
      python tay.py --chay-thu        không cần token, không ghi GitHub, không mở Chrome: kiểm tra
                                      nạp được bot, lịch, phân tích yêu cầu mẫu (máy ảo Windows dùng)
Nguyên tắc giữ nguyên: không tự đăng nhập, không giải captcha; kho công khai không chứa hồ sơ nội bộ;
không bịa số/ngày/tên (phần đọc hiểu là của Claude, TAY chỉ chép).
"""

import argparse
import base64
import hashlib
import importlib.util
import json
import re
import os
import socket
import subprocess
import sys
import time
import traceback
from datetime import date, datetime, timedelta
from pathlib import Path

# Console Windows mặc định cp1252 không in được tiếng Việt (máy ảo Windows 29/9/2026 bắt được);
# pythonw không có console (stdout = None) thì bỏ qua.
for _luong in (sys.stdout, sys.stderr):
    try:
        _luong.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CHU_KY_PHUT = 10
PHIEN_BAN = "0.5.10 (06/12/2026)"
OWNER = "Trangsct"
KHO_MA = "ccn-laocai"          # công khai: tay.py, bot-data360x.py
KHO_VIEC = "vlncn-laocai"      # riêng tư: yeu-cau/, theo-doi/, trang-thai/
TEP_MA = {"tay.py": "tay/tay.py", "bot-data360x.py": "scripts/bot-data360x.py",
          "man_hinh.py": "tay/man_hinh.py", "man_hinh_mcp.py": "tay/man_hinh_mcp.py"}
TEP_CANH_TAY = ("man_hinh.py", "man_hinh_mcp.py")     # nằm cạnh tay.py (trên máy: bot/, trong kho: tay/)
TEP_KHOI_DONG_LAI = ("tay.py", "bot-data360x.py", "man_hinh.py")
GIU_LOG_NGAY = 14
QUET_QUA_HAN_NGAY = 7


def goc_du_an() -> Path:
    r"""Thư mục du-an ĐÃ CÓ sẵn trên ổ D/E/F/G, không thì C:\du-an (cùng quy ước với bot)."""
    goc = Path(r"C:\du-an")
    for o in "DEFG":
        if Path(f"{o}:\\du-an").is_dir():
            goc = Path(f"{o}:\\du-an")
    return goc


ROOT = Path(os.environ.get("TAY_ROOT") or goc_du_an())
BOT_DIR = ROOT / "bot"
BOT_HOME = Path(os.environ.get("BOT_HOME") or (ROOT / "bot-profile"))
LOG_DIR = BOT_HOME / "logs"
TRANG_THAI = BOT_HOME / "tay-trang-thai.json"      # lần giữ phiên / quét / nhịp tim gần nhất (trên máy)
KHOA = BOT_HOME / "tay.lock"
os.environ.setdefault("BOT_HOME", str(BOT_HOME))

_log_f = None


def log(*a):
    global _log_f
    s = datetime.now().strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    try:
        if _log_f is None or getattr(_log_f, "ngay", None) != date.today():
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            _log_f = open(LOG_DIR / f"tay-{date.today().isoformat()}.log", "a", encoding="utf-8")
            _log_f.ngay = date.today()
        _log_f.write(s + "\n")
        _log_f.flush()
    except Exception:
        pass


def don_log():
    """Giữ log 14 ngày (tay-*.log và *.log của bot) để không tốn dung lượng máy."""
    han = date.today() - timedelta(days=GIU_LOG_NGAY)
    for f in LOG_DIR.glob("*.log"):
        try:
            ngay = date.fromisoformat(f.stem.replace("tay-", "")[-10:])
            if ngay < han:
                f.unlink()
        except Exception:
            pass


# ---------------------------------------------------------------- nạp bot làm thư viện
def nap_bot():
    """bot-data360x.py có dấu gạch ngang nên nạp bằng importlib; mọi hàm vào Data360X dùng lại từ đó."""
    duong = BOT_DIR / "bot-data360x.py"
    if not duong.exists():
        duong = Path(__file__).resolve().parent.parent / "scripts" / "bot-data360x.py"   # chạy trong kho mã
    spec = importlib.util.spec_from_file_location("botd", duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- trạng thái trên máy
def doc_trang_thai() -> dict:
    try:
        return json.loads(TRANG_THAI.read_text(encoding="utf-8"))
    except Exception:
        return {}


def ghi_trang_thai(**kv):
    d = doc_trang_thai()
    d.update(kv)
    TRANG_THAI.parent.mkdir(parents=True, exist_ok=True)
    TRANG_THAI.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return d


# ---------------------------------------------------------------- hai máy chạy song song (0.4.22, Bạn chốt 15/11/2026)
# Sổ chung trang-thai/tay-lich.json ở kho việc: "moc" = mốc đã làm việc theo lịch (máy nào làm cũng ghi), "dang" = máy đang làm.
# Máy bật sau đọc mốc của máy kia nên không làm lại; hai máy cùng tới giờ thì máy ghi được trước (sha) nhận việc.
# GitHub không tới được thì làm như một máy (thà trùng còn hơn bỏ việc).
# Vụ đêm 15/11/2026: một yêu cầu phối hợp "chạy hết" 96 việc giữ máy 7,5 giờ (23:16 -> 06:53), mọi việc khác trong hàng đợi và
# việc theo lịch sáng phải chờ. Từ 0.4.24 mỗi lượt tối đa 20 việc; phần còn lại lượt sáng hôm sau làm tiếp.
PHOI_HOP_MOI_LUOT = 20
LICH_CHUNG = "trang-thai/tay-lich.json"
MOC_CHUNG = ("viec_luc", "viec_toi_luc", "quet_luc", "quet30_luc", "lich_ldao_luc", "phoi_hop_luc", "lay_lui_luc",
             "lay_lui_ngay_luc")
# việc khác: 3 giờ; quá hạn coi như máy kia chết giữa chừng, máy này nhận lại. Bê văn bản cũ: 15 giờ (lượt ban ngày cuối tuần 14 giờ)
GIU_CHO_GIO = {"lay-lui": 15, "lay-lui-2": 15}
# 0.5.5: yêu cầu "lay" do máy tự sinh (bù văn bản đi, bù giấy phép) - lượt bê văn bản cũ không nhường cho chúng
YEU_CAU_TU_DONG = ("-van-ban-di.json", "-bu-gp.json")


def phan_lay_lui(so: dict, may: str, khoa: str, bay_gio: datetime) -> tuple:
    """Thuần túy: (số máy, thứ tự máy này) khi bê văn bản cũ. Máy giữ khóa kia còn sống thì chia đôi hàng."""
    kia = "lay-lui-2" if khoa == "lay-lui" else "lay-lui"
    if not duoc_nhan(so, may, kia, bay_gio):
        return (2, 0 if khoa == "lay-lui" else 1)
    return (1, 0)


def gop_moc(may_nay: dict, chung: dict) -> dict:
    """Thuần túy: mốc chung mới hơn thì lấy về máy. Trả các khóa cần ghi vào trạng thái máy."""
    doi = {}
    for k in MOC_CHUNG:
        c = chung.get(k) or ""
        if c and c > (may_nay.get(k) or ""):
            doi[k] = c
    if "phoi_hop_tu_dong" in chung and bool(chung["phoi_hop_tu_dong"]) != bool(may_nay.get("phoi_hop_tu_dong")):
        doi["phoi_hop_tu_dong"] = bool(chung["phoi_hop_tu_dong"])
    return doi


def duoc_nhan(so: dict, may: str, loai: str, bay_gio: datetime) -> bool:
    """Thuần túy: máy này có được nhận việc theo lịch `loai` không (máy khác đang giữ và còn hạn thì không)."""
    d = (so.get("dang") or {}).get(loai)
    if not d or d.get("may") == may:
        return True
    try:
        tuoi = (bay_gio - datetime.fromisoformat(d["luc"])).total_seconds() / 3600
    except Exception:
        return True
    return tuoi >= GIU_CHO_GIO.get(loai, 3) or tuoi < -1


def _doc_lich_chung(gh):
    raw, sha = gh.doc(KHO_VIEC, LICH_CHUNG)
    try:
        so = json.loads(raw) if raw else {}
    except Exception:
        so = {}
    return (so if isinstance(so, dict) else {}), sha


def dong_bo_lich(gh):
    """Đầu mỗi vòng: lấy mốc chung về máy."""
    try:
        so, _ = _doc_lich_chung(gh)
        doi = gop_moc(doc_trang_thai(), so.get("moc") or {})
        if doi:
            ghi_trang_thai(**doi)
            log("Lịch chung: lấy mốc của máy khác", doi)
    except Exception as e:
        log("Không đọc được lịch chung (làm như một máy):", repr(e)[:150])


def nhan_lich(gh, may: str, loai: str) -> bool:
    try:
        so, sha = _doc_lich_chung(gh)
    except Exception as e:
        log("Không đọc được lịch chung, vẫn làm:", repr(e)[:150])
        return True
    bay_gio = datetime.now()
    if not duoc_nhan(so, may, loai, bay_gio):
        log(f"Theo lịch: {loai} - máy {so['dang'][loai].get('may')} đang làm, bỏ qua vòng này.")
        return False
    so.setdefault("dang", {})[loai] = {"may": may, "luc": bay_gio.isoformat(timespec="minutes")}
    try:
        gh.ghi(KHO_VIEC, LICH_CHUNG, json.dumps(so, ensure_ascii=False, indent=2).encode(),
               f"tay {may}: nhan lich {loai}", sha)
    except Exception as e:
        log(f"Theo lịch: {loai} - không ghi được sổ chung (máy khác vừa nhận?), bỏ qua vòng này:", repr(e)[:150])
        return False
    return True


def tra_lich(gh, may: str, loai=None, ghi_de=()):
    """Sau việc: ghi mốc của máy này lên sổ chung, bỏ dấu đang làm. Thử 3 lần khi máy kia ghi chen.
    ghi_de: các mốc máy vừa làm được quyết (kể cả lùi về "": lượt bê văn bản cũ còn làm tiếp)."""
    for _ in range(3):
        try:
            so, sha = _doc_lich_chung(gh)
            tt = doc_trang_thai()
            moc = dict(so.get("moc") or {})
            for k in MOC_CHUNG:
                v = tt.get(k) or ""
                if k in ghi_de:
                    moc[k] = v                                  # máy vừa làm quyết: "" = đêm nay còn làm tiếp
                elif v > (moc.get(k) or ""):
                    moc[k] = v
            if "phoi_hop_tu_dong" in tt:
                moc["phoi_hop_tu_dong"] = bool(tt["phoi_hop_tu_dong"])
            dang = dict(so.get("dang") or {})
            if loai and (dang.get(loai) or {}).get("may") == may:
                dang.pop(loai)
            moi = {"moc": moc, "dang": dang}
            if moi == {"moc": so.get("moc") or {}, "dang": so.get("dang") or {}}:
                return
            gh.ghi(KHO_VIEC, LICH_CHUNG, json.dumps(moi, ensure_ascii=False, indent=2).encode(),
                   f"tay {may}: xong lich {loai or 'hang doi'}", sha)
            return
        except Exception as e:
            log("Không ghi được lịch chung:", repr(e)[:150])
            time.sleep(3)


def sha_git(duong: Path) -> str:
    """SHA blob kiểu git của một tệp, để so với trường sha của GitHub Contents API mà không cần tải."""
    b = duong.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


# ---------------------------------------------------------------- lịch
def viec_theo_lich(bay_gio: datetime, tt: dict) -> list:
    """Quyết định thuần túy (không mở gì) để thử được trên máy ảo: trả về danh sách việc cần làm lúc này."""
    ra = []
    hom_nay = bay_gio.strftime("%Y-%m-%d")
    gio_phut = (bay_gio.hour, bay_gio.minute)
    ngay_lam = bay_gio.weekday() <= 4                                  # thứ Hai (0) .. thứ Sáu (4)
    gio_lam = bay_gio.weekday() <= 5 and 7 <= bay_gio.hour <= 17       # giữ phiên, quét bù: cả thứ Bảy
    quet = tt.get("quet_luc")
    quet30 = tt.get("quet30_luc")
    if gio_lam:
        gp = tt.get("giu_phien_luc")
        if not gp or gp[:13] != bay_gio.strftime("%Y-%m-%dT%H"):      # mỗi giờ một lần
            ra.append(("giu-phien", {}))
    # sáng sớm: việc chờ xử lý rồi quét 7 ngày, cho bản tin 07:30 (máy bật qua đêm)
    if ngay_lam and gio_phut >= (5, 50) and (tt.get("viec_luc") or "")[:10] != hom_nay:
        ra.append(("viec", {"ngay": 30}))
    # chiều tối: việc chờ xử lý lượt 2 cho bản tin 19:00 (Bạn chốt 06/11/2026: bản tin 7h30 sáng và 19h tối)
    if ngay_lam and gio_phut >= (18, 15) and (tt.get("viec_toi_luc") or "")[:10] != hom_nay:
        ra.append(("viec", {"ngay": 30, "buoi": "toi"}))
    # sau lượt việc sáng: ô Phối hợp (hợp đồng vlncn-laocai/theo-doi/egov/phoi-hop/README.md). Chỉ chạy theo lịch khi Bạn
    # đã duyệt lượt thử 3 việc (yêu cầu "phoi-hop" có "bat_lich": true ghi phoi_hop_tu_dong) - Bạn chốt 11/11/2026.
    if (ngay_lam and tt.get("phoi_hop_tu_dong") and gio_phut >= (6, 0) and gio_phut < (8, 30)
            and (tt.get("viec_luc") or "")[:10] == hom_nay and (tt.get("phoi_hop_luc") or "")[:10] != hom_nay):
        ra.append(("phoi-hop", {}))
    # 06:20: Lịch Lãnh đạo Sở (hợp đồng vlncn-laocai/theo-doi/lich-lanh-dao/README.md, Bạn yêu cầu 09/11/2026)
    if ngay_lam and gio_phut >= (6, 20) and (tt.get("lich_ldao_luc") or "")[:10] != hom_nay:
        ra.append(("lich-lanh-dao", {}))
    if ngay_lam and gio_phut >= (5, 50) and (not quet or quet[:10] != hom_nay):
        ra.append(("quet", {"ngay": 7}))
    if gio_lam:
        qua_han = (not quet) or (bay_gio - datetime.fromisoformat(quet)).days >= QUET_QUA_HAN_NGAY
        thu_tu = bay_gio.weekday() == 2 and gio_phut >= (11, 30) and (not quet30 or quet30[:10] != hom_nay)
        if (thu_tu or qua_han) and not any(l == "quet" for l, _ in ra):
            ra.append(("quet", {"ngay": 30}))
        elif ngay_lam and gio_phut >= (16, 30) and quet and quet[:10] == hom_nay and int(quet[11:13]) < 12:
            ra.append(("quet", {"ngay": 7}))                            # lượt chiều, sau lượt sáng
    # đêm 22:15 -> 05:30, mọi ngày: bê văn bản cũ trên egov1 vào kho (Bạn yêu cầu 30/10/2026), mỗi đêm một lượt
    if gio_phut >= (22, 15) or gio_phut < LAY_LUI_DUNG:
        if (tt.get("lay_lui_luc") or "")[:10] != dem_cua(bay_gio):
            ra.append(("lay-lui", {}))
    # 0.5.5: ban ngày thứ Bảy, Chủ nhật 07:30 -> 21:30 cũng bê (Bạn chốt 05/12/2026: lấy nhanh hơn)
    elif bay_gio.weekday() >= 5 and LAY_LUI_NGAY_TU <= gio_phut < LAY_LUI_NGAY_DUNG:
        if (tt.get("lay_lui_ngay_luc") or "")[:10] != hom_nay:
            ra.append(("lay-lui", {"ban_ngay": True}))
    return ra


LAY_LUI_DUNG = (5, 30)        # lượt bê văn bản cũ dừng trước lượt việc 05:50
LAY_LUI_NGAY_TU, LAY_LUI_NGAY_DUNG = (7, 30), (21, 30)     # lượt ban ngày thứ Bảy, Chủ nhật (0.5.5)


def dem_cua(bay_gio: datetime) -> str:
    """Đêm 30/10 tính từ 22:15 ngày 30 tới 05:30 ngày 31 -> '2026-10-30'."""
    return (bay_gio - timedelta(hours=6)).strftime("%Y-%m-%d")


def gio_con_lai_dem(bay_gio: datetime) -> float:
    """Số giờ từ bây giờ tới 05:30 sáng kế tiếp."""
    dung = bay_gio.replace(hour=LAY_LUI_DUNG[0], minute=LAY_LUI_DUNG[1], second=0, microsecond=0)
    if dung <= bay_gio:
        dung += timedelta(days=1)
    return (dung - bay_gio).total_seconds() / 3600


def gio_con_lai_ngay(bay_gio: datetime) -> float:
    """Số giờ từ bây giờ tới 21:30 hôm nay (lượt ban ngày cuối tuần)."""
    dung = bay_gio.replace(hour=LAY_LUI_NGAY_DUNG[0], minute=LAY_LUI_NGAY_DUNG[1], second=0, microsecond=0)
    return max(0.0, (dung - bay_gio).total_seconds() / 3600)


# ---------------------------------------------------------------- GitHub
def _q(duong: str) -> str:
    """Mã hóa đường dẫn cho Contents API (tên tệp có dấu cách, tiếng Việt — vụ Lịch Lãnh đạo 09/11/2026: InvalidURL)."""
    from urllib.parse import quote
    return quote(duong, safe="/%")


class GitHub:
    def __init__(self, botd, token):
        self.b, self.token = botd, token

    def api(self, method, url, body=None):
        return self.b.gh(method, url, body, token=self.token)

    def liet_ke(self, repo, duong):
        r = self.api("GET", f"https://api.github.com/repos/{OWNER}/{repo}/contents/{duong}?ref=main")
        return r if isinstance(r, list) else []

    def doc(self, repo, duong):
        return self.b.gh_doc(repo, _q(duong), self.token)

    def ghi(self, repo, duong, noi_dung: bytes, msg, sha=None):
        return self.b.gh_ghi(repo, _q(duong), noi_dung, msg, self.token, sha)

    def day_thu_muc(self, repo, thu_muc_may: Path, duong_kho: str, msg):
        """Đẩy mọi tệp trong một thư mục trên máy lên kho (từng tệp, không cần git clone)."""
        so = 0
        for f in sorted(thu_muc_may.rglob("*")):
            if not f.is_file():
                continue
            rel = f.relative_to(thu_muc_may).as_posix()
            duong = f"{duong_kho.rstrip('/')}/{rel}"
            _, sha = self.doc(repo, duong)
            self.ghi(repo, duong, f.read_bytes(), msg, sha)
            so += 1
        return so


# ---------------------------------------------------------------- tự cập nhật
def tu_cap_nhat(gh: GitHub) -> bool:
    """Tệp mã trên main khác tệp trên máy thì tải về; trả True nếu tay.py, bot-data360x.py, man_hinh.py đổi (khởi động lại)."""
    doi_tay = False
    for ten, duong_kho in TEP_MA.items():
        try:
            r = gh.api("GET", f"https://api.github.com/repos/{OWNER}/{KHO_MA}/contents/{duong_kho}?ref=main")
            if not r:
                continue
            dich = (Path(__file__).resolve() if ten == "tay.py"
                    else Path(__file__).resolve().parent / ten if ten in TEP_CANH_TAY else BOT_DIR / ten)
            if dich.exists() and sha_git(dich) == r["sha"]:
                continue
            noi_dung = base64.b64decode(r["content"])
            dich.parent.mkdir(parents=True, exist_ok=True)
            dich.write_bytes(noi_dung)
            log(f"Đã cập nhật {ten} từ main ({r['sha'][:7]})")
            # bot-data360x.py đã nạp sẵn trong bộ nhớ (nap_bot) nên đổi tệp cũng phải khởi động lại mới có hiệu lực
            # (vụ 05/11/2026: bot mới đọc danh sách Phụ trách đã tải về nhưng lượt việc 11:29 vẫn chạy bản cũ).
            doi_tay = doi_tay or ten in TEP_KHOI_DONG_LAI
        except Exception as e:
            log(f"Không kiểm tra được bản mới của {ten}:", repr(e))
    return doi_tay


# ---------------------------------------------------------------- làm việc
def lam_viec(botd, gh: GitHub, loai: str, yc: dict, chay_thu=False) -> str:
    """Thực hiện một việc, trả về tóm tắt một dòng. Lỗi thì ném ra để nơi gọi ghi 'loi'."""
    if chay_thu:
        return f"chạy thử: bỏ qua {loai}"
    if loai == "giu-phien":
        ma = botd.giu_phien()
        ghi_trang_thai(giu_phien_luc=datetime.now().isoformat(timespec="minutes"), giu_phien_ma=ma)
        return "giữ phiên OK" if ma == 0 else "phiên đã hết hạn, cần đăng nhập lại (dang-nhap-lan-dau.bat)"
    if loai == "quet":
        ma = botd.chay_chinh(so_ngay=int(yc.get("ngay") or 30))
        if ma == 0:
            luc = datetime.now().isoformat(timespec="minutes")
            ghi_trang_thai(quet_luc=luc, **({"quet30_luc": luc} if int(yc.get("ngay") or 30) >= 30 else {}))
        return f"quét {yc.get('ngay') or 30} ngày, mã {ma}"
    if loai == "viec":
        if getattr(botd, "HE_THONG", "") != "egov":
            ghi_trang_thai(viec_luc=datetime.now().isoformat(timespec="minutes"),
                           **({"viec_toi_luc": datetime.now().isoformat(timespec="minutes")} if yc.get("buoi") == "toi" else {}))
            return "bỏ qua: việc chờ xử lý chỉ có trên egov1"
        luu_may = BOT_HOME / "ket-qua" / "viec" / date.today().isoformat()
        ma = botd.viec_cho_xu_ly(str(luu_may), so_ngay=int(yc.get("ngay") or 30))
        if ma == 0:
            luc = datetime.now().isoformat(timespec="minutes")
            ghi_trang_thai(viec_luc=luc, **({"viec_toi_luc": luc} if yc.get("buoi") == "toi" else {}))
        return f"việc chờ xử lý egov1: mã {ma}, kết quả ở theo-doi/viec-cho-xu-ly/{date.today().isoformat()}/"
    if loai == "khao-sat":
        return f"khảo sát egov1: mã {botd.khao_sat()}, kết quả ở theo-doi/egov/soi/"
    if loai == "lay-lui":
        bay_gio = datetime.now()
        theo_lich = "loai" not in yc                            # yêu cầu trong hàng đợi (ban ngày) không tính lượt đêm
        ban_ngay = bool(yc.get("ban_ngay"))
        moc = "lay_lui_ngay_luc" if ban_ngay else "lay_lui_luc"
        if theo_lich:                                           # mỗi đêm (mỗi ngày cuối tuần) một lượt, lỗi cũng không thử lại
            ghi_trang_thai(**{moc: bay_gio.strftime("%Y-%m-%d") if ban_ngay else dem_cua(bay_gio)})
        gio = min(gio_con_lai_ngay(bay_gio) if ban_ngay else gio_con_lai_dem(bay_gio), float(yc.get("gio") or 24))
        if theo_lich and gio < 0.5:                             # lệnh trong hàng đợi: chạy đúng số giờ đã ghi
            return "bê văn bản cũ: còn dưới 30 phút trước giờ dừng, để lượt sau"
        khoa = yc.get("khoa_lich") or "lay-lui"
        phan = {"luc": 0.0, "gia_tri": tuple(yc.get("phan") or (1, 0))}

        def phan_hien_tai():
            """Hai máy cùng bê: mỗi 10 phút xem máy kia còn giữ khóa không, để chia đôi hay làm cả hàng."""
            if gh is None or not theo_lich or time.time() - phan["luc"] < CHU_KY_PHUT * 60:
                return phan["gia_tri"]
            phan["luc"] = time.time()
            try:
                so, _ = _doc_lich_chung(gh)
                phan["gia_tri"] = phan_lay_lui(so, socket.gethostname(), khoa, datetime.now())
            except Exception as e:
                log("Không đọc được lịch chung để chia hàng:", repr(e)[:120])
            return phan["gia_tri"]
        tu = botd.parse_ngay(yc.get("tu_ngay") or "")
        nhuong = {"luc": time.time(), "co": False}

        def moi_vong():
            """Làm mới khóa; cứ 10 phút xem hàng đợi: có yêu cầu "cho" thì dừng lượt đêm để làm yêu cầu trước."""
            if KHOA.exists():
                KHOA.touch()
            if gh is None or time.time() - nhuong["luc"] < CHU_KY_PHUT * 60:
                return False
            nhuong["luc"] = time.time()
            nhuong["co"] = co_yeu_cau_cho(gh, bo_tu_dong=True)
            return nhuong["co"]

        ma = botd.lay_lui(tu, so_gio=gio, moi_vong=moi_vong, phan=phan_hien_tai)
        day_nhat_ky(gh, f"sau lượt bê văn bản cũ (mã {ma})")
        if nhuong["co"]:
            xu_ly_hang_doi(botd, gh, socket.gethostname())
            if theo_lich:
                ghi_trang_thai(**{moc: ""})                    # vòng sau (10 phút) làm tiếp lượt đêm
            return f"bê văn bản cũ: tạm dừng để làm yêu cầu trong hàng đợi (mã {ma}), vòng sau làm tiếp"
        return f"bê văn bản cũ egov1: mã {ma} (tối đa {gio:.1f} giờ), nhật ký trên máy {BOT_HOME / 'lay-lui.json'}"
    if loai == "day-tep-goc":                                  # 0.5.4: đẩy bù tệp gốc trên máy lên kho tệp gốc riêng tư
        so = botd.day_tep_goc(so_phut=int(yc.get("phut") or 30), toi_da=int(yc.get("toi_da") or 600))
        return "chưa có kho tệp gốc dùng được" if so < 0 else f"đã đẩy {so} tệp gốc lên kho tệp gốc"
    if loai == "lich-lanh-dao":
        ghi_trang_thai(lich_ldao_luc=datetime.now().isoformat(timespec="minutes"))
        return tai_lich_lanh_dao(gh, botd)
    if loai == "nhat-ky":
        return "đẩy nhật ký: " + day_nhat_ky(gh, yc.get("ly_do") or "theo yêu cầu", int(yc.get("dong") or 400), int(yc.get("ngay") or 2))
    if loai == "phoi-hop-vbdi":
        # Bạn yêu cầu 16/11/2026: Văn bản đi -> ô Phối hợp. Mặc định CHỈ ĐỌC; chỉ bấm khi yêu cầu ghi "bam": true (Bạn đã gật), chỉ dòng đã phát hành, 1 việc/lượt.
        ngay = date.today().isoformat()
        luu_may = BOT_HOME / "ket-qua" / "phoi-hop-vbdi" / (yc.get("ten") or ngay)
        xong, tong = botd.phoi_hop_van_ban_di(str(luu_may), toi_da=int(yc.get("toi_da") or 1), bam=yc.get("bam") is True)
        so = gh.day_thu_muc(KHO_VIEC, luu_may, f"theo-doi/egov/phoi-hop/{ngay}/van-ban-di", f"Việc chờ xử lý egov1 {ngay}: phối hợp văn bản đi {xong}/{tong}")
        return f"phối hợp văn bản đi: bấm hoàn thành {xong}/{tong} dòng, đẩy {so} tệp vào theo-doi/egov/phoi-hop/{ngay}/van-ban-di/"
    if loai == "soi":
        # 16/11/2026: Claude cần tìm hiểu một trang egov1 (chỉ đọc) trước khi viết bộ đọc/bộ xử lý cho trang đó
        ten = yc.get("ten") or datetime.now().strftime("%Y-%m-%d_%H%M")
        luu_may = BOT_HOME / "ket-qua" / "soi" / ten
        ma = botd.soi_trang(yc.get("urls") or [], str(luu_may), mo_dong_dau=bool(yc.get("mo_dong_dau")), bam_menu=bool(yc.get("bam_menu")))
        so = gh.day_thu_muc(KHO_VIEC, luu_may, f"theo-doi/egov/soi/{ten}", f"Khảo sát egov1 theo yêu cầu: {ten}")
        return f"soi trang: mã {ma}, đẩy {so} tệp vào theo-doi/egov/soi/{ten}/"
    if loai == "lay":
        ten = yc.get("ten") or datetime.now().strftime("%Y-%m-%d_%H%M")
        luu_kho = yc.get("luu") or f"theo-doi/yeu-cau/{ten}"
        luu_may = BOT_HOME / "ket-qua" / ten
        ma = botd.lay_theo_yeu_cau(yc.get("yeu_cau", ""), str(luu_may), so_ngay=int(yc.get("ngay") or 60))
        so = gh.day_thu_muc(KHO_VIEC, luu_may, luu_kho, f"Lay van ban theo yeu cau: {ten}")
        return f"lấy văn bản: mã {ma}, đẩy {so} tệp vào {luu_kho}/"
    if loai == "ket-thuc-nv":
        # Bạn cho phép 05/11/2026: bấm "Duyệt và kết thúc nhiệm vụ" cho việc chỉ tổng hợp, lưu (danh sách do Claude ghi)
        ten = yc.get("ten") or datetime.now().strftime("%Y-%m-%d_%H%M")
        luu_kho = yc.get("luu") or f"theo-doi/egov/ket-thuc-nv/{ten}"
        luu_may = BOT_HOME / "ket-qua" / "ket-thuc-nv" / ten
        xong, tong = botd.ket_thuc_nhiem_vu(yc.get("viec") or [], yc.get("y_kien", ""), str(luu_may))
        so = gh.day_thu_muc(KHO_VIEC, luu_may, luu_kho, f"Ket thuc nhiem vu egov1: {ten}")
        return f"duyệt và kết thúc nhiệm vụ: {xong}/{tong}, đẩy {so} tệp vào {luu_kho}/"
    if loai == "phoi-hop":
        # Bạn yêu cầu 11/11/2026: tải toàn văn + đính kèm từng việc ô Phối hợp, đủ rồi mới bấm Hoàn thành phối hợp -> Đồng ý!
        if yc.get("bat_lich"):
            ghi_trang_thai(phoi_hop_tu_dong=True)
        if yc.get("tat_lich"):
            ghi_trang_thai(phoi_hop_tu_dong=False)
        if "loai" not in yc:                                   # lượt theo lịch: mỗi sáng một lần, lỗi cũng không thử lại
            ghi_trang_thai(phoi_hop_luc=datetime.now().isoformat(timespec="minutes"))
        ngay = date.today().isoformat()
        xong, tong = botd.phoi_hop(str(BOT_HOME / "ket-qua" / "phoi-hop" / ngay), toi_da=int(yc.get("toi_da") or PHOI_HOP_MOI_LUOT),
                                   chup_anh=int(yc.get("chup_anh") or 0), bam=yc.get("bam", True) is not False,
                                   chi_bam=yc.get("chi_bam") or [])      # 19/11/2026: chỉ bấm việc trong danh sách duyệt
        return f"phối hợp egov1: bấm hoàn thành {xong}/{tong} việc, kết quả ở theo-doi/egov/phoi-hop/{ngay}/"
    if loai == "man-hinh":
        return lam_man_hinh(gh, yc)
    if loai == "tim":
        ho_so = yc["ho_so"]
        raw, _ = gh.doc(KHO_VIEC, f"du-thao/{ho_so}/trich-dan.json")
        if not raw:
            raise RuntimeError(f"không thấy du-thao/{ho_so}/trich-dan.json")
        d = json.loads(raw)
        can = [{"so_ky_hieu": v["so_ky_hieu"], "ngay": (v.get("ngay") or [""])[0]}
               for v in d.get("vien_dan", d if isinstance(d, list) else [])]
        luu_may = BOT_HOME / "ket-qua" / "tim" / ho_so
        ma = botd.tim_van_ban(can, str(luu_may))
        so = gh.day_thu_muc(KHO_VIEC, luu_may, f"du-thao/{ho_so}/kem-theo",
                            f"Soat du thao: tai van ban vien dan cua {ho_so}")
        return f"tìm văn bản viện dẫn: mã {ma}, đẩy {so} tệp"
    raise RuntimeError(f"không biết loại việc '{loai}'")


# ---------------------------------------------------------------- màn hình (0.5.0, 22/11/2026)
# Bạn yêu cầu 22/11/2026: "viết thêm công cụ điều khiển màn hình" cho TAY. Lõi ở man_hinh.py (cạnh tay.py).
# Chốt an toàn: (1) TẮT cho đến khi Bạn ghi "man_hinh": true vào bot-profile/config.json trên từng máy;
# (2) chỉ làm khi Bạn đã rời chuột, bàn phím "cho_ranh" giây (mặc định 60), không thì để yêu cầu nằm "cho";
# (3) màn khóa thì không làm; (4) Bạn kéo chuột lên góc trên bên trái là dừng khẩn;
# (5) yêu cầu có "tren_may" thì chỉ máy đó nhận (màn hình là của từng máy).
# 0.5.1: Bạn muốn TAY là "cánh tay, con mắt, con chuột, bàn phím" cho cả Claude trên máy và Claude trên web.
# (6) "het_han" (ISO, có múi giờ): quá hạn thì KHÔNG làm, ghi "loi" — tọa độ tính từ ảnh cũ bấm muộn là bấm bừa;
# (7) chờ Bạn rời máy mặc định 20 giây (Bạn hay ngồi ngay máy nhắn Claude trên web rồi chờ).
MAN_HINH_CHO_RANH = 20
NGHE_GIAY = 20                    # chuông hàng đợi
_man_hinh = None
_hoan_man_hinh = {"can": None}    # có yêu cầu màn hình đang chờ Bạn rời máy: số giây rảnh cần có


def nap_man_hinh():
    global _man_hinh
    if _man_hinh is None:
        duong = Path(__file__).resolve().parent / "man_hinh.py"
        if not duong.exists():
            raise RuntimeError(f"chưa có {duong} (vòng sau TAY tự tải từ main)")
        spec = importlib.util.spec_from_file_location("man_hinh", duong)
        _man_hinh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_man_hinh)
    return _man_hinh


def man_hinh_bat(cfg: dict) -> bool:
    return cfg.get("man_hinh") is True


def qua_han(yc: dict, bay_gio=None) -> bool:
    """het_han ISO 8601 (nên có múi giờ; không có thì hiểu là giờ máy). Sai định dạng coi như quá hạn cho an toàn."""
    h = yc.get("het_han")
    if not h:
        return False
    try:
        han = datetime.fromisoformat(str(h).replace("Z", "+00:00"))
    except ValueError:
        return True
    if han.tzinfo is None:
        han = han.astimezone()
    return (bay_gio or datetime.now().astimezone()) > han


def nhan_duoc_man_hinh(yc: dict, may: str, cfg: dict, giay_ranh=None) -> str:
    """'' = máy này nhận được yêu cầu màn hình ngay; khác '' = lý do để nằm chờ (máy khác hoặc lúc khác làm)."""
    dich = (yc.get("tren_may") or "").strip()
    if dich and dich.lower() != may.lower():
        return f"dành cho máy {dich}"
    if not man_hinh_bat(cfg):
        return 'máy này chưa bật điều khiển màn hình ("man_hinh": true trong config.json)'
    if qua_han(yc):
        return ""                                               # nhận để ghi "loi: quá hạn", không để nằm mãi
    can = yc.get("cho_ranh", MAN_HINH_CHO_RANH)
    can = MAN_HINH_CHO_RANH if isinstance(can, bool) or not isinstance(can, (int, float)) else max(0, can)
    if giay_ranh is None:
        try:
            giay_ranh = nap_man_hinh().giay_ranh()
        except Exception as e:
            return f"không đo được: {e!r}"[:200]
    if giay_ranh < can:
        if giay_ranh < 1e8:
            _hoan_man_hinh["can"] = min(can, _hoan_man_hinh["can"] or can)
        return f"Bạn đang dùng máy (rảnh {giay_ranh:.0f}/{can:.0f} giây)"
    return ""


def lam_man_hinh(gh, yc: dict) -> str:
    """Làm các bước trên màn hình, đẩy ảnh + README.md vào theo-doi/man-hinh/<ten>/ (kho riêng tư)."""
    if qua_han(yc):
        raise RuntimeError(f"quá hạn {yc.get('het_han')}: không làm (tọa độ lấy từ ảnh cũ, bấm muộn là bấm bừa)")
    mh = nap_man_hinh()
    mh.kiem_buoc(yc.get("buoc"))                                # sai thì ném lỗi trước khi động vào chuột
    ten = yc.get("ten") or datetime.now().strftime("%Y-%m-%d_%H%M%S")
    luu_may = BOT_HOME / "ket-qua" / "man-hinh" / ten
    luu_kho = yc.get("luu") or f"theo-doi/man-hinh/{ten}"
    kq = mh.chay(yc["buoc"], luu_may, chup_cuoi=yc.get("chup_cuoi", True) is not False, log=log,
                 dinh_dang="png" if yc.get("dinh_dang") == "png" else "jpg")
    ghi_trang_thai(man_hinh_luc=datetime.now().isoformat(timespec="seconds"))
    so = gh.day_thu_muc(KHO_VIEC, luu_may, luu_kho, f"Man hinh {ten}: {kq['xong']}/{kq['tong']} buoc") if gh else 0
    tom = f"màn hình: {kq['xong']}/{kq['tong']} bước, {len(kq['anh'])} ảnh, đẩy {so} tệp vào {luu_kho}/"
    if kq["loi"]:
        raise RuntimeError(f"{tom}; dừng: {kq['loi']}")
    return tom


class Chuong:
    """Hỏi GitHub thư mục yeu-cau/ có đổi không bằng ETag (If-None-Match). 304 = không đổi, không tính giới hạn gọi API."""

    def __init__(self, token):
        self.token, self.etag = token, None

    def rung(self) -> bool:
        import urllib.error
        import urllib.request
        h = {"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
             "X-GitHub-Api-Version": "2022-11-28"}
        if self.etag:
            h["If-None-Match"] = self.etag
        req = urllib.request.Request(f"https://api.github.com/repos/{OWNER}/{KHO_VIEC}/contents/yeu-cau?ref=main", headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                cu, self.etag = self.etag, r.headers.get("ETag")
                return cu is not None and cu != self.etag   # lần đầu chỉ ghi nhớ ETag
        except urllib.error.HTTPError:                           # 304 = không đổi; lỗi khác: chờ vòng 10 phút
            return False
        except Exception:
            return False                                         # mất mạng: vòng 10 phút vẫn chạy như cũ


def nen_thu_lai_man_hinh() -> bool:
    """Có yêu cầu màn hình đang chờ Bạn rời máy và nay Bạn đã rời đủ lâu."""
    can = _hoan_man_hinh["can"]
    if can is None:
        return False
    try:
        return nap_man_hinh().giay_ranh() >= can
    except Exception:
        return False


LICH_LDAO_URL = "http://lichlanhdaosocongthuong.com/WorkingSchedule/Detail?DisplayType=1"
LICH_LDAO_DUOI = (".pdf", ".doc", ".docx", ".xls", ".xlsx")


def _lich_get(url, timeout=60):
    import urllib.request
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), dict(r.headers)


def _lich_qua_trinh_duyet(botd) -> bytes:
    """Bảng lịch do JavaScript nạp sau (vụ 09/11/2026: GET thường chỉ được khung trang 6,8 KB, 0 mục) -> mở bằng Chrome riêng
    (chạy ẩn, KHÔNG dùng hồ sơ egov1, không đăng nhập, không bấm gì), chờ bảng #table-plans-id rồi lấy HTML đã dựng.
    Tắt chế độ tự nâng http -> https của Chrome: trang chỉ có http, hồ sơ bot chặn với ERR_BLOCKED_BY_CLIENT (09/11/2026 22:53)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, channel="chrome" if os.name == "nt" else None,
                              args=["--disable-features=HttpsUpgrades,HttpsFirstBalancedModeAutoEnable,HttpsFirstModeV2",
                                    "--disable-blink-features=AutomationControlled"])
        try:
            ctx = b.new_context(ignore_https_errors=True, locale="vi-VN", viewport={"width": 1600, "height": 1000})
            page = ctx.new_page()
            page.goto(LICH_LDAO_URL, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_selector("#table-plans-id", timeout=60000)
            page.wait_for_timeout(3000)
            return page.content().encode("utf-8")
        finally:
            b.close()


def tai_lich_lanh_dao(gh, botd=None) -> str:
    """Tải trang Lịch Lãnh đạo Sở + tệp đính kèm -> theo-doi/lich-lanh-dao/<hôm nay>/ (lich.html, tệp, tep.json; lỗi: loi.txt).
    Không đăng nhập, không bấm gì; chỉ GET trang và các liên kết DownloadPlanAttachmentFile."""
    import html as _h
    import urllib.error
    hom_nay = date.today().isoformat()
    thu = BOT_HOME / "ket-qua" / "lich-lanh-dao" / hom_nay
    if thu.exists():
        for f in thu.iterdir():
            if f.is_file():
                f.unlink()
    thu.mkdir(parents=True, exist_ok=True)
    # Hợp đồng theo-doi/lich-lanh-dao/README.md (10/11/2026): KHÔNG đẩy PDF lên GitHub (trước đây ~66 MB mỗi đợt).
    thu_tep = BOT_HOME / "ket-qua" / "lich-lanh-dao-tep" / hom_nay
    so_muc, tep = 0, []
    try:
        ma, noi_dung, _ = _lich_get(LICH_LDAO_URL)
        if b"table-plans-id" not in noi_dung and botd is not None:
            noi_dung = _lich_qua_trinh_duyet(botd)
        if b"table-plans-id" not in noi_dung:
            raise RuntimeError(f"trang không có bảng lịch #table-plans-id ({len(noi_dung)} byte) - không ghi đè lich.html")
        (thu / "lich.html").write_bytes(noi_dung)
        chu = noi_dung.decode("utf-8", errors="replace")
        so_muc = len(re.findall(r'title="Nội dung làm việc"', chu))
        da_ten, da_url = set(), set()
        for a in re.finditer(r"<a\b[^>]*download-attachent-td-plans[^>]*>", chu):
            the = a.group(0)
            href = re.search(r'href="([^"]+)"', the)
            ten = re.search(r'title="([^"]*)"', the)
            if not href or "DownloadPlanAttachmentFile" not in href.group(1):
                continue
            from urllib.parse import urljoin
            href_goc = _h.unescape(href.group(1))   # ghi vào tep.json đúng như trong lich.html để bộ đọc ghép được
            url = urljoin(LICH_LDAO_URL, href_goc)  # trang dựng bằng JS cho href tương đối (09/11/2026)
            if url in da_url:                       # một tệp gắn ở nhiều ô lịch: tải một lần
                continue
            da_url.add(url)
            ten = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", _h.unescape(ten.group(1) if ten else "")).strip() or "tep"
            if not ten.lower().endswith(LICH_LDAO_DUOI):
                continue
            goc, duoi = ten.rsplit(".", 1)
            k, ten_luu = 2, ten
            while ten_luu.lower() in da_ten:
                ten_luu, k = f"{goc}_{k}.{duoi}", k + 1
            try:
                _, b, _ = _lich_get(url, timeout=120)
            except Exception as e:
                log(f"  lịch lãnh đạo: không tải được {ten}: {e!r}")
                continue
            if len(b) > 20 * 1024 * 1024:
                log(f"  lịch lãnh đạo: {ten} quá 20 MB - bỏ")
                continue
            da_ten.add(ten_luu.lower())
            thu_tep.mkdir(parents=True, exist_ok=True)
            (thu_tep / ten_luu).write_bytes(b)                  # chỉ cất trên máy; kho chỉ nhận lich.html + tep.json
            tep.append({"ten": ten_luu, "url": href_goc, "kich_thuoc": len(b)})
        (thu / "tep.json").write_text(json.dumps(tep, ensure_ascii=False, indent=2), encoding="utf-8")
    except urllib.error.HTTPError as e:
        (thu / "loi.txt").write_text(f"HTTP {e.code}\n{e.read()[:300]!r}", encoding="utf-8")
    except Exception as e:
        (thu / "loi.txt").write_text(f"{e!r}"[:300], encoding="utf-8")
    msg = f"Lịch Lãnh đạo Sở {date.today().strftime('%d/%m/%Y')}: {so_muc} mục, {len(tep)} tệp"
    if (thu / "loi.txt").exists():
        msg += " (lỗi tải trang)"
    so = gh.day_thu_muc(KHO_VIEC, thu, f"theo-doi/lich-lanh-dao/{hom_nay}", msg) if gh else 0
    return f"{msg}; đẩy {so} tệp"


_CHE = [re.compile(r"(?i)(authorization|token|cookie|password|matkhau|secret)([\"']?\s*[:=]\s*)[^\n,;}]+"),
        re.compile(r"(?i)bearer\s+\S+"), re.compile(r"eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}"),
        re.compile(r"(ghp|gho|ghs|github_pat)_\w+")]


def _che(dong: str) -> str:
    for i, m in enumerate(_CHE):
        dong = m.sub((lambda x: x.group(1) + x.group(2) + "***") if i == 0 else (lambda x: "***"), dong)
    return dong


def day_nhat_ky(gh, ly_do: str, so_dong=400, so_ngay=2) -> str:
    """Đẩy đuôi nhật ký TAY + bot (hôm nay, hôm qua) và lay-lui.json lên kho riêng tư (Bạn không dùng Telegram — 09/11/2026):
    theo-doi/tay/nhat-ky/<ngày>.log. Che mọi chuỗi giống mã đăng nhập trước khi đẩy."""
    if gh is None:
        return "không có GitHub"
    phan = [f"# Nhật ký TAY {PHIEN_BAN} - {datetime.now().isoformat(timespec='minutes')} - {ly_do}", ""]
    for ngay in [date.today() - timedelta(days=i) for i in range(max(1, so_ngay) - 1, -1, -1)]:
        for ten in (f"tay-{ngay.isoformat()}.log", f"{ngay.isoformat()}.log"):
            f = LOG_DIR / ten
            if f.exists():
                dong = f.read_text(encoding="utf-8", errors="replace").splitlines()[-so_dong:]
                phan += [f"## {ten} ({len(dong)} dòng cuối)"] + [_che(x) for x in dong] + [""]
    tt = BOT_HOME / "lay-lui.json"
    if tt.exists():
        phan += ["## lay-lui.json", _che(tt.read_text(encoding="utf-8", errors="replace")[:20000]), ""]
    duong = f"theo-doi/tay/nhat-ky/{date.today().isoformat()}.log"
    try:
        _, sha = gh.doc(KHO_VIEC, duong)
        gh.ghi(KHO_VIEC, duong, "\n".join(phan).encode("utf-8"), f"tay: nhat ky {ly_do}", sha)
        return duong
    except Exception as e:
        log("Không đẩy được nhật ký:", repr(e))
        return f"lỗi {e!r}"


# ---------------------------------------------------------------- lịch sử phiên Claude trên máy -> sổ bộ nhớ chung (0.5.8)
# Bạn đồng ý 06/12/2026 "làm công cụ ghi lịch sử antigravity". Hook trên máy (phien.py cuoi-luot) không ghi được mục nào
# từ 22/11/2026 -> TAY (chạy sẵn trên cả hai máy, tự cập nhật) đọc %USERPROFILE%\.claude\projects\*\*.jsonl, dựng mục
# bằng CHÍNH phien.py của sổ (tải từ kho vlncn-laocai, một nguồn) rồi đẩy một commit lên main. Tắt: "lich_su_ide": false.
IDE_SKILL = "plugins/dong-nghiep-sct-vn/skills/bo-nho-chung-sct-vn"
IDE_PLUGIN_JSON = "plugins/dong-nghiep-sct-vn/.claude-plugin/plugin.json"
IDE_MARKETPLACE = ".claude-plugin/marketplace.json"
IDE_CACH_PHUT = 30            # mỗi 30 phút xem một lần
IDE_YEN_GIAY = 300            # phiên im 5 phút mới ghi (đang gõ dở thì lượt sau)
IDE_TU_NGAY = 30              # lần đầu trên một máy: nạp phiên 30 ngày gần đây
IDE_TOI_DA = 40               # tối đa 40 phiên một lượt
IDE_SO = BOT_HOME / "lich-su-ide.json"


def phien_ide_can_ghi(ds, da: dict, bay_gio: float, yen=IDE_YEN_GIAY, tu_ngay=IDE_TU_NGAY, toi_da=IDE_TOI_DA) -> list:
    """Thuần túy. ds: [(đường dẫn, mtime)]; da: {đường dẫn: mtime đã ghi}. Trả các tệp cần ghi: đổi so với lần ghi trước,
    đã im ít nhất `yen` giây, trong `tu_ngay` ngày gần đây; mới trước, tối đa `toi_da`."""
    chon = [(p, m) for p, m in ds
            if da.get(p) != m and bay_gio - m >= yen and bay_gio - m <= tu_ngay * 86400]
    chon.sort(key=lambda x: -x[1])
    return [p for p, _ in chon[:toi_da]]


def _thu_muc_phien_ide(cfg: dict) -> Path:
    return Path(cfg.get("lich_su_ide_thu_muc") or (Path.home() / ".claude" / "projects"))


def _tai_cay(gh, duong: str, dich: Path, sau=0):
    """Tải một thư mục của kho vlncn-laocai về máy (đệ quy, chỉ tệp chữ nhỏ)."""
    for x in gh.liet_ke(KHO_VIEC, duong):
        if x.get("type") == "dir" and sau < 3:
            _tai_cay(gh, x["path"], dich / x["name"], sau + 1)
        elif x.get("type") == "file" and x.get("size", 0) < 5 * 1024 * 1024:
            raw, _ = gh.doc(KHO_VIEC, x["path"])
            if raw is not None:
                (dich / x["name"]).parent.mkdir(parents=True, exist_ok=True)
                (dich / x["name"]).write_bytes(raw)


# ---------- 0.5.9: hộp thư Drive của chat claude.ai + tệp phiên chat (Bạn chốt 06/12/2026) ----------
HOP_THU_TEN = "Claude-bo-nho-chung"
HOP_THU_DO_LAI_GIO = 24        # dò lại chỗ đồng bộ thư mục Drive mỗi ngày một lần
TEP_CHAT_SO = BOT_HOME / "tep-chat.json"
TEP_CHAT_DUOI = (".docx", ".doc", ".xlsx", ".xls", ".pdf", ".zip", ".rar", ".7z", ".pptx", ".ppt", ".csv", ".txt", ".md")
TEP_CHAT_TOI_DA = 25 * 1024 * 1024    # tệp lớn hơn không đẩy (kho riêng tư có hạn dung lượng)
TEP_CHAT_TIM_NGAY = 7          # tìm một tệp tối đa 7 ngày kể từ lúc thấy tên trong ghi chép, không thấy thì thôi
TEP_CHAT_MUC_NGAY = 45         # chỉ xét ghi chép chat 45 ngày gần đây
TEP_CHAT_QUET_CACH_GIO = 3     # quét ổ đĩa tối đa 3 giờ một lần khi còn tệp chưa thấy
TEP_CHAT_QUET_GIAY = 900       # một lượt quét tối đa 15 phút
QUET_BO_QUA = {"windows", "program files", "program files (x86)", "programdata", "$recycle.bin", "recycler",
               "system volume information", "appdata", "node_modules", ".git", "__pycache__", "$windows.~bt",
               "$windows.~ws", "$winreagent", "recovery", "msocache", "perflogs", "windowsapps", "site-packages",
               ".cache", ".vscode", ".gradle", ".m2", ".npm", ".nuget", "bot-profile", "chrome-profile"}
_DAU_MUC_GHI_CHEP = ("việc còn dở", "bạn đã chốt", "claude đã làm", "bạn yêu cầu", "bạn chốt", "ghi chú")


def chuan_ten(ten: str) -> str:
    """Thuần túy: tên tệp so khớp được giữa ghi chép và ổ đĩa (NFC, chữ thường, bỏ ' (1)' trình duyệt thêm khi trùng)."""
    import unicodedata
    t = unicodedata.normalize("NFC", str(ten or "")).strip().casefold()
    t = re.sub(r"\s+", " ", t)
    return re.sub(r" ?\(\d{1,3}\)(?=\.[^.]+$)", "", t)


def ten_tep_tu_ghi_chep(chu: str) -> list:
    """Thuần túy: các tên tệp ở mục "Tệp, văn bản đã giao" của một ghi chép cuối phiên chat claude.ai."""
    dong = str(chu or "").splitlines()
    ra, trong = [], False
    duoi = "|".join(d.lstrip(".") for d in TEP_CHAT_DUOI)
    mau = re.compile(r"^(.+?\.(?:%s))(?=$|[\s(),;]|\.\s*$)" % duoi, re.I)
    for d in dong:
        s = d.strip()
        thuong = s.lstrip("#*-• ").casefold()
        if re.match(r"t[ệe]p,? (v[ăa]n b[ảa]n )?đ[ãa] giao", thuong):
            trong = True
            s = s.split(":", 1)[1] if ":" in s else ""
        elif trong and (thuong.startswith(_DAU_MUC_GHI_CHEP) or s.startswith("#") or s.startswith("<!--")):
            trong = False
        if not trong or not s:
            continue
        for mieng in s.split(";"):
            mieng = mieng.strip().lstrip("-*•").strip().strip("`")
            m = mau.match(mieng)
            if m:
                ten = m.group(1).strip()
                if "/" not in ten and "\\" not in ten and ten not in ra:
                    ra.append(ten)
    return ra


def muc_chat_tu_nhat_ky(chu: str) -> list:
    """Thuần túy: [(mã, 'YYYY-MM-DD HH:MM', đầu đề, [tên tệp])] của các mục chat claude.ai trong một tệp nhat-ky."""
    ra = []
    for m in re.finditer(r"<!-- phien:(\w+) -->\n(.*?)<!-- /phien:\1 -->", str(chu or ""), re.S):
        than = m.group(2)
        dau = re.match(r"## (\d{4}-\d\d-\d\d \d\d:\d\d) · Chat claude\.ai[^\n]*", than)
        if not dau:
            continue
        de = re.search(r"\*\*Đầu đề:\*\* *(.*)", than)
        ten = ten_tep_tu_ghi_chep(than)
        if ten:
            ra.append((m.group(1), dau.group(1), (de.group(1).strip() if de else ""), ten))
    return ra


def chon_tep_chat(muc: list, so: dict) -> dict:
    """Thuần túy. muc: kết quả muc_chat_tu_nhat_ky (mọi tháng). Trả {chuan_ten: (mã, ngày, đầu đề, tên)} cần tìm:
    một tên ở nhiều ghi chép chỉ đẩy theo ghi chép mới nhất (bản cuối); bỏ tên đã đẩy / đã thôi tìm trong sổ."""
    moi = {}
    for ma, ngay, de, ds in sorted(muc, key=lambda x: x[1]):
        for t in ds:
            moi[chuan_ten(t)] = (ma, ngay, de, t)
    return {k: v for k, v in moi.items()
            if (so.get(f"{v[0]}|{k}") or {}).get("trang_thai") not in ("da_day", "khong_thay", "qua_lon")}


def slug_khong_dau(s: str, toi_da=50) -> str:
    import unicodedata
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")
    return (s[:toi_da].rstrip("-") or "phien-chat")


def _goc_o_dia() -> list:
    """Mọi ổ đĩa của máy (Bạn chốt 06/12/2026: bot được đọc thư mục tất cả các ổ): ổ cứng, ổ rời, ổ mạng, ổ Google Drive."""
    if os.name != "nt":
        return [Path.home()]
    import ctypes
    import string
    ra = []
    mask = ctypes.windll.kernel32.GetLogicalDrives()
    for i, chu in enumerate(string.ascii_uppercase):
        if mask & (1 << i):
            goc = f"{chu}:\\"
            if ctypes.windll.kernel32.GetDriveTypeW(goc) in (2, 3, 4, 6):   # rời, cứng, mạng, RAM
                ra.append(Path(goc))
    return ra


def quet_o_dia(can: set, giay=TEP_CHAT_QUET_GIAY, tim_thu_muc=None):
    """Tìm trên mọi ổ đĩa các tệp có chuan_ten thuộc `can` (chỉ so TÊN, không mở tệp nào khác).
    Trả ({chuan_ten: [(đường dẫn, mtime, cỡ)]}, đường dẫn thư mục tên `tim_thu_muc` thấy đầu tiên hoặc None).
    Chạy trong luồng riêng: ổ mạng treo không giữ TAY quá `giay` + 60 giây (lấy kết quả đến lúc đó)."""
    import threading
    kq = {"thay": {}, "thu_muc": None}
    th = threading.Thread(target=_quet_o_dia_tho, args=(can, giay, tim_thu_muc, kq), daemon=True)
    th.start()
    th.join(giay + 60)
    return kq["thay"], kq["thu_muc"]


def _quet_o_dia_tho(can, giay, tim_thu_muc, kq, goc_ds=None):
    het = time.time() + giay
    thay, thu_muc = kq["thay"], None
    nha = Path.home()
    uu_tien = [nha / "Downloads", nha / "Desktop", nha / "Documents"] + sorted(nha.glob("OneDrive*")) + [nha]
    da_di = set()
    for goc in (goc_ds if goc_ds is not None else uu_tien + _goc_o_dia()):
        ngan = [str(goc)]
        while ngan and time.time() < het:
            d = ngan.pop()
            k = os.path.normcase(d)
            if k in da_di:
                continue
            da_di.add(k)
            try:
                it = os.scandir(d)
            except OSError:
                continue
            with it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            ten = e.name.casefold()
                            if tim_thu_muc and thu_muc is None and e.name == tim_thu_muc:
                                thu_muc = e.path
                            if ten not in QUET_BO_QUA and not ten.startswith(("$", "~")):
                                ngan.append(e.path)
                        elif e.is_file(follow_symlinks=False) and can:
                            c = chuan_ten(e.name)
                            if c in can:
                                st = e.stat()
                                thay.setdefault(c, []).append((e.path, st.st_mtime, st.st_size))
                    except OSError:
                        pass
            if thu_muc and not kq["thu_muc"]:
                kq["thu_muc"] = thu_muc


def tim_hop_thu_drive(cfg: dict, tt: dict):
    """Thư mục Drive Claude-bo-nho-chung đồng bộ về máy (Google Drive cho máy tính), hoặc None."""
    if cfg.get("hop_thu_drive"):
        p = Path(cfg["hop_thu_drive"])
        return p if p.is_dir() else None
    nha = Path.home()
    ung = [nha / "My Drive" / HOP_THU_TEN, nha / "Google Drive" / HOP_THU_TEN,
           nha / "Google Drive" / "My Drive" / HOP_THU_TEN, nha / "Drive của tôi" / HOP_THU_TEN]
    if tt.get("hop_thu_drive"):
        ung.insert(0, Path(tt["hop_thu_drive"]))
    if os.name == "nt":
        for o in _goc_o_dia():
            ung += [o / "My Drive" / HOP_THU_TEN, o / "Drive của tôi" / HOP_THU_TEN, o / HOP_THU_TEN]
    for p in ung:
        try:
            if p.is_dir():
                return p
        except OSError:
            pass
    return None


def _nap_phien_so(skill: Path):
    sp = importlib.util.spec_from_file_location("phien_so_chung", skill / "scripts" / "phien.py")
    ph = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(ph)
    return ph


def so_chung_tren_may(gh, may: str, cfg: dict, ep=False) -> str:
    """Mỗi 30 phút: (1) phiên Claude Code trên máy -> sổ bộ nhớ chung (0.5.8); (2) ghi chép cuối phiên chat claude.ai
    nằm trong thư mục Drive Claude-bo-nho-chung -> sổ (0.5.9); (3) tệp đã giao trong phiên chat (tên ở ghi chép)
    tìm trên các ổ đĩa -> du-thao/ của kho riêng tư (0.5.9). Một commit cho sổ, một commit cho tệp."""
    import shutil
    import tempfile
    tt = doc_trang_thai()
    if not ep and time.time() - float(tt.get("ide_luc") or 0) < IDE_CACH_PHUT * 60:
        return ""
    ghi_trang_thai(ide_luc=time.time())
    ket = []
    # (1) phiên Claude Code trên máy
    can, da = [], {}
    goc = _thu_muc_phien_ide(cfg)
    if cfg.get("lich_su_ide") is not False:
        if goc.is_dir():
            try:
                da = json.loads(IDE_SO.read_text(encoding="utf-8"))
            except Exception:
                da = {}
            ds = []
            for f in goc.glob("*/*.jsonl"):
                try:
                    ds.append((str(f), f.stat().st_mtime))
                except OSError:
                    pass
            can = phien_ide_can_ghi(ds, da, time.time())
        elif tt.get("ide_bao_thieu") != str(goc):
            ghi_trang_thai(ide_bao_thieu=str(goc))
            ket.append(f"không có thư mục {goc} (máy chưa dùng Claude Code, hoặc TAY chạy dưới tài khoản Windows khác)")
    # (2) hộp thư Drive
    hop = None
    if cfg.get("hop_thu_drive") is not False:
        if ep or time.time() - float(tt.get("hop_thu_do_luc") or 0) > HOP_THU_DO_LAI_GIO * 3600 or tt.get("hop_thu_drive"):
            hop = tim_hop_thu_drive(cfg, tt)
            ghi_trang_thai(hop_thu_drive=str(hop) if hop else None, hop_thu_do_luc=time.time())
    moi_hop = []
    if hop:
        raw, _ = gh.doc(KHO_VIEC, IDE_SKILL + "/nhat-ky/da-nap-drive.txt")
        da_nap = set((raw or b"").decode("utf-8", "replace").split("\n"))
        for t in sorted(hop.iterdir()):
            if (t.is_file() and t.suffix.lower() in (".md", ".txt") and t.name not in da_nap
                    and not t.name.startswith(("SO-CHUNG-", "~", "."))):
                moi_hop.append(t)
    tam = Path(tempfile.mkdtemp(prefix="tay-so-chung-"))
    try:
        skill = tam / IDE_SKILL
        if can or moi_hop:
            _tai_cay(gh, IDE_SKILL, skill)
            for d in (IDE_PLUGIN_JSON, IDE_MARKETPLACE):
                raw, _ = gh.doc(KHO_VIEC, d)
                if raw is not None:
                    (tam / d).parent.mkdir(parents=True, exist_ok=True)
                    (tam / d).write_bytes(raw)
            if not (skill / "scripts" / "phien.py").exists():
                return "không tải được phien.py của sổ chung"
            truoc = {f: f.read_bytes() for f in tam.rglob("*") if f.is_file()}
            ph = _nap_phien_so(skill)
            so = 0
            noi = f"Claude Code trên máy ({may})"
            for p in can:
                try:
                    ngay, muc = ph.muc_tu_phien(Path(p).stem, ph.doc_phien(p), noi)
                    if muc and ph.ghi_muc(Path(p).stem[:8], ngay, muc):
                        so += 1
                    da[p] = os.path.getmtime(p)
                except Exception as e:
                    log(f"  [sổ chung] không đọc được phiên {Path(p).name}: {e!r}"[:200])
            so_hop = 0
            if moi_hop:
                hop_tam = tam / "_hop"
                hop_tam.mkdir()
                for t in moi_hop:
                    shutil.copy2(t, hop_tam / t.name)        # giữ giờ sửa tệp = giờ của phiên chat
                ph.cau_hinh = lambda: {"hop_thu": str(hop_tam)}
                so_hop = ph.nap_hop_thu().get("nap", 0)
                cu = ph.DA_NAP.read_text(encoding="utf-8").split("\n") if ph.DA_NAP.exists() else []
                ph.NK.mkdir(exist_ok=True)
                ph.DA_NAP.write_text("\n".join([x for x in cu if x] + [t.name for t in moi_hop if t.name not in cu]) + "\n",
                                     encoding="utf-8", newline="\n")
            if so or so_hop:
                ph.dung_moi_nhat()
                moi = ph.tang_phien_ban()
                tep = {f.relative_to(tam).as_posix(): f.read_bytes() for f in tam.rglob("*")
                       if f.is_file() and "__pycache__" not in f.parts and "_hop" not in f.relative_to(tam).parts
                       and truoc.get(f) != f.read_bytes()}
                phan = ([f"{so} phiên Claude trên máy"] if so else []) + ([f"{so_hop} ghi chép chat claude.ai"] if so_hop else [])
                gh.b.gh_mot_commit(KHO_VIEC, tep, f"bo-nho-chung: TAY {may} ghi " + ", ".join(phan)
                                   + f" (dong-nghiep-sct-vn {moi})", gh.token)
                ket.append("ghi " + ", ".join(phan) + " vào sổ chung")
                if hop:                                       # chat đọc sổ mới nhất ngay trong thư mục Drive
                    for t in (ph.MOI, ph.QT):
                        try:
                            shutil.copyfile(t, hop / ("SO-CHUNG-" + t.name))
                        except Exception:
                            pass
            IDE_SO.write_text(json.dumps(da, ensure_ascii=False), encoding="utf-8")
        # (3) tệp đã giao trong phiên chat
        if cfg.get("tep_chat") is not False:
            kq = day_tep_chat(gh, may, ep)
            if kq:
                ket.append(kq)
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    return "; ".join(ket)


def day_tep_chat(gh, may: str, ep=False) -> str:
    """Đọc ghi chép chat claude.ai trong sổ (nhat-ky tháng này + tháng trước), tìm trên mọi ổ đĩa đúng các tệp có tên ở
    mục "Tệp, văn bản đã giao", đẩy vào du-thao/<ngày>-chat-<đầu đề>/ của kho riêng tư. Không đụng tệp nào khác."""
    bay_gio = datetime.now()
    muc = []
    for th in {bay_gio.strftime("%Y-%m"), (bay_gio.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")}:
        raw, _ = gh.doc(KHO_VIEC, f"{IDE_SKILL}/nhat-ky/{th}.md")
        if raw:
            muc += muc_chat_tu_nhat_ky(raw.decode("utf-8", "replace"))
    han = (bay_gio - timedelta(days=TEP_CHAT_MUC_NGAY)).strftime("%Y-%m-%d")
    muc = [m for m in muc if m[1] >= han]
    try:
        so = json.loads(TEP_CHAT_SO.read_text(encoding="utf-8"))
    except Exception:
        so = {}
    cho = chon_tep_chat(muc, so)
    for c, v in cho.items():
        so.setdefault(f"{v[0]}|{c}", {"trang_thai": "chua_thay", "luc": time.time(), "ten": v[3]})
    ghi_trang_thai(tep_chat_cho=len(cho))
    if not cho:
        TEP_CHAT_SO.write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding="utf-8")
        return ""
    tt = doc_trang_thai()
    if not ep and time.time() - float(tt.get("tep_chat_quet_luc") or 0) < TEP_CHAT_QUET_CACH_GIO * 3600:
        return ""
    ghi_trang_thai(tep_chat_quet_luc=time.time())
    thay, _ = quet_o_dia(set(cho))
    tep, da_day, ghi_readme = {}, [], {}
    for c, (ma, ngay, de, ten) in cho.items():
        k = f"{ma}|{c}"
        ds = sorted(thay.get(c, []), key=lambda x: -x[1])
        if not ds:
            if time.time() - float(so[k].get("luc") or 0) > TEP_CHAT_TIM_NGAY * 86400:
                so[k]["trang_thai"] = "khong_thay"
            continue
        p, mt, co = ds[0]
        if co > TEP_CHAT_TOI_DA:
            so[k].update(trang_thai="qua_lon", co=co)
            continue
        thu = f"du-thao/{ngay[:10].replace('-', '.')}-chat-{slug_khong_dau(de)}"
        try:
            tep[f"{thu}/{ten}"] = Path(p).read_bytes()
        except OSError as e:
            log(f"  [tệp chat] không đọc được {ten}: {e!r}"[:200])
            continue
        so[k].update(trang_thai="da_day", duong=f"{thu}/{ten}", luc_day=time.time())
        da_day.append(k)
        ghi_readme.setdefault(thu, (ma, ngay, de, []))[3].append((ten, Path(p).parent.name,
                                                                  datetime.fromtimestamp(mt).strftime("%d/%m/%Y %H:%M")))
    for thu, (ma, ngay, de, ds) in ghi_readme.items():
        raw, _ = gh.doc(KHO_VIEC, f"{thu}/README.md")
        dau = (raw.decode("utf-8", "replace").rstrip() + "\n") if raw else (
            f"# {de or 'Phiên chat claude.ai'}\n\nTệp đã giao trong phiên chat claude.ai lúc {ngay} (mục `{ma}` của sổ bộ nhớ chung,"
            f" dong-nghiep-sct-vn). TAY tự tìm trên máy theo tên ghi ở mục \"Tệp, văn bản đã giao\" và đẩy lên (Bạn chốt 06/12/2026).\n")
        dau += "".join(f"\n- `{t}` — TAY {may} đẩy {bay_gio:%d/%m/%Y %H:%M}, lấy từ thư mục \"{tm}\" (sửa lần cuối {lm})"
                       for t, tm, lm in ds)
        tep[f"{thu}/README.md"] = (dau + "\n").encode("utf-8")
    if tep:
        try:
            gh.b.gh_mot_commit(KHO_VIEC, tep, f"TAY {may}: đẩy {len(da_day)} tệp phiên chat claude.ai vào du-thao/", gh.token)
        except Exception as e:
            for k in da_day:
                so[k]["trang_thai"] = "chua_thay"
            TEP_CHAT_SO.write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding="utf-8")
            return f"không đẩy được tệp phiên chat: {e!r}"[:200]
    TEP_CHAT_SO.write_text(json.dumps(so, ensure_ascii=False, indent=1), encoding="utf-8")
    con = sum(1 for k in so if so[k].get("trang_thai") == "chua_thay")
    ghi_trang_thai(tep_chat_cho=con)
    return f"tệp phiên chat: đẩy {len(da_day)}, còn chờ {con}" if (da_day or ep) else ""


def la_yeu_cau_tu_dong(ten: str, yc: dict) -> bool:
    """Thuần túy: yêu cầu "lay" do máy tự sinh (bù văn bản đi, bù giấy phép) - lượt bê văn bản cũ không nhường."""
    return yc.get("loai") == "lay" and ten.endswith(YEU_CAU_TU_DONG)


def co_yeu_cau_cho(gh: GitHub, bo_tu_dong=False) -> bool:
    """Hàng đợi yeu-cau/ có tệp nào đang "cho" không (lượt bê văn bản cũ dài nhiều giờ dùng để nhường).
    bo_tu_dong: không tính yêu cầu "lay" máy tự sinh (0.5.5)."""
    try:
        for muc in gh.liet_ke(KHO_VIEC, "yeu-cau"):
            if muc.get("type") == "file" and muc["name"].endswith(".json"):
                if bo_tu_dong and muc["name"].endswith(YEU_CAU_TU_DONG):
                    raw, _ = gh.doc(KHO_VIEC, muc["path"])
                    yc = json.loads(raw) if raw else {}
                    if isinstance(yc, dict) and la_yeu_cau_tu_dong(muc["name"], yc):
                        continue
                raw, _ = gh.doc(KHO_VIEC, muc["path"])
                yc = json.loads(raw) if raw else {}
                if isinstance(yc, dict) and yc.get("loai") and yc.get("trang_thai", "cho") == "cho":
                    if yc["loai"] == "man-hinh" and nhan_duoc_man_hinh(yc, socket.gethostname(), gh.b.doc_config(),
                                                                         giay_ranh=1e9):
                        continue                                # máy khác / chưa bật: không nhường lượt đêm vì nó
                    return True
    except Exception as e:
        log("Không đọc được hàng đợi:", repr(e)[:150])
    return False


def xu_ly_hang_doi(botd, gh: GitHub, may: str, chay_thu=False) -> int:
    """Nhận và làm từng yêu cầu 'cho' trong yeu-cau/. Trả về số việc đã làm."""
    lam = 0
    _hoan_man_hinh["can"] = None
    for muc in gh.liet_ke(KHO_VIEC, "yeu-cau"):
        if muc.get("type") != "file" or not muc["name"].endswith(".json") or muc["name"].startswith("_"):
            continue                                            # tệp "_*.json" là sổ, không phải việc (vụ _bu-gp.json 11/11/2026)
        duong = muc["path"]
        raw, sha = gh.doc(KHO_VIEC, duong)
        try:
            yc = json.loads(raw)
        except Exception:
            continue
        if not isinstance(yc, dict) or not yc.get("loai") or yc.get("trang_thai", "cho") != "cho":
            continue                                            # không có "loai" thì không phải yêu cầu
        if yc["loai"] == "man-hinh" and not chay_thu:
            ly_do = nhan_duoc_man_hinh(yc, may, botd.doc_config())
            if ly_do:                                           # để nguyên "cho": máy khác hoặc lúc Bạn rời máy sẽ làm
                log(f"Chưa làm {muc['name']} (màn hình): {ly_do}")
                continue
        # nhận việc: ghi bằng sha cũ; máy kia đã nhận trước thì GitHub trả 409, bỏ qua
        yc.update(trang_thai="dang", may=may, luc=datetime.now().isoformat(timespec="minutes"))
        try:
            r = gh.ghi(KHO_VIEC, duong, json.dumps(yc, ensure_ascii=False, indent=2).encode(),
                       f"tay {may}: nhan viec {muc['name']}", sha)
            sha = r["content"]["sha"]
        except Exception as e:
            log(f"Không nhận được {muc['name']} (máy khác đã nhận?):", repr(e))
            continue
        log(f"Làm việc {muc['name']}: {yc.get('loai')} {yc.get('yeu_cau') or yc.get('ho_so') or ''}")
        try:
            tom_tat = lam_viec(botd, gh, yc.get("loai", ""), yc, chay_thu)
            yc.update(trang_thai="xong", tom_tat=tom_tat)
        except Exception as e:
            yc.update(trang_thai="loi", tom_tat=repr(e)[:500])
            log("LỖI khi làm việc:", traceback.format_exc())
        yc["xong_luc"] = datetime.now().isoformat(timespec="minutes")
        gh.ghi(KHO_VIEC, duong, json.dumps(yc, ensure_ascii=False, indent=2).encode(),
               f"tay {may}: {yc['trang_thai']} {muc['name']}", sha)
        if yc.get("trang_thai") == "loi":
            day_nhat_ky(gh, f"việc lỗi {muc['name']}")
        botd.telegram(f"TAY {may}: {yc.get('loai')} {muc['name']} -> {yc['trang_thai']}: {yc.get('tom_tat', '')}")
        lam += 1
    return lam


def nhip_tim(botd, gh: GitHub, may: str, ep=False):
    tt = doc_trang_thai()
    gio = datetime.now().strftime("%Y-%m-%dT%H")
    if not ep and tt.get("nhip_tim_gio") == gio:
        return
    thong_tin = botd.thong_tin_may()
    noi_dung = {"may": may, "loai_may": thong_tin.get("loai", ""), "mang": thong_tin.get("mang", ""),
                "luc": datetime.now().isoformat(timespec="minutes"), "phien_ban": PHIEN_BAN,
                "giu_phien_luc": tt.get("giu_phien_luc"), "quet_luc": tt.get("quet_luc"),
                "viec_luc": tt.get("viec_luc"), "cong": getattr(botd, "TEN_HE_THONG", ""),
                "man_hinh": man_hinh_bat(botd.doc_config())}
    if tt.get("hop_thu_drive") is not None or tt.get("tep_chat_cho") is not None:   # 0.5.9: sổ chung trên máy
        noi_dung["so_chung"] = {"hop_thu_drive": tt.get("hop_thu_drive"), "tep_chat_cho": tt.get("tep_chat_cho")}
    if getattr(botd, "KHO_GOC_TT", None):                       # 0.5.3: kho tệp gốc của quý có dùng được không
        noi_dung["kho_goc"] = dict(botd.KHO_GOC_TT)
    if noi_dung["man_hinh"]:                                    # 0.5.1: Claude trên web chọn máy theo các ô này
        try:
            mh = nap_man_hinh()
            noi_dung.update(man_hinh_khoa=mh.man_hinh_khoa(), ranh_giay=int(mh.giay_ranh()))
        except Exception as e:
            noi_dung["man_hinh_loi"] = repr(e)[:120]
    try:
        raw, sha = gh.doc(KHO_VIEC, "trang-thai/tay.json")
        try:
            cu = json.loads(raw) if raw else {}
        except Exception:
            cu = {}
        cac_may = dict(cu.get("cac_may") or {})
        if cu.get("may") and cu.get("may") != may:              # tệp bản cũ (một máy): chép máy kia vào sổ các máy
            cac_may.setdefault(cu["may"], {k: cu.get(k) for k in ("loai_may", "mang", "luc", "phien_ban")})
        cac_may[may] = {k: noi_dung[k] for k in ("loai_may", "mang", "luc", "phien_ban", "man_hinh", "man_hinh_khoa",
                                                  "ranh_giay") if k in noi_dung}
        noi_dung["cac_may"] = cac_may
        gh.ghi(KHO_VIEC, "trang-thai/tay.json", json.dumps(noi_dung, ensure_ascii=False, indent=2).encode(),
               f"tay {may}: nhip tim {noi_dung['luc']}", sha)
        ghi_trang_thai(nhip_tim_gio=gio)
    except Exception as e:
        log("Không ghi được nhịp tim:", repr(e))


def mot_vong(botd, gh: GitHub, may: str, chay_thu=False) -> bool:
    """Một vòng: cập nhật, lịch, hàng đợi, nhịp tim. Trả True nếu phải khởi động lại (mã đổi)."""
    if not chay_thu and tu_cap_nhat(gh):
        return True
    if not chay_thu:
        dong_bo_lich(gh)
    for loai, yc in viec_theo_lich(datetime.now(), doc_trang_thai()):
        chung = loai != "giu-phien" and not chay_thu          # giữ phiên: máy nào giữ phiên máy ấy
        khoa = loai
        if chung and not nhan_lich(gh, may, loai):
            # 0.5.5: máy kia đang bê văn bản cũ -> máy này nhận khóa thứ hai, mỗi máy một nửa hàng
            if loai == "lay-lui" and nhan_lich(gh, may, "lay-lui-2"):
                khoa, yc = "lay-lui-2", {**yc, "khoa_lich": "lay-lui-2", "phan": (2, 1)}
            else:
                continue
        try:
            log(f"Theo lịch: {khoa} -> " + lam_viec(botd, gh, loai, yc, chay_thu))
        except Exception:
            log("LỖI việc theo lịch:", traceback.format_exc())
        if chung:
            ghi_de = (("lay_lui_ngay_luc",) if yc.get("ban_ngay") else ("lay_lui_luc",)) if loai == "lay-lui" else ()
            tra_lich(gh, may, khoa, ghi_de)
    da_lam = 0 if chay_thu else xu_ly_hang_doi(botd, gh, may, chay_thu)
    if da_lam:
        tra_lich(gh, may)                                     # việc trong hàng đợi cũng đổi mốc (quét, việc, bật lịch phối hợp)
    if not chay_thu:
        try:
            kq = so_chung_tren_may(gh, may, botd.doc_config())
            if kq:
                log("Sổ bộ nhớ chung:", kq)
        except Exception as e:
            log("Sổ bộ nhớ chung lỗi:", repr(e)[:200])
        nhip_tim(botd, gh, may, ep=da_lam > 0)
    don_log()
    return False


def chay_thu(botd):
    """Máy ảo Windows: mọi thứ trừ Chrome và GitHub. Thất bại thì exit 1 để CI đỏ."""
    print("tay", PHIEN_BAN, "| bot:", getattr(botd, "GOC_WEB", "?"), "| ROOT:", ROOT)
    for ham in ("chay_chinh", "giu_phien", "lay_theo_yeu_cau", "tim_van_ban", "gh", "gh_doc", "gh_ghi",
                "telegram", "thong_tin_may", "viec_cho_xu_ly", "khao_sat", "chon_he_thong", "lay_lui", "parse_ngay",
                "phoi_hop", "soi_trang", "phoi_hop_van_ban_di"):
        assert hasattr(botd, ham), f"bot thiếu hàm {ham}"
    assert botd.HE_THONG == "egov", botd.HE_THONG      # cổng mặc định từ 29/10/2026
    # 24/11/2026: lượt đọc rỗng hoàn toàn không được ghi đè bản tốt của ngày
    assert botd._viec_doc_hong([], {"o_dem": [], "tong_quan": [], "danh_sach": {}}) and botd._viec_doc_hong([], None)
    assert not botd._viec_doc_hong([{"so_ky_hieu": "1/CV"}], None)
    assert not botd._viec_doc_hong([], {"o_dem": [{"nhan": "Chờ xử lý", "so": 0}]})
    assert not botd._viec_doc_hong([], {"o_dem": [], "tho": {"incharge": [{"id": "x"}]}})
    # các phép thử cũ bỏ "lich-lanh-dao" (thêm 0.4.10, có phép thử riêng ngay dưới)
    L = lambda t, tt: [l for l, _ in viec_theo_lich(t, tt) if l != "lich-lanh-dao"]
    assert "lich-lanh-dao" in [l for l, _ in viec_theo_lich(datetime(2026, 11, 10, 6, 25), {})]
    assert "lich-lanh-dao" not in [l for l, _ in viec_theo_lich(datetime(2026, 11, 10, 6, 10), {})]
    assert "lich-lanh-dao" not in [l for l, _ in viec_theo_lich(datetime(2026, 11, 10, 7, 0),
                                                               {"lich_ldao_luc": "2026-11-10T06:21"})]
    assert L(datetime(2026, 9, 30, 11, 35), {}) == ["giu-phien", "viec", "quet"]        # thứ Tư, chưa làm gì
    v = viec_theo_lich(datetime(2026, 9, 30, 11, 35), {})
    assert [y for _, y in v if _ == "quet"] == [{"ngay": 7}], v                             # không xếp 2 lượt quét
    assert L(datetime(2026, 9, 30, 11, 35), {"giu_phien_luc": "2026-09-30T11:02", "quet_luc": "2026-09-30T05:52",
                                             "viec_luc": "2026-09-30T05:51"}) == ["quet"]   # thứ Tư: lượt 30 ngày
    assert L(datetime(2026, 9, 30, 11, 35), {"giu_phien_luc": "2026-09-30T11:02", "quet_luc": "2026-09-30T11:40",
                                             "quet30_luc": "2026-09-30T11:40", "viec_luc": "2026-09-30T05:51"}) == []
    assert L(datetime(2026, 10, 2, 5, 55), {"quet_luc": "2026-10-01T16:31", "viec_luc": "2026-10-01T05:51"}) \
        == ["viec", "quet"]                                                                  # 05:55: việc + quét sáng
    assert L(datetime(2026, 10, 2, 5, 40), {"quet_luc": "2026-10-01T16:31", "viec_luc": "2026-10-01T05:51"}) == []
    assert L(datetime(2026, 10, 3, 9, 0), {"quet_luc": "2026-10-02T16:31"}) == ["giu-phien", "lay-lui"]  # thứ Bảy: + bê ban ngày
    assert L(datetime(2026, 10, 4, 22, 0), {}) == []                                       # Chủ nhật đêm: không làm gì
    assert L(datetime(2026, 10, 2, 9, 0), {"quet_luc": "2026-09-20T11:31", "viec_luc": "2026-10-02T05:51"}) \
        == ["giu-phien", "quet"]                                                            # quá 7 ngày -> quét (7 ngày sáng)
    v = viec_theo_lich(datetime(2026, 10, 2, 16, 40), {"quet_luc": "2026-10-02T05:52", "viec_luc": "2026-10-02T05:51",
                                                       "giu_phien_luc": "2026-10-02T16:05"})
    v = [x for x in v if x[0] != "lich-lanh-dao"]
    assert v == [("quet", {"ngay": 7})], v                                                  # chiều: quét 7 ngày lần 2
    assert L(datetime(2026, 10, 2, 17, 5), {"quet_luc": "2026-10-02T16:41", "viec_luc": "2026-10-02T05:51",
                                            "giu_phien_luc": "2026-10-02T17:01"}) == []    # đã quét chiều thì thôi
    _thu_kiem_token()
    # bê văn bản cũ: mỗi đêm 22:15-05:30 một lượt, kể cả cuối tuần; đêm đã chạy thì thôi
    assert L(datetime(2026, 10, 30, 22, 20), {"quet_luc": "2026-10-30T16:31", "viec_luc": "2026-10-30T05:51",
                                              "viec_toi_luc": "2026-10-30T18:20"}) == ["lay-lui"]
    assert L(datetime(2026, 10, 30, 18, 20), {"quet_luc": "2026-10-30T16:31", "viec_luc": "2026-10-30T05:51"}) \
        == ["viec"]                                                                         # 18:15: việc lượt tối
    assert L(datetime(2026, 10, 31, 2, 0), {"lay_lui_luc": "2026-10-30"}) == []           # cùng đêm 30/10
    assert L(datetime(2026, 11, 1, 1, 0), {"lay_lui_luc": "2026-10-30"}) == ["lay-lui"]   # Chủ nhật rạng sáng
    assert L(datetime(2026, 10, 31, 5, 35), {"lay_lui_luc": "2026-10-29"}) == []          # 05:35 thứ Bảy: hết đêm
    # 0.5.5: ban ngày thứ Bảy, Chủ nhật 07:30-21:30
    v = viec_theo_lich(datetime(2026, 12, 6, 7, 40), {"lay_lui_luc": "2026-12-05", "giu_phien_luc": "2026-12-06T07:31"})
    assert v == [("lay-lui", {"ban_ngay": True})], v
    assert L(datetime(2026, 12, 6, 7, 20), {"lay_lui_luc": "2026-12-05"}) == []                 # Chủ nhật, chưa tới 07:30
    assert L(datetime(2026, 12, 6, 12, 0), {"lay_lui_ngay_luc": "2026-12-06", "giu_phien_luc": "2026-12-06T12:01"}) == []
    assert L(datetime(2026, 12, 6, 21, 40), {"lay_lui_luc": "2026-12-05"}) == []               # Chủ nhật 21:40: nghỉ
    assert L(datetime(2026, 12, 5, 20, 0), {"lay_lui_ngay_luc": "2026-11-29"}) == ["lay-lui"]  # thứ Bảy: lượt ngày mới
    assert L(datetime(2026, 12, 7, 9, 0), {"quet_luc": "2026-12-07T05:52", "viec_luc": "2026-12-07T05:51",
                                           "giu_phien_luc": "2026-12-07T09:01"}) == []            # thứ Hai: không bê ban ngày
    assert abs(gio_con_lai_ngay(datetime(2026, 12, 6, 7, 30)) - 14.0) < 1e-6 and gio_con_lai_ngay(datetime(2026, 12, 6, 22, 0)) == 0
    # chia hàng hai máy; yêu cầu tự sinh không làm lượt bê dừng
    t1 = datetime(2026, 12, 5, 23, 0)
    so2 = {"dang": {"lay-lui": {"may": "A", "luc": "2026-12-05T22:16"}, "lay-lui-2": {"may": "B", "luc": "2026-12-05T22:26"}}}
    assert phan_lay_lui(so2, "A", "lay-lui", t1) == (2, 0) and phan_lay_lui(so2, "B", "lay-lui-2", t1) == (2, 1)
    assert phan_lay_lui({"dang": {"lay-lui": {"may": "A", "luc": "2026-12-05T22:16"}}}, "A", "lay-lui", t1) == (1, 0)
    assert phan_lay_lui({"dang": {}}, "B", "lay-lui-2", t1) == (1, 0)                          # máy A đã xong / nhường
    assert not duoc_nhan(so2, "B", "lay-lui", datetime(2026, 12, 6, 12, 0))                    # khóa giữ 15 giờ
    assert la_yeu_cau_tu_dong("2026-12-05_15240-van-ban-di.json", {"loai": "lay"})
    assert la_yeu_cau_tu_dong("2026-12-04_2302-bu-gp.json", {"loai": "lay"})
    assert not la_yeu_cau_tu_dong("2026-12-05_160804-lay-mcp.json", {"loai": "lay"})
    assert not la_yeu_cau_tu_dong("2026-12-04_2302-bu-gp.json", {"loai": "man-hinh"})
    uu = botd.uu_tien_thanh_bang({"uu_tien": [{"so_ky_hieu": "12406/UBND-XD", "ngay_ban_hanh": "30/11/2026"},
                                              {"so_ky_hieu": "0461/KH-UBND", "ngay_ban_hanh": ""}]})
    xep = lambda vb: botd.lay_lui_thu_tu(vb, uu)[:3]
    assert xep({"so_ky_hieu": "12406/UBND-XD", "ngay_ban_hanh": "30/11/2026", "trich_yeu": "Giấy mời họp"}) == (3, 0, 0)
    assert xep({"so_ky_hieu": "461/KH-UBND", "ngay_ban_hanh": "02/12/2026", "trich_yeu": "x"}) == (1, 0, 1)
    assert xep({"so_ky_hieu": "1/GM-SCT", "ngay_ban_hanh": "01/12/2026", "trich_yeu": "Giấy mời: dự hội nghị"})[:2] == (9, 3)
    assert xep({"so_ky_hieu": "2/QĐ-SCT", "ngay_ban_hanh": "01/12/2026", "trich_yeu": "Về việc nâng bậc lương trước thời hạn"})[:2] == (9, 3)
    assert xep({"so_ky_hieu": "3/SCT-CN", "ngay_ban_hanh": "01/12/2026", "trich_yeu": "Về kho vật liệu nổ công nghiệp"})[:2] == (3, 1)
    assert xep({"so_ky_hieu": "4/SNV", "ngay_ban_hanh": "01/12/2026", "trich_yeu": "Về việc sắp xếp trụ sở"})[:2] == (3, 2)
    # 0.5.6: loại văn bản trước nhóm — QĐ ngoài danh sách vẫn tải trước công văn trong danh sách ưu tiên
    tl = botd.tang_loai
    assert tl({"so_ky_hieu": "7489/GP-SCT"}) == 0 and tl({"so_ky_hieu": "47/GCN-SCT"}) == 0
    assert tl({"so_ky_hieu": "5/GXN-SCT"}) == 0 and tl({"so_ky_hieu": "1", "loai": "Giấy Phép"}) == 0
    assert tl({"so_ky_hieu": "3628/QĐ-UBND"}) == 1 and tl({"so_ky_hieu": "6636/TTr-SCT"}) == 1
    assert tl({"so_ky_hieu": "572/BC-UBND"}) == 1 and tl({"so_ky_hieu": "699/TB-UBND"}) == 1
    assert tl({"so_ky_hieu": "12/2026/QĐ-UBND"}) == 1 and tl({"so_ky_hieu": "x", "loai": "Quyết định QPPL"}) == 1
    assert tl({"so_ky_hieu": "10349/UBND-TH"}) == 3 and tl({"so_ky_hieu": "7485/SCT-CN", "loai": "Công văn"}) == 3
    assert tl({"so_ky_hieu": "16/NQ-HĐND"}) == 2 and tl({"so_ky_hieu": "9/BB-SCT", "loai": "Biên bản"}) == 2
    # 0.5.8: lịch sử phiên Claude trên máy -> sổ bộ nhớ chung
    t0 = 1_000_000.0
    ds = [("a", t0 - 60), ("b", t0 - 600), ("c", t0 - 7200), ("d", t0 - 40 * 86400), ("e", t0 - 900)]
    assert phien_ide_can_ghi(ds, {}, t0) == ["b", "e", "c"]           # "a" đang gõ dở, "d" quá 30 ngày
    assert phien_ide_can_ghi(ds, {"b": t0 - 600, "c": t0 - 1}, t0) == ["e", "c"]
    assert phien_ide_can_ghi(ds, {}, t0, toi_da=1) == ["b"]
    # 0.5.9: tên tệp ở mục "Tệp, văn bản đã giao" của ghi chép chat claude.ai (hai kiểu viết thật trong hộp thư Drive)
    gc1 = ("# X\nTệp, văn bản đã giao: 2026.11.23. Chương trình buổi làm việc.docx; 2026.11.23. Kết luận của Chủ tịch.docx.\n\n"
           "Việc còn dở:\n- Bản cuối.docx chưa gửi")
    assert ten_tep_tu_ghi_chep(gc1) == ["2026.11.23. Chương trình buổi làm việc.docx", "2026.11.23. Kết luận của Chủ tịch.docx"]
    gc2 = ("Tệp, văn bản đã giao (thay các tệp trước):\n- 2026.12.01. Công văn trả lời hồ sơ axit nitric.docx (2 trang)\n"
           "- Ho so nop lai - GCN kinh doanh HNO3.zip\n- Nội dung (gửi Loan).docx\n\nBạn đã chốt: không")
    assert ten_tep_tu_ghi_chep(gc2) == ["2026.12.01. Công văn trả lời hồ sơ axit nitric.docx",
                                        "Ho so nop lai - GCN kinh doanh HNO3.zip", "Nội dung (gửi Loan).docx"], ten_tep_tu_ghi_chep(gc2)
    assert ten_tep_tu_ghi_chep("Tệp, văn bản đã giao:\n- Không có tệp; chỉ trả lời trong chat.") == []
    assert chuan_ten("2026.12.01. Công Văn  A (1).docx") == chuan_ten("2026.12.01. Công văn A.docx")
    nk = ("<!-- phien:c1111111 -->\n## 2026-12-01 09:00 · Chat claude.ai (Chrome) · c1111111\n**Đầu đề:** Trả lời HNO3\n\n" + gc2
          + "\n<!-- /phien:c1111111 -->\n<!-- phien:c2222222 -->\n## 2026-12-01 09:50 · Chat claude.ai (Chrome) · c2222222\n"
          "**Đầu đề:** Rà lại\n\nTệp, văn bản đã giao:\n- 2026.12.01. Công văn trả lời hồ sơ axit nitric.docx\n<!-- /phien:c2222222 -->\n"
          "<!-- phien:gaaaaaaa -->\n## 2026-12-01 10:00 · Claude Code trên web · gaaaaaaa\nTệp, văn bản đã giao: x.docx\n<!-- /phien:gaaaaaaa -->\n")
    mc = muc_chat_tu_nhat_ky(nk)
    assert [m[0] for m in mc] == ["c1111111", "c2222222"] and mc[0][2] == "Trả lời HNO3"
    ch = chon_tep_chat(mc, {})
    assert ch[chuan_ten("2026.12.01. Công văn trả lời hồ sơ axit nitric.docx")][0] == "c2222222"   # bản của ghi chép mới nhất
    assert len(ch) == 3
    ch2 = chon_tep_chat(mc, {"c2222222|" + chuan_ten("2026.12.01. Công văn trả lời hồ sơ axit nitric.docx"): {"trang_thai": "da_day"}})
    assert len(ch2) == 2
    assert slug_khong_dau("Hồ sơ nộp lại axit nitric, Đông Phố Mới") == "Ho-so-nop-lai-axit-nitric-Dong-Pho-Moi"
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _d:
        for _c in ("x/y", "AppData/z", "node_modules"):
            (Path(_d) / _c).mkdir(parents=True)
        (Path(_d) / "x/y/Bản Cuối (1).docx").write_bytes(b"1")
        (Path(_d) / "AppData/z/Bản cuối.docx").write_bytes(b"2")        # thư mục hệ thống: không tìm
        (Path(_d) / "x/khác.docx").write_bytes(b"3")
        (Path(_d) / "x" / HOP_THU_TEN).mkdir()
        _kq = {"thay": {}, "thu_muc": None}
        _quet_o_dia_tho({chuan_ten("Bản cuối.docx")}, 30, HOP_THU_TEN, _kq, goc_ds=[Path(_d)])
        _t = _kq["thay"].get(chuan_ten("Bản cuối.docx")) or []
        assert len(_t) == 1 and _t[0][0].endswith("Bản Cuối (1).docx") and len(_kq["thay"]) == 1, _kq
        assert _kq["thu_muc"] and _kq["thu_muc"].endswith(HOP_THU_TEN)
    # 0.5.7: văn bản đi mã vOffice (toàn chữ số) cũng mở thẳng trang xem-di-360-xem
    lm = botd.la_ma_van_ban_di
    assert lm("2969074") and lm("619E51D0F39F77B1E06348FE280ABD14") and lm("5f09e5c89c565bf0e06338fe280ada3d")
    assert not lm("") and not lm(None) and not lm("12") and not lm("vb-khong-so") and not lm("619E51D0F39F")
    assert not botd._EGOV_KHONG_TIM_DANH_SACH["bat"]
    k = lambda vb: botd.lay_lui_thu_tu(vb, uu)
    qd = {"so_ky_hieu": "8/QĐ-SCT", "ngay_ban_hanh": "01/01/2025", "trich_yeu": "Về việc phê duyệt kế hoạch"}
    cv = {"so_ky_hieu": "12406/UBND-XD", "ngay_ban_hanh": "30/11/2026", "trich_yeu": "Về hạ tầng"}
    assert k(qd) < k(cv) < k({"so_ky_hieu": "1/GM-SCT", "ngay_ban_hanh": "01/12/2026", "trich_yeu": "Giấy mời họp"})
    assert botd.lay_lui_cua_may("a|b", None) and botd.lay_lui_cua_may("a|b", (1, 0))
    ks = [f"{i}/SCT-CN|01/12/2026" for i in range(400)]
    a = [k for k in ks if botd.lay_lui_cua_may(k, (2, 0))]
    b = [k for k in ks if botd.lay_lui_cua_may(k, (2, 1))]
    assert not set(a) & set(b) and len(a) + len(b) == 400 and 120 < len(a) < 280, len(a)
    assert abs(gio_con_lai_dem(datetime(2026, 10, 30, 22, 15)) - 7.25) < 1e-6
    assert abs(gio_con_lai_dem(datetime(2026, 10, 31, 4, 30)) - 1.0) < 1e-6
    # phối hợp (11/11/2026): chỉ chạy theo lịch khi Bạn đã bật (phoi_hop_tu_dong), sau lượt việc sáng, trước 08:30
    sang = {"quet_luc": "2026-11-12T05:58", "viec_luc": "2026-11-12T05:52", "lich_ldao_luc": "2026-11-12T06:20",
            "giu_phien_luc": "2026-11-12T07:01"}
    assert "phoi-hop" not in L(datetime(2026, 11, 12, 7, 30), sang)                          # chưa bật: không chạy
    assert "phoi-hop" in L(datetime(2026, 11, 12, 7, 30), {**sang, "phoi_hop_tu_dong": True})
    assert "phoi-hop" not in L(datetime(2026, 11, 12, 7, 30), {**sang, "phoi_hop_tu_dong": True,
                                                              "phoi_hop_luc": "2026-11-12T06:05"})
    assert "phoi-hop" not in L(datetime(2026, 11, 14, 7, 30), {**sang, "phoi_hop_tu_dong": True})   # thứ Bảy
    x = {"id": "w1", "content": "phối hợp góp ý", "deadLineDate": "2026-11-20T00:00:00",
         "documentApis": [{"id": "A" * 32, "symbol": "12/UBND-KT", "number": "99", "abridgment": "V/v  thử",
                           "documentSentCompany": "UBND tỉnh", "publishTime": "2026-11-10T00:00:00"}],
         "userApis": [{"fullName": "Lê Quang Trung", "followRoleName": "Xử lý chính"},
                      {"fullName": "Trần Trọng Trang", "followRoleName": "Phối hợp"}]}
    v = botd._ph_viec(x)
    assert (v["so"], v["so_den"], v["ngay"], v["trich_yeu"], v["xu_ly_chinh"], v["han"]) == \
        ("12/UBND-KT", "99", "10/11/2026", "V/v thử", "Lê Quang Trung", "20/11/2026"), v
    assert "| 12/UBND-KT |" in botd._ph_md([{**v, "ket_qua": "da-hoan-thanh"}], "2026-11-11")
    # bộ đọc egov1: nhận cột theo tiêu đề đúng như ảnh chụp danh sách Văn bản đến (29/10/2026)
    cot = botd._egov_anh_xa_cot(["STT", "Cấp độ", "Trích yếu", "Số ký hiệu", "Ngày Ban Hành", "Ngày Nhận",
                                 "Trạng thái", "Cơ quan ban hành", "Người Ký", "Độ mật", "Nguồn văn bản", ""])
    assert cot == {"do_khan": 1, "trich_yeu": 2, "so": 3, "ngay": 4, "ngay_nhan": 5, "trang_thai": 6,
                   "don_vi": 7, "nguoi_ky": 8, "do_mat": 9, "nguon_vb": 10}, cot
    assert botd._egov_la_mat({"do_mat": "Mật"}) and not botd._egov_la_mat({"do_mat": "thường"})
    assert botd._la_viec_cho({"trang_thai": "Chưa xử lý"}) and not botd._la_viec_cho({"trang_thai": "Đã xử lý"})
    yc = {"loai": "lay", "yeu_cau": "5511/SCT-CN; tiêu chí lựa chọn chủ đầu tư", "ngay": 60}
    so, tu_khoa = botd._tach_yeu_cau(yc["yeu_cau"])
    assert so and tu_khoa, (so, tu_khoa)
    # hai máy song song (0.4.22)
    assert gop_moc({"viec_luc": "2026-11-16T05:54"}, {"viec_luc": "2026-11-16T05:52", "quet_luc": "2026-11-16T06:10",
                                                       "phoi_hop_tu_dong": True}) \
        == {"quet_luc": "2026-11-16T06:10", "phoi_hop_tu_dong": True}
    assert gop_moc({"quet_luc": "2026-11-16T06:10"}, {}) == {}
    # 19/11/2026: ô Phối hợp chỉ bấm việc trong danh sách duyệt; không có danh sách thì không bấm việc nào
    assert not botd._ph_duoc_bam("id-1", "8888/STC-TĐ", None) and not botd._ph_duoc_bam("id-1", "8888/STC-TĐ", set())
    assert botd._ph_duoc_bam("id-1", "8888/STC-TĐ", {"id-1"}) and botd._ph_duoc_bam("id-2", "7749/CAT", {"7749/CAT"})
    assert not botd._ph_duoc_bam("id-3", "", {"id-1", ""}) and not botd._ph_duoc_bam("", "", {""})
    t0 = datetime(2026, 11, 16, 6, 0)
    so = {"dang": {"quet": {"may": "A", "luc": "2026-11-16T05:55"}, "lay-lui": {"may": "A", "luc": "2026-11-15T22:20"}}}
    assert not duoc_nhan(so, "B", "quet", t0) and duoc_nhan(so, "A", "quet", t0) and duoc_nhan(so, "B", "viec", t0)
    assert duoc_nhan(so, "B", "quet", datetime(2026, 11, 16, 9, 0))                  # máy A chết quá 3 giờ
    assert not duoc_nhan(so, "B", "lay-lui", t0) and duoc_nhan(so, "B", "lay-lui", datetime(2026, 11, 16, 13, 30))   # 0.5.5: 15 giờ
    assert L(datetime(2026, 11, 16, 6, 30), {"giu_phien_luc": "2026-11-16T06:01", **gop_moc({}, {
        "viec_luc": "2026-11-16T05:54", "quet_luc": "2026-11-16T06:10"})}) == []      # máy B bật sau: không làm lại
    # 0.5.3, 0.5.4 (03/12/2026): tệp gốc dưới theo-doi/ sang kho riêng tư, chọn kho theo dung lượng; chữ, inbox/, du-thao/ ở lại.
    GB = 1024 * 1024
    assert botd.ten_kho_goc(1) == "kho-van-ban-sct" and botd.ten_kho_goc(3) == "kho-van-ban-sct-3"
    assert botd.chon_kho_goc([])[0] == "" and botd.chon_kho_goc([("kho-van-ban-sct", False, 0)])[0] == ""
    assert botd.chon_kho_goc([("kho-van-ban-sct", True, 0)]) == ("kho-van-ban-sct", "")
    assert botd.chon_kho_goc([("kho-van-ban-sct", True, 4 * GB), ("kho-van-ban-sct-2", True, 1 * GB)]) == ("kho-van-ban-sct-2", "")
    k, nhan = botd.chon_kho_goc([("kho-van-ban-sct", True, 4 * GB)])
    assert k == "kho-van-ban-sct" and "kho-van-ban-sct-2" in nhan, (k, nhan)
    k, nhan = botd.chon_kho_goc([("kho-van-ban-sct", True, 5 * GB), ("kho-van-ban-sct-2", True, 5 * GB)])
    assert k == "" and "kho-van-ban-sct-3" in nhan, (k, nhan)
    assert botd.chon_kho_goc([("kho-van-ban-sct", True, 5 * GB), ("kho-van-ban-sct-2", None, 0)])[0] == ""
    assert botd.la_tep_goc("vlncn-laocai", "theo-doi/2026/7803_SCT-CN.PDF") and botd.la_tep_goc("vlncn-laocai", "theo-doi/yeu-cau/a%20b/x__dk1.docx")
    assert not botd.la_tep_goc("vlncn-laocai", "theo-doi/2026/7803_SCT-CN.md") and not botd.la_tep_goc("vlncn-laocai", "inbox/6674_GP-SCT.pdf")
    assert not botd.la_tep_goc("vlncn-laocai", "du-thao/x/kem-theo/a.pdf") and not botd.la_tep_goc("ccn-laocai", "theo-doi/2026/a.pdf")
    assert not botd.la_tep_goc("vlncn-laocai", "theo-doi/man-hinh/x/1.jpg") and not botd.la_tep_goc("vlncn-laocai", "theo-doi/danh-muc-2026.json")
    da_goi, cay, gh_cu, cfg_cu, kich_co = [], [], botd.gh, botd.doc_config, {"kb": 100}

    def _gh_gia(method, url, body=None, token=None):
        duoi = url.split("/repos/Trangsct/")[-1]
        da_goi.append((method, duoi))
        if method == "GET" and duoi == "kho-van-ban-sct":
            return {"private": True, "size": kich_co["kb"]}
        if method == "GET" and duoi.startswith("kho-van-ban-sct-"):
            return None
        if method == "PUT" and duoi.startswith("kho-van-ban-sct/") and "hong" in url:
            raise RuntimeError("GitHub 403: b'Resource not accessible'")
        if "/git/blobs" in url:
            return {"sha": "b"}
        if "/git/ref/heads" in url:
            return {"object": {"sha": "c"}}
        if "/git/commits/" in url:
            return {"tree": {"sha": "t"}}
        if url.endswith("/git/trees"):
            if duoi.startswith("kho-van-ban-sct/") and any("hong" in x["path"] for x in body["tree"]):
                raise RuntimeError("GitHub 403: b'Resource not accessible'")
            cay.append((duoi.split("/")[0], sorted(x["path"] for x in body["tree"])))
            return {"sha": "t2"}
        return {"sha": "x", "content": {"sha": "x"}}
    try:
        botd.gh, botd.doc_config = _gh_gia, (lambda: {})
        botd._KHO_GOC_NHO.clear()
        botd.gh_ghi("vlncn-laocai", "theo-doi/2026/1_SCT-CN.pdf", b"a", "thu", "t")
        assert da_goi[-1] == ("PUT", "kho-van-ban-sct/contents/theo-doi/2026/1_SCT-CN.pdf"), da_goi
        botd.gh_ghi("vlncn-laocai", "theo-doi/2026/1_SCT-CN.md", b"a", "thu", "t")
        assert da_goi[-1] == ("PUT", "vlncn-laocai/contents/theo-doi/2026/1_SCT-CN.md"), da_goi
        n = botd.gh_mot_commit("vlncn-laocai", {"theo-doi/2026/a.md": b"1", "theo-doi/2026/a.pdf": b"2",
                                                "theo-doi/danh-muc-2026.json": b"3", "theo-doi/2026/a__dk1.docx": b"4"}, "thu", "t")
        assert n == 4 and cay == [("kho-van-ban-sct", ["theo-doi/2026/a.pdf", "theo-doi/2026/a__dk1.docx"]),
                                  ("vlncn-laocai", ["theo-doi/2026/a.md", "theo-doi/danh-muc-2026.json"])], (n, cay)
        botd.gh_ghi("vlncn-laocai", "theo-doi/2026/hong.pdf", b"a", "thu", "t")          # kho tệp gốc ghi lỗi: về kho chính
        assert da_goi[-1] == ("PUT", "vlncn-laocai/contents/theo-doi/2026/hong.pdf") and botd.KHO_GOC_TT.get("ok") is False, da_goi
        botd.gh_ghi("vlncn-laocai", "theo-doi/2026/2_SCT-CN.pdf", b"a", "thu", "t")      # đang nhớ kết quả xấu: không thử lại ngay
        assert da_goi[-1] == ("PUT", "vlncn-laocai/contents/theo-doi/2026/2_SCT-CN.pdf"), da_goi
        botd._KHO_GOC_NHO.clear(); cay.clear()
        n = botd.gh_mot_commit("vlncn-laocai", {"theo-doi/2025/b.md": b"1", "theo-doi/2025/hong.pdf": b"2"}, "thu", "t",
                               goc_chi_kho_rieng=True)                                   # bê văn bản cũ: tệp gốc không rơi về kho chính
        assert n == 1 and cay == [("vlncn-laocai", ["theo-doi/2025/b.md"])], (n, cay)
        botd._KHO_GOC_NHO.clear(); cay.clear(); kich_co["kb"] = 5 * GB                   # kho đầy, chưa có kho kế
        n = botd.gh_mot_commit("vlncn-laocai", {"theo-doi/2025/c.md": b"1", "theo-doi/2025/c.pdf": b"2"}, "thu", "t",
                               goc_chi_kho_rieng=True)
        assert n == 1 and cay == [("vlncn-laocai", ["theo-doi/2025/c.md"])] and "kho-van-ban-sct-2" in botd.KHO_GOC_TT.get("ly_do", ""), (n, cay, botd.KHO_GOC_TT)
        botd._KHO_GOC_NHO.clear(); kich_co["kb"] = 100
        botd.doc_config = lambda: {"tep_goc_kho_rieng": False}                           # công tắc tắt trên máy
        botd.gh_ghi("vlncn-laocai", "theo-doi/2026/3_SCT-CN.pdf", b"a", "thu", "t")
        assert da_goi[-1] == ("PUT", "vlncn-laocai/contents/theo-doi/2026/3_SCT-CN.pdf"), da_goi
    finally:
        botd.gh, botd.doc_config = gh_cu, cfg_cu
        botd._KHO_GOC_NHO.clear()
        botd.KHO_GOC_TT.clear()
    import tempfile
    with tempfile.TemporaryDirectory() as tm_thu:                                        # tệp gốc trên máy chờ đẩy bù
        g = Path(tm_thu)
        (g / "2025").mkdir(); (g / "ghi-chu").mkdir()
        (g / "2025" / "12_SCT-CN.pdf").write_bytes(b"x"); (g / "2025" / "12_SCT-CN__dk1.docx").write_bytes(b"x")
        (g / "2025" / "rong.pdf").write_bytes(b""); (g / "2025" / "anh.jpg").write_bytes(b"x")
        (g / "ghi-chu" / "rieng.pdf").write_bytes(b"x")
        cho = [d for d, _ in botd.tep_goc_cho_day(g, {"theo-doi/2025/12_SCT-CN__dk1.docx"})]
        assert cho == ["theo-doi/2025/12_SCT-CN.pdf"], cho
    # 0.5.0 (22/11/2026): màn hình. Chỉ kiểm bước và điều kiện nhận, không bấm, không gõ.
    mh = nap_man_hinh()
    b = mh.kiem_buoc([{"lam": "chup"}, {"lam": "bam", "x": 640, "y": 300, "lan": 2}, {"lam": "go", "chu": "Sở Công Thương\n"},
                      {"lam": "phim", "phim": "ctrl+shift+s"}, {"lam": "cuon", "so": -3}, {"lam": "cho", "giay": 1.5},
                      {"lam": "cua-so", "tieu_de": "Google Drive"}, {"lam": "keo", "x": 10, "y": 10, "x2": 50, "y2": 60},
                      {"lam": "chup", "vung": [0, 0, 300, 200]}])
    assert [x["lam"] for x in b] == ["chup", "bam", "go", "phim", "cuon", "cho", "cua-so", "keo", "chup"], b
    assert b[1] == {"lam": "bam", "x": 640, "y": 300, "nut": "trai", "lan": 2}, b[1]
    assert mh.tach_to_hop("ctrl+shift+s") == [0x11, 0x10, 0x53] and mh.tach_to_hop("ctrl++") == [0x11, 0xBB]
    assert mh.tach_to_hop("alt+F4") == [0x12, 0x73] and mh.tach_to_hop("win+r") == [0x5B, 0x52]
    for sai in ([], [{"lam": "xoa-het"}], [{"lam": "bam", "x": 1, "y": 1}], [{"lam": "bam", "x": "a", "y": 5}],
                [{"lam": "go", "chu": ""}], [{"lam": "cho", "giay": 99}], [{"lam": "phim", "phim": "ctrl+khong-co"}],
                [{"lam": "chup"}] * (mh.TOI_DA_BUOC + 1), [{"lam": "cuon", "so": 0}], [{"lam": "bam", "x": True, "y": 9}]):
        try:
            mh.kiem_buoc(sai)
            raise AssertionError(f"lẽ ra phải từ chối {sai!r:.80}")
        except ValueError:
            pass
    assert "go 'abc' (3 ký tự)" == mh.mo_ta({"lam": "go", "chu": "abc"})
    yc = {"loai": "man-hinh", "buoc": [{"lam": "chup"}]}
    assert nhan_duoc_man_hinh(yc, "MAY-A", {}, giay_ranh=999).startswith("máy này chưa bật")
    assert nhan_duoc_man_hinh(yc, "MAY-A", {"man_hinh": "true"}, giay_ranh=999).startswith("máy này chưa bật")
    assert nhan_duoc_man_hinh(yc, "MAY-A", {"man_hinh": True}, giay_ranh=999) == ""
    assert nhan_duoc_man_hinh(yc, "MAY-A", {"man_hinh": True}, giay_ranh=10).startswith("Bạn đang dùng máy")
    assert nhan_duoc_man_hinh({**yc, "cho_ranh": 0}, "MAY-A", {"man_hinh": True}, giay_ranh=0) == ""
    assert nhan_duoc_man_hinh({**yc, "tren_may": "MAY-B"}, "may-a", {"man_hinh": True}, giay_ranh=999) == "dành cho máy MAY-B"
    assert nhan_duoc_man_hinh({**yc, "tren_may": "MAY-A"}, "may-a", {"man_hinh": True}, giay_ranh=999) == ""
    # 0.5.1: hạn dùng, chờ rời máy, mo-web
    from datetime import timezone
    vn = timezone(timedelta(hours=7))
    t = datetime(2026, 11, 22, 10, 0, tzinfo=vn)
    assert not qua_han({}, t) and not qua_han({"het_han": "2026-11-22T10:05:00+07:00"}, t)
    assert qua_han({"het_han": "2026-11-22T02:59:00Z"}, t) and not qua_han({"het_han": "2026-11-22T03:01:00Z"}, t)
    assert qua_han({"het_han": "hom-qua"}, t)
    cu = {**yc, "het_han": "2020-01-01T00:00:00+07:00"}
    assert nhan_duoc_man_hinh(cu, "MAY-A", {"man_hinh": True}, giay_ranh=0) == ""      # quá hạn: nhận để ghi lỗi
    try:
        lam_man_hinh(None, cu)
        raise AssertionError("yêu cầu quá hạn lẽ ra phải bị từ chối")
    except RuntimeError as e:
        assert "quá hạn" in str(e)
    _hoan_man_hinh["can"] = None
    assert nhan_duoc_man_hinh(yc, "MAY-A", {"man_hinh": True}, giay_ranh=5).startswith("Bạn đang dùng máy")
    assert _hoan_man_hinh["can"] == MAN_HINH_CHO_RANH
    _hoan_man_hinh["can"] = None
    assert mh.kiem_buoc([{"lam": "mo-web", "url": "https://drive.google.com/drive/computers"}])[0]["url"].startswith("https://")
    for sai in ("file:///C:/Windows/system32/cmd.exe", "javascript:alert(1)", "https://a b", "C:\\x.exe"):
        try:
            mh.kiem_buoc([{"lam": "mo-web", "url": sai}])
            raise AssertionError(f"lẽ ra phải từ chối {sai}")
        except ValueError:
            pass
    ghi_trang_thai(chay_thu_luc=datetime.now().isoformat(timespec="minutes"))
    don_log()
    print("CHAY THU OK: nạp bot, cổng egov1, lịch, phân tích yêu cầu, màn hình, ghi trạng thái, dọn log.")
    return 0


# ---------------------------------------------------------------- token GitHub hỏng (0.5.10, 06/12/2026)
# Vụ 05/12/2026: Bạn tạo lại (regenerate) các token lúc 10:52, token cũ trong config.json chết; TAY ghi khoảng 500 traceback
# "GitHub 401" mỗi ngày suốt hai ngày mà không ai biết: telegram_chat_id trống (nay cảnh báo qua Gmail), nhịp tim không lên được kho, và TAY chỉ đọc
# token lúc khởi động nên dán token mới vào config.json cũng chưa ăn.
# Nay đầu mỗi vòng: (1) config.json có token khác thì nạp luôn, không cần khởi động lại; (2) thử một lệnh GitHub nhẹ;
# hỏng (401/403, hoặc không thấy kho việc) thì chỉ giữ phiên egov1 (việc trên máy), bỏ phần cần kho, ghi một dòng log
# thay cho traceback, báo Gmail (không có thì Telegram) + thông báo Windows mỗi BAO_TOKEN_HONG_GIO giờ; thông lại báo một lần.
BAO_TOKEN_HONG_GIO = 6
HUONG_DAN_TOKEN = ("Lấy token mới tại github.com/settings/personal-access-tokens (quyền Contents đọc ghi cho "
                   f"{KHO_MA}, {KHO_VIEC}) rồi chạy cai-tay.bat hoặc sửa github_token trong config.json; "
                   "TAY tự nạp ở vòng sau, không cần khởi động lại.")


def _canh_bao(botd, tieu_de, noi_dung):
    if hasattr(botd, "canh_bao"):
        return botd.canh_bao(tieu_de, noi_dung)
    botd.telegram(f"{tieu_de}: {noi_dung}")
    return False


def kiem_token(botd, gh, chuong, may: str) -> bool:
    """Trả True nếu token dùng được (hoặc chỉ mất mạng: để vòng chạy như cũ), False nếu token hỏng."""
    moi = (botd.doc_config().get("github_token") or "").strip()
    if moi and moi != gh.token:
        gh.token = moi
        if chuong is not None:
            chuong.token, chuong.etag = moi, None
        log("Đã nạp github_token mới từ config.json.")
    ly_do = ""
    try:
        if gh.api("GET", f"https://api.github.com/repos/{OWNER}/{KHO_VIEC}") is None:
            ly_do = f"token không thấy kho {KHO_VIEC} (thiếu quyền kho)"
    except RuntimeError as e:
        m = re.match(r"GitHub (401|403)\b", str(e))
        if not m:
            return True
        ly_do = "GitHub 401: token sai hoặc đã bị tạo lại, hết hạn" if m.group(1) == "401" else "GitHub 403: token thiếu quyền"
    except Exception:
        return True                                  # mất mạng: không phải lỗi token
    tt = doc_trang_thai()
    bay_gio = datetime.now()
    if not ly_do:
        if tt.get("token_hong_tu"):
            log(f"Token GitHub dùng lại được (hỏng từ {tt['token_hong_tu']}).")
            _canh_bao(botd, f"TAY {may}: token GitHub đã dùng lại được", f"Hỏng từ {tt['token_hong_tu']}, nay đã thông.")
            ghi_trang_thai(token_hong_tu="", token_bao_luc="")
        return True
    tu = tt.get("token_hong_tu") or bay_gio.isoformat(timespec="minutes")
    if not tt.get("token_hong_tu"):
        ghi_trang_thai(token_hong_tu=tu)
        log(f"Token GitHub hỏng: {ly_do}. {HUONG_DAN_TOKEN}")
    else:
        log(f"Token GitHub vẫn hỏng (từ {tu}) - chỉ giữ phiên, bỏ phần cần kho.")
    try:
        bao_luc = datetime.fromisoformat(tt["token_bao_luc"]) if tt.get("token_bao_luc") else None
    except ValueError:
        bao_luc = None
    if bao_luc is None or bay_gio - bao_luc >= timedelta(hours=BAO_TOKEN_HONG_GIO):
        da_gui = _canh_bao(botd, f"TAY {may}: token GitHub hỏng",
                           f"{ly_do}, từ {tu}. Nhận việc, đẩy kết quả, tự cập nhật đều đang dừng.\n\n{HUONG_DAN_TOKEN}")
        if hasattr(botd, "thong_bao_windows"):
            # PowerShell bọc chuỗi trong nháy đơn: không dùng dấu nháy trong nội dung
            botd.thong_bao_windows("TAY: token GitHub hong", "Chay cai-tay.bat de nhap token moi. TAY dang dung nhan viec.")
        if not da_gui:
            log("  (Chưa gửi được Gmail: thêm gmail_gui, gmail_mat_khau_ung_dung vào config.json - xem cai-tay.bat.)")
        ghi_trang_thai(token_bao_luc=bay_gio.isoformat(timespec="minutes"))
    return False


def vong_khi_token_hong(botd, gh):
    """Token hỏng: chỉ làm việc thuần trên máy (giữ phiên egov1) để phiên không rơi thêm."""
    for loai, yc in viec_theo_lich(datetime.now(), doc_trang_thai()):
        if loai == "giu-phien":
            try:
                log("Theo lịch: giu-phien -> " + lam_viec(botd, gh, loai, yc, False))
            except Exception:
                log("LỖI giữ phiên:", traceback.format_exc())
    don_log()


def _thu_kiem_token():
    """Phép thử cho --chay-thu: không gọi mạng, giữ nguyên trạng thái token thật trên máy."""
    giu = {k: doc_trang_thai().get(k, "") for k in ("token_hong_tu", "token_bao_luc")}
    tin, toast = [], []

    class B:
        cfg = {"github_token": "moi", "telegram_token": "t", "telegram_chat_id": "1"}
        doc_config = lambda self: dict(self.cfg)
        canh_bao = lambda self, a, b: tin.append(f"{a}: {b}") or True
        thong_bao_windows = lambda self, a, b: toast.append(a)

    class G:
        token, loi, tra = "cu", None, {}

        def api(self, *a):
            if self.loi:
                raise self.loi
            return self.tra

    class C:
        token, etag = "cu", "x"

    b, g, c = B(), G(), C()
    try:
        ghi_trang_thai(token_hong_tu="", token_bao_luc="")
        assert kiem_token(b, g, c, "m") and g.token == c.token == "moi" and c.etag is None and not tin
        g.loi = RuntimeError("GitHub 401: b'Bad credentials'")
        assert not kiem_token(b, g, c, "m") and len(tin) == 1 and "401" in tin[0] and toast
        assert not kiem_token(b, g, c, "m") and len(tin) == 1                       # chưa đủ 6 giờ: không báo lại
        g.loi = RuntimeError("GitHub 500: b''")
        assert kiem_token(b, g, c, "m") and len(tin) == 1                           # lỗi khác: không coi là token hỏng
        g.loi = None
        assert kiem_token(b, g, c, "m") and len(tin) == 2 and "dùng lại" in tin[1]
        assert not doc_trang_thai().get("token_hong_tu")
        g.tra = None
        assert not kiem_token(b, g, c, "m") and "thiếu quyền kho" in tin[2]         # 404: token không thấy kho việc
    finally:
        ghi_trang_thai(**giu)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mot-lan", action="store_true")
    ap.add_argument("--chay-thu", action="store_true")
    a = ap.parse_args()
    botd = nap_bot()
    if a.chay_thu:
        return chay_thu(botd)
    token = botd.doc_config().get("github_token", "")
    if not token:
        log("Chưa có github_token trong config.json (chạy cai-tay.bat để nhập).")
        return 2
    may = socket.gethostname()
    gh = GitHub(botd, token)
    # một tiến trình duy nhất trên máy
    try:
        if (KHOA.exists() and time.time() - KHOA.stat().st_mtime < CHU_KY_PHUT * 60 * 2
                and KHOA.read_text().strip() not in (str(os.getpid()), os.environ.get("TAY_PID_CU", ""))):
            # Không thoát khi khóa là của chính tiến trình vừa os.execv. Trên Windows os.execv tạo tiến trình MỚI (PID khác)
            # nên truyền PID cũ qua biến môi trường TAY_PID_CU (vụ 05/11/2026: TAY 0.4.5 tự thoát sau khi nạp bot mới 14:10,
            # máy im tới khi lịch canh 30 phút gọi lại).
            log("TAY khác đang chạy (tay.lock còn mới) - thoát.")
            return 0
    except Exception:
        pass
    log(f"TAY {PHIEN_BAN} bắt đầu trên {may}, thư mục {ROOT}")
    chuong = Chuong(token)
    while True:
        try:
            KHOA.parent.mkdir(parents=True, exist_ok=True)
            KHOA.write_text(str(os.getpid()))
            if not kiem_token(botd, gh, chuong, may):
                vong_khi_token_hong(botd, gh)
            elif mot_vong(botd, gh, may):
                log("Mã đã đổi - khởi động lại.")
                os.environ["TAY_PID_CU"] = str(os.getpid())
                os.execv(sys.executable, [sys.executable] + sys.argv)
        except Exception:
            log("LỖI vòng lặp:", traceback.format_exc())
        if a.mot_lan:
            return 0
        het = time.time() + CHU_KY_PHUT * 60
        while time.time() < het:
            time.sleep(NGHE_GIAY)
            if chuong.rung():
                log("Chuông: hàng đợi yeu-cau/ vừa đổi, làm vòng mới ngay")
                break
            if nen_thu_lai_man_hinh():
                log("Bạn đã rời máy: làm yêu cầu màn hình đang chờ")
                break


if __name__ == "__main__":
    sys.exit(main())
