# CLAUDE.md

File hướng dẫn cho Claude Code khi làm việc với dự án này.

## Dự án là gì

Cổng thông tin **Khu, Cụm công nghiệp tỉnh Lào Cai** — một website tĩnh do Sở Công Thương tỉnh Lào Cai duy trì, dùng để:

- Tra cứu, hiển thị trên bản đồ 26 CCN đã thành lập + 32 CCN quy hoạch + 20 KCN quy hoạch 2030.
- Hiển thị thống kê (Chart.js), tin tức, văn bản pháp luật (PDF), chi tiết từng CCN.
- Cho cán bộ Sở chỉnh sửa dữ liệu qua **Netlify CMS** mà không cần biết code.

Production deploy: **https://www.congnghieplaocai.vn** (host kép Netlify + Vercel; Netlify để chạy git-gateway + Identity cho CMS, Vercel cho tốc độ tải public).

Người sở hữu / vận hành: **trangsct@gmail.com** (giao tiếp bằng tiếng Việt). Source code lưu tại `C:\Users\USER\OneDrive\Web KCN CCN` (OneDrive sync — cẩn thận xung đột file khi đang sync).

## Cấu trúc file chính

```
.
├── index.html              # SPA 1 trang ~233KB, chứa toàn bộ markup + section dạng tab
├── app.js                  # Logic ~110KB: map, charts, filter, popup, sidebar, PDF iframes
├── style.css               # CSS ~40KB
├── data.js                 # Dữ liệu fallback (TINH_INFO, HUYEN_LIST, biến global khởi tạo)
├── ccn-data.json           # Nguồn dữ liệu CHÍNH (CMS ghi vào) — CUM_CONG_NGHIEP, CCN_CHUA_DAU_TU, KHU_CONG_NGHIEP
├── ccn-polygons.json       # Polygon ranh giới CCN trên bản đồ
├── unit-details.json       # Chi tiết mở rộng từng CCN/KCN (mốc tọa độ, hộ ảnh hưởng, BC…) — nguồn cho trang chi tiết động trong SPA, key = slug
├── map-layers.json         # Cấu hình tile layer Leaflet
├── manifest.json + service-worker.js   # PWA (SW đang ở v36)
├── admin/
│   ├── index.html          # Netlify CMS entrypoint
│   └── config.yml          # Schema CMS (collections: ccn_hien_huu, …)
├── api/                    # Serverless trên Vercel (KHÔNG phải static)
│   ├── chat.js             # Vercel Edge Function: proxy gọi Google Gemini (free tier) cho chatbot. Endpoint POST /api/chat. Giữ GEMINI_API_KEY ở server.
│   └── chatbot-context.js  # Export CHATBOT_CONTEXT (~72KB) — cơ sở dữ liệu nhồi vào system prompt của Gemini
├── units/                  # 77 trang HTML TĨNH độc lập từng đơn vị (ccn-*.html, kcn-*.html) — bản SEO-friendly (meta/OG/canonical), nằm trong sitemap.xml; KHÔNG link từ nav SPA, tồn tại song song với trang chi tiết động
├── unit-files/             # Tài liệu riêng từng CCN (ccn-phu-thinh-4, ccn-bat-xat, …)
├── *.pdf                   # 6 file văn bản pháp luật (NĐ 32/2024, NĐ 35/2022, NQ 34, QĐ quy chế CCN…)
├── netlify.toml            # Build config Netlify (publish = ".")
└── vercel.json             # Header config cho service worker + manifest trên Vercel
```

## Công nghệ

- **Static site** thuần (HTML + CSS + JS), **không bundler**, không npm, không build step. Mở trực tiếp `index.html` là chạy được.
- **Leaflet 1.9.4** (CDN unpkg) cho bản đồ + popup tự né nav sticky.
- **Chart.js** (CDN) cho biểu đồ thống kê.
- **Netlify CMS + git-gateway + Netlify Identity** cho editorial workflow — biên tập sửa `ccn-data.json` rồi merge PR.
- **PWA** với service worker tự cache (đang ở **v36** — bump `CACHE_VERSION` mỗi khi đổi asset lõi).
- **Chatbot AI**: `api/chat.js` (Vercel Edge Function) proxy gọi **Google Gemini** — free tier. Danh sách `MODELS` thử lần lượt từ bản Flash cao nhất xuống (`gemini-3.8-flash` → 2.5-flash → 2.5-flash-lite làm lưới an toàn; 3.7 bị Google ngừng 10/10/2026, tự chuyển sang 3.8); bản chưa mở cho khóa API trả 404 thì tự bỏ qua, nên ra bản mới chỉ cần thêm một dòng vào đầu danh sách. Bạn chốt 03/9/2026: luôn ưu tiên bản Flash cao nhất, không dùng Pro. Context từ `api/chatbot-context.js`. Đây là phần serverless duy nhất, chỉ chạy trên Vercel.
- Host: **Netlify** (CMS, Identity) + **Vercel** (public domain chính + serverless `api/`).

## Quy ước

- **Không có bundler**: thêm script bằng thẻ `<script>` trong `index.html`, không import/export.
- **Mọi state ở biến global**: `CUM_CONG_NGHIEP`, `CCN_CHUA_DAU_TU`, `KHU_CONG_NGHIEP`, `THONG_KE`, `map`, `markers`, `charts` đều là biến toàn cục trong `app.js` / `data.js`. Khi thêm tính năng, theo pattern này — đừng đột ngột chuyển sang module ES.
- **2 nguồn dữ liệu**:
  - `data.js` nạp đồng bộ trước (giá trị mặc định / fallback nếu fetch fail).
  - `ccn-data.json` được fetch trong `DOMContentLoaded` rồi **ghi đè** lên biến global. Nguồn này là sự thật — CMS chỉ sửa file JSON.
  - Khi thêm trường mới: cập nhật cả `data.js` (fallback) + `ccn-data.json` (thật) + `admin/config.yml` (schema CMS) + chỗ render trong `app.js`.
- **PDF iframe**: dùng thuộc tính `data-pdf-src` thay vì `src` (browser sẽ không tự tải lúc parse HTML). JS xử lý sau DOMContentLoaded: desktop copy sang `src`, mobile thay bằng nút "Mở file PDF".
- **Service worker cache version**: bump `CACHE_VERSION` trong `service-worker.js` mỗi khi thay đổi asset chính, nếu không user sẽ thấy bản cũ. Chiến lược: **network-first cho HTML + JSON** (`index.html`, `ccn-data.json`, `unit-details.json`… luôn lấy bản mới), **cache-first cho asset tĩnh** (`app.js`, `data.js`, `style.css`, ảnh, font, PDF — chỉ thay khi đổi version). ⚠️ Vì logic render nằm trong `app.js` (cache-first), nếu sửa `app.js` mà QUÊN bump version thì user kẹt bản cũ dù JSON đã mới — đây là nguyên nhân điển hình của lỗi "Thông tin chi tiết đang được cập nhật" còn hiện trên production dù `unit-details.json` đã đủ dữ liệu. Khi bump version: SW mới activate → xóa cache cũ → `clients.claim()` → postMessage `sw-updated` → `index.html` tự `location.reload()`.
- **Popup Leaflet**:
  - `autoPanPaddingTopLeft` được tính ĐỘNG từ `#header.offsetHeight + #main-nav.offsetHeight + 20` (xem `updatePopupAutoPanPadding` trong app.js đầu file). Khi mở popup, page tự cuộn xuống để map full viewport (xử lý trong `map.on('popupopen')` của initMap).
  - z-index popup 950 > main-nav 900 > header 100.
  - `.leaflet-popup-content` có `max-height: 60vh; overflow-y: auto` (tránh clip ở viewport thấp).
- **XSS — luôn escape data từ CMS** (xem mục "Pattern bảo mật" bên dưới).
- **Ngôn ngữ**: toàn bộ UI, comment, commit message bằng **tiếng Việt**. Giữ phong cách này.
- **Commit message**: theo style hiện tại — câu mô tả ngắn gọn tiếng Việt, có lý do thay đổi. Xem `git log` để theo.

## Pattern bảo mật (đã áp dụng từ commit `108cc2c`)

- **`escapeHtml()`** ([app.js dòng cuối](app.js)) escape 5 ký tự `& < > " '` — dùng cho MỌI text từ `ccn-data.json` / `unit-details.json` render qua `innerHTML`.
- **Pattern click → trang chi tiết**: KHÔNG dùng `onclick="openUnitDetail('${slug}','${ten}')"` (rủi ro break attribute nếu `ten` có ký tự đặc biệt). Thay bằng:
  ```js
  // Markup
  `<div data-slug="${escapeHtml(slug)}" data-ten="${escapeHtml(ten)}">…</div>`
  // Handler — gắn 1 lần trên parent (event delegation), onclick = function (không nhân đôi khi re-render)
  container.onclick = function(e) {
      var target = e.target.closest('[data-slug]');
      if (target) openUnitDetail(target.dataset.slug, target.dataset.ten);
  };
  ```
- **Leaflet popup**: dùng `map.on('popupopen', ...)` + `e.popup.getElement().querySelector('[data-action="open-detail"]')` để gắn handler động cho mỗi popup.
- **URL trong attribute** (`href`, `src` từ CMS như `details.kml`, `vb.file`): bọc `escapeHtml()`.
- **`mailto:?subject=...`**: dùng `encodeURIComponent(...)` cho subject.
- **Demo "đúng chuẩn"**: 2 trường rủi ro cao nhất trong `openDetailModal` (ten header + moTa) set qua `textContent` thay vì `innerHTML`.
- **`details.gioiThieu` (unit-intro)** là TRƯỜNG HTML CÓ Ý ĐỒ — admin viết HTML markup. KHÔNG escape (sẽ phá format). Rủi ro thấp vì chỉ admin được sửa.

## Điểm yếu / việc đang treo

1. **Monolith file lớn**: `index.html` ~233KB và `app.js` ~110KB chứa tất cả section/tab/logic. Tìm/sửa khó. Đừng refactor toàn bộ — chỉ tách khi user yêu cầu rõ.
2. **2 nguồn dữ liệu trùng lặp**: `data.js` (fallback) và `ccn-data.json` (CMS) dễ lệch nhau. Khi sửa, nhớ đồng bộ cả hai.
3. **PDF nặng**: tổng ~32 MB PDF trong repo (NĐ 35/2022 ~8.6MB, bản đồ ~8MB, TT 14/2024 ~5.9MB…). Mỗi commit `git push` khá lâu trên mạng yếu. Không tự ý xóa — đây là văn bản pháp luật bắt buộc public.
4. **OneDrive sync**: làm việc trực tiếp trong thư mục OneDrive đang đồng bộ. Tránh đổi tên file lớn liên tục hoặc viết hàng loạt — dễ gây race với OneDrive client.
5. **Service worker cache**: nếu quên bump version, user sẽ giữ bản cũ rất lâu — đặc biệt trên mobile. Khi user phàn nàn "tôi không thấy thay đổi", hỏi họ DevTools → Application → Service Workers → Unregister → reload.
6. **🎯 ĐỘ CHÍNH XÁC TỌA ĐỘ KHU/CỤM TRÊN BẢN ĐỒ** — vấn đề lớn đang treo, xem mục "Việc dài hạn" bên dưới.

## Việc dài hạn

### A. Độ chính xác tọa độ KCN/CCN — workflow KML chuẩn

**Hiện trạng (cập nhật 7/2026)**: `ccn-polygons.json` được sinh từ bộ ranh giới TỔNG HỢP `unit-files/_tong-hop/ranh-gioi-kcn-ccn.kml` (giải nén từ `Ranh_gioi_KCN_CCN_Lao_Cai.kmz` — Sở tổng hợp từ QĐ thành lập, hồ sơ quy hoạch và báo cáo xã/phường, kèm bảng tọa độ VN-2000 `Toa_do_KCN_CCN_Lao_Cai_sapxep.xlsx`). Tổng **57 ranh giới** (16 KCN + 41 CCN), trong đó 27 là ranh TẠM (`is_approx: true` — trích KMZ/CAD 2025 hoặc báo cáo chờ hồ sơ gốc, vẽ NÉT ĐỨT trên bản đồ chung). Chưa có ranh giới (hiển thị chấm cam): KCN Bắc Duyên Hải, Cốc Mỳ - Trịnh Tường, Bát Xát, Cam Đường, Thống Nhất, Đông Phố Mới + ~19 CCN. **Script sinh file: `python .claude/import-polygons-from-kmz.py`** (hỗ trợ `--dry-run`; META mapping ở đầu script; KHÔNG chạy script cũ `sync-polygons-from-kml.py` nữa — các KML lẻ trong `unit-files/` có thể lỗi thời so với bộ tổng hợp). Tên polygon trong `ccn-polygons.json` là tên ĐẦY ĐỦ trùng `ten` trong `ccn-data.json` (để bản đồ chung merge được mô tả và slugify ra trang chi tiết). Tab **"🗺️ Bản đồ chung KCN–CCN"** (`data-tab="ccnranhgioi"`) đã khôi phục trên nav từ 7/2026: polygon chuẩn = nét liền, ranh tạm = nét đứt, chưa có tọa độ = chấm cam.

**Workflow chuẩn của Sở** (đã thiết lập từ CCN Thống Nhất 1):
1. Cán bộ nhận "Bảng tọa độ ranh giới CCN.docx" từ QĐ thành lập (hệ **VN-2000 / TM-3** — kinh tuyến trục 104°45' cho phía Tây tỉnh, 105°00' cho phía Đông).
2. Mở Google Earth Pro → tạo placemark từng mốc + Polygon → File > Save Place As → KML.
3. Đặt vào `unit-files/ccn-<slug>/ranh-gioi.kml` (đây là chuẩn vàng).
4. Đặt thêm `ranh-gioi.kmz` (Google Earth tự tạo) + bản scan QĐ (`qd-XXX.pdf`) cùng folder để truy vết.
5. Chạy `python .claude/sync-polygons-from-kml.py` để tự ghi polygon vào `ccn-polygons.json` với `is_approx: false` + field `source` trỏ về KML.
6. Bump SW version → commit → push.

**Script `.claude/sync-polygons-from-kml.py`**:
- Đọc tất cả `unit-files/*/ranh-gioi.kml` theo MAPPING slug→name (định nghĩa trong script).
- Convert KML lng,lat → JSON [lat, lng] (Leaflet dùng [lat, lng]).
- Hỗ trợ `--dry-run` để xem diff trước khi ghi.
- Khi thêm CCN mới có KML, chỉ cần thêm 1 dòng vào `MAPPING` ở đầu script.

**Nguồn dữ liệu để mở rộng**:
1. QĐ thành lập + bản đồ kèm theo cho 19 CCN đã thành lập còn lại + 32 CCN QH.
2. KCN: hiện chưa có folder nào trong `unit-files/`. Cần tạo `unit-files/kcn-<slug>/ranh-gioi.kml` theo cùng workflow.
3. Cổng `bando.laocai.gov.vn` (link đã có trong map) — kiểm tra WMS/WFS endpoint để overlay trực tiếp (xa hơn).
4. Cross-check Google Earth cho các CCN đang hoạt động (dễ thấy nhà xưởng trên ảnh vệ tinh) — tạo KML "tạm OK" với note `is_approx: true` nếu chưa có QĐ chính thức.

### B. Refactor monolith (low priority)
Khi muốn maintainability lâu dài: tách `app.js` thành các module nhỏ (map.js, render.js, modal.js, charts.js…). Cần build step. Hiện không cần.

## Khi user yêu cầu thay đổi dữ liệu CCN

- Thường họ sẽ sửa thẳng `ccn-data.json` hoặc `unit-details.json`.
- Nếu thêm CCN mới: cập nhật cả `ccn-data.json` + `ccn-polygons.json` (nếu có ranh giới) + có thể tạo folder `unit-files/ccn-<slug>/`.
- Nếu chỉ chỉnh con số, mô tả: chỉ cần sửa `ccn-data.json`.
- Nếu chỉnh tọa độ: xem mục "Việc dài hạn A" để hỏi nguồn dữ liệu chuẩn trước.

## Quy trình làm việc mỗi phiên (Bạn chốt 04/9/2026)

**Bạn chốt 29/10/2026: PR của kho này LUÔN merge ngay, không hỏi lại** ("luôn merge không cần hỏi lại tôi") — với điều
kiện máy ảo Windows (`thu-bo-cai-windows.yml`) và các kiểm tra khác đã xanh, không xung đột. Cùng quy tắc với skill-sct.

Bạn mở phiên chat mới với Claude Code và giao việc. Nguyên tắc:

1. **Việc nào làm được ngay thì làm ngay**, không hỏi lại, không chờ.
2. **Thiếu dữ liệu thì gọi bot vào Data360X lấy cho đủ** rồi mới làm, thay vì đoán hoặc để trống.
3. **Việc đọc hiểu, thẩm định, chốt câu chữ và cập nhật bộ plugin là của Claude bản cao nhất.** Các mô hình
   khác (Gemini, Mistral) chỉ làm phần cơ học: đọc chữ trong PDF, rút số liệu, tải tệp.
4. Kết quả trả cho Bạn: bản đã sửa **bôi đỏ từng chỗ** kèm bảng giải trình ngắn gọn vì sao sửa.

### Gọi bot lấy dữ liệu từ Data360X

| Cần gì | Làm thế nào |
|---|---|
| Văn bản mới của Phòng Công nghiệp | Actions của kho **vlncn-laocai** → **Quet Data360X (may co quan)** → Run workflow |
| Văn bản đi + đến để cập nhật plugin | Cùng workflow trên — mỗi lượt quét bot tự gom tri thức, xem `theo-doi/bao-cao/<ngày>.md` ở kho **vlncn-laocai** |
| Các văn bản mà một dự thảo viện dẫn | Actions của kho **vlncn-laocai** → **Tim van ban vien dan (may co quan)** |
| Soát một dự thảo | Thả tệp `.docx` vào `du-thao/` của kho **vlncn-laocai** |

### Gom tri thức cho các plugin (Bạn chốt 12/9/2026)

Mỗi lượt quét, ngoài giấy phép, bot xếp **mọi văn bản đi + đến** theo lĩnh vực của các plugin trong kho
`skill-sct` (bảng `LINH_VUC` đầu `scripts/bot-data360x.py`), tải văn bản quy phạm / chỉ đạo / hướng dẫn về
`theo-doi/` của kho riêng tư `vlncn-laocai` và ghi bản tin `theo-doi/bao-cao/<ngày>.md`. Giấy phép cá biệt
(số ký hiệu có `/GP-`, `/GCN-`, `/GXN-`, `/CC-`) vẫn đi đường cũ vào `inbox/`.

Thêm plugin mới hoặc đổi lĩnh vực theo dõi: sửa `LINH_VUC`, không phải sửa chỗ nào khác. Tắt bước này cho
một lượt chạy: `--khong-gom`; đổi trần số tệp mỗi lượt: `--gom-toi-da N` (mặc định 40).

⚠️ **Kho `ccn-laocai` là kho CÔNG KHAI** (mã nguồn trang web công bố ra Internet). Tuyệt đối không đặt dự
thảo nội bộ, danh sách cán bộ, hồ sơ chưa ban hành vào đây. Mọi hồ sơ dạng đó nằm ở kho riêng tư
`vlncn-laocai`, thư mục `du-thao/`.

Cổng Data360X chỉ phục vụ máy trong nước đã đăng nhập, nên hai workflow trên chạy trên **runner tại máy cơ
quan** (cài bằng `bot/cai-runner.bat`). Máy tắt thì lệnh nằm chờ, bật máy lên là chạy tiếp.

Đưa bot lên **máy mới** (laptop cá nhân): `bot/cai-laptop.bat` — một cú bấm gọi lần lượt cai-dat →
dang-nhap-lan-dau → cai-runner → quét 30 ngày (Bạn yêu cầu 29/9/2026, sau 11 ngày máy bàn cơ quan im lặng từ 18/9).
Cách tải file đó về máy: mục đầu `bot/HUONG-DAN-CAI-BOT.md`.

**Từ 10/10/2026 văn bản đi, đến nằm trên EGOV** (`egov1.laocai.gov.vn`, Bạn báo 21/10/2026), Data360X dừng ở
lượt quét 10/10. Bot EGOV làm hai bước: soi cấu trúc trang (`scripts/egov_soi.py`, `bot/soi-egov.bat` → kết quả ở
`vlncn-laocai/theo-doi/egov/soi/`), rồi viết bot thật từ kết quả soi, giữ nguyên đầu ra cũ. Chi tiết:
`bot/KE-HOACH-XAY-LAI.md` mục "Chuyển sang EGOV".
**Từ 29/10/2026 bot đọc EGOV** (`bot-data360x.py`, cổng mặc định egov1; `"he_thong": "data360x"` trong config.json
để quay lại): quét Văn bản đến/đi như cũ, thêm việc Chưa/Chờ/Đang xử lý → `vlncn-laocai/theo-doi/viec-cho-xu-ly/<ngày>/`
(thay vOffice), lượt đầu tự khảo sát cổng lên `theo-doi/egov/soi/<ngày-giờ>-bot/`. Văn bản có Độ mật khác "Thường"
không bao giờ tải, không đẩy lên GitHub. Sửa bộ đọc theo kết quả khảo sát: các hàm `_egov_*` trong `bot-data360x.py`.
Đường dẫn thật (ảnh Bạn gửi 29/10/2026): Văn bản đến `/document/xem-den-index?type=all`, Văn bản đi
`/document/xem-di-index?type=data360`, chi tiết `/document/xem-den-xem?documentId=…`, Quản lý nhiệm vụ `/work/unit/main/1`,
Tổng quan `/home/default/1`. Cổng lag: chờ "Đang tải dữ liệu…", 100 dòng/trang, Xuất Excel; nhiệm vụ → `nhiem-vu.md`.

**Bê văn bản cũ (Bạn yêu cầu 30/10/2026).** `bot-data360x.py --lay-lui [--tu-ngay 01/01/2025] [--gio 6.5]`: đi lùi trong tab
Tra cứu egov1, mở từng văn bản chưa có toàn văn trên kho vlncn-laocai, đẩy CHỮ lên `theo-doi/<năm ban hành>/` +
`danh-muc-<năm>.json` (40 văn bản một commit), tệp gốc cất trên máy (OneDrive "Kho van ban SCT" hoặc `<du-an>\kho-van-ban`,
không lên GitHub). Nhớ chỗ đã làm ở `bot-profile\lay-lui.json`; văn bản đến chưa đọc trong 30 ngày không mở. TAY 0.4.0 tự
chạy mỗi đêm 22:15–05:30; yêu cầu tay: `{"loai": "lay-lui", "tu_ngay": "01/01/2024"}` vào `yeu-cau/` kho vlncn-laocai.

**Bạn chốt 30/9/2026 — xây lại bộ công cụ theo `bot/KE-HOACH-XAY-LAI.md`.** Ba điều bắt buộc từ nay:
(1) mọi file trong `bot/` phải qua máy ảo Windows (`.github/workflows/thu-bo-cai-windows.yml`) trước khi
merge, không đưa Bạn chạy thử; (2) máy ở Lào Cai chỉ là "tay" chép văn bản, mọi đọc hiểu do Claude Routine
làm; (3) lượt quét online trên máy chủ GitHub đã chết hẳn (cổng Data360X timeout 29/9), không dùng lại.

## Lịch sử commit gần đây (để hiểu context)

```
e6a8143  fix: trang chi tiết KCN hiển thị tên đẹp + badge đúng (findUnitByName tra KHU_CONG_NGHIEP)
108cc2c  fix(security): vá lỗ hổng XSS qua innerHTML — escape toàn bộ dữ liệu CMS
7ce7481  feat: nút chuyển lớp Vệ tinh / Địa hình cho bản đồ KCN + CCN QH
f6b9624  feat: tắt banner gợi ý cài đặt PWA
d0ed26b  fix: popup bản đồ bị clip khi viewport thấp — tự cuộn + max-height 60vh
87fce98  chore: viết đầy đủ các chữ viết tắt KCN/CCN trên UI
bbc3707  fix: popup bản đồ bị che — autoPanPadding tính động theo header+nav
118064d  docs: thêm CLAUDE.md hướng dẫn cho AI agent
```

**TAY 0.4.20 (14/11/2026, Bạn: "nâng cấp cho bot ổn định trên máy tôi").** (1) `gh()` thử lại 3 lần khi lỗi mạng / GitHub 502–504
(vụ 11/11: một lần hết giờ bắt tay SSL làm hỏng cả yêu cầu lấy 8 giấy phép). (2) Văn bản ĐI có mã 32 ký tự mà chưa có đường dẫn:
`_egov_mo_va_tai_tep` mở thẳng `/document/xem-di-360-xem?documentId=<mã>` trước, không có tệp mới về cách tìm trên danh sách
(vụ 6674, 5763/GP-SCT "không thấy dòng … để mở chi tiết"). (3) Hàng đợi bỏ qua tệp `_*.json` và tệp không có `loai`.
(4) Lịch Lãnh đạo Sở: tệp đính kèm cất ở `bot-profile\ket-qua\lich-lanh-dao-tep\<ngày>` trên máy, kho chỉ nhận `lich.html` + `tep.json`.

**TAY 0.4.21 (15/11/2026, Bạn nhắc mục đích ban đầu: "tự động vào TOÀN BỘ văn bản đến và đi để đọc và cập nhật cho toàn bộ hệ thống plugin").**
Đo ngày 15/11: 14 ngày gần nhất chỉ 0/413 văn bản đi và 278/1251 văn bản đến có toàn văn. `dang_gom` nay tải MỌI văn bản đi, đến thuộc
lĩnh vực của một plugin (kể cả công văn vụ việc, giấy phép Sở cấp), chỉ bỏ giấy mời, mời thầu, lịch; trần 60 → 120 văn bản một lượt.
`mang_quy_dinh` (logic cũ) dùng để gắn nhãn **[quy định]** trong bản tin. Văn bản vụ việc chỉ đưa CHỮ lên kho (bản scan > 3 MB không đưa).
Quyết định 12/9/2026 "chỉ tải văn bản mang quy định" là lịch sử.


**TAY 0.4.22 (15/11/2026, Bạn chốt: "dùng song song cả 2 máy" — laptop và máy bàn cơ quan).** Hai máy cùng cài TAY, cùng tài khoản egov1
của Bạn. Việc theo lịch chia qua sổ chung `trang-thai/tay-lich.json` ở kho vlncn-laocai (`moc` = mốc đã làm, `dang` = máy đang làm, ghi bằng
sha nên chỉ một máy nhận; máy kia giữ quá 3 giờ — bê văn bản cũ 9 giờ — thì máy này nhận lại; không tới được GitHub thì làm như một máy).
Giữ phiên: máy nào giữ phiên máy ấy. Hàng đợi `yeu-cau/` vốn đã chia theo sha. Nhịp tim `trang-thai/tay.json` thêm `cac_may`.
Hàm thuần `gop_moc`, `duoc_nhan` có phép thử trong `--chay-thu`. Cài máy thứ hai: dòng PowerShell `cai-tay.bat` ở `bot/HUONG-DAN-CAI-BOT.md`.
Chưa kiểm trên cổng thật: egov1 có cho hai máy cùng đăng nhập một tài khoản hay không.

**TAY 0.4.23–0.4.24 (15–16/11/2026).** 0.4.23: `gh()` gửi lại khi GitHub 409 "is at … but expected" (nhánh main vừa có commit khác chen vào).
0.4.24: ô Phối hợp mỗi lượt tối đa `PHOI_HOP_MOI_LUOT` = 20 việc (đêm 15/11 một yêu cầu "chạy hết" 96 việc giữ máy 7,5 giờ, chặn hàng đợi
và việc theo lịch sáng); phần còn lại lượt sáng sau làm tiếp. Kết quả đêm 15/11: bấm 41/96, 50 việc "khong-con" (lọc ra 0 bản ghi — chưa
rõ là đã hết thật hay bộ lọc Số đến/Số văn bản của bot trượt; cần soi khi có lượt sau), 2 mật bỏ qua, 3 lỗi tải/bấm.

**TAY 0.4.25 (16/11/2026).** (1) `_gia_tri_do_mat`: ô "Độ mật" trống thì nhãn kế tiếp ("Mã định danh văn bản: -") không còn bị đọc thành
giá trị — 2 việc phối hợp đêm 15/11 bị bỏ nhầm là "mật" (Bạn nhắc: văn bản mật đi đường giấy, không có trên egov1; bộ lọc mật vẫn giữ làm
chốt chặn). (2) Yêu cầu mới `{"loai": "soi", "urls": ["https://egov1.laocai.gov.vn/..."], "mo_dong_dau": true, "bam_menu": true}`:
`soi_trang` mở trang egov1 (chỉ đọc), ghi HTML, chữ, ảnh, bảng, nút, lời gọi API → `theo-doi/egov/soi/<ten>/` để Claude viết bộ đọc cho
trang mới (Quản lý nhiệm vụ → Phụ trách `statustype=incharge`; Văn bản đi → Phối hợp `/work/unit/main/2?statustype=cooperate`).

**TAY 0.4.26 (16/11/2026, Bạn chốt: "luôn bấm kết thúc trong mục Phụ trách khi nhiệm vụ đã xong").** `ket_thuc_nhiem_vu` nhận ý kiến riêng
từng việc (`viec[i].y_kien`, không có thì dùng `y_kien` chung) để ghi số văn bản đi đã trả lời. Danh sách việc do kho vlncn-laocai tự ghi
(`scripts/khop_van_ban_di.yeu_cau_ket_thuc`): việc trong Sổ nhiệm vụ đã Xong mà còn nằm ở mục Phụ trách trên egov1.

**TAY 0.4.27 (16/11/2026).** Đọc tệp lớn từ GitHub (`gh_doc`, danh-muc-<năm>.json > 1 MB) đứt giữa chừng (`IncompleteRead`) thì đọc lại tối đa
4 lần; `gh()` cũng thử lại với `http.client.HTTPException` — lượt bê văn bản cũ giao lại đêm 15/11 hỏng vì lỗi này.

**TAY 0.4.28 (16/11/2026).** Ô Phối hợp: sổ `theo-doi/egov/phoi-hop/_khong-con.json` (kho vlncn-laocai) đếm số lượt một việc "lọc không ra"
(API `type=cooperate` vẫn liệt kê việc đã hoàn thành). Lọc không ra 2 lượt → bỏ hẳn; 1 lượt → xếp cuối, kiểm lại một lần; quy tắc
"3 việc đầu lọc không ra thì DỪNG" chỉ tính việc chưa từng gặp. Trước đó lượt sáng 16/11 kẹt ở 0/3 vì gặp lại đúng 3 việc cũ.

**TAY 0.4.29 (17/11/2026).** Yêu cầu mới `{"loai": "phoi-hop-vbdi"}`: `phoi_hop_van_ban_di` đọc ô Văn bản đi → Phối hợp
(`/work/unit/main/2?statustype=cooperate`), ghi bảng (số văn bản đến, số văn bản đi, ngày phát hành, trích yếu) vào
`theo-doi/egov/phoi-hop/<ngày>/van-ban-di/` kho vlncn-laocai. Mặc định CHỈ ĐỌC. Chỉ khi yêu cầu ghi `"bam": true` (Bạn đã đồng ý) mới
chọn từng dòng ĐÃ có số văn bản đi + ngày phát hành, bấm "Hoàn thành phối hợp" → "Đồng ý!", `toi_da` mặc định 1 việc/lượt, chụp ảnh từng bước,
lỗi một việc thì dừng cả lượt. Dòng chưa phát hành không bao giờ bấm.

**TAY 0.4.30 (19/11/2026, Bạn chốt sau vụ bot bấm "Hoàn thành phối hợp" cho 8888/STC-TĐ khi Phòng chưa góp ý).** `phoi_hop(..., chi_bam=…)`:
bot CHỈ bấm việc có id hoặc số ký hiệu trong `chi_bam` của yêu cầu (kho vlncn-laocai ghi: việc đã có văn bản đi của Sở trả lời, hoặc Bạn
nhắn đã xong). Không có `chi_bam` = không bấm việc nào (lượt theo lịch chỉ tải). Việc đã tải mà chưa được duyệt ghi `cho-duyet` và vào sổ
`theo-doi/egov/phoi-hop/_cho-duyet.json` — lượt sau không tải lại. Hàm thuần `_ph_duoc_bam` có phép thử trong `--chay-thu`.
KHÔNG ghi yêu cầu `phoi-hop` nào khi còn máy chạy bản dưới 0.4.30 (bản cũ không biết `chi_bam`, sẽ bấm hết).

**TAY 0.5.0 (22/11/2026, Bạn: "viết thêm công cụ điều khiển màn hình cho nó").** Lõi `tay/man_hinh.py` (chỉ ctypes + Pillow, không
pyautogui): chụp màn hình (thu về rộng 1568, dấu thập đỏ = chuột), bấm / bấm đúp / chuột phải, di, kéo, gõ Unicode (tiếng Việt không qua
Unikey), phím và tổ hợp (`ctrl+s`, `win+r`), cuộn, liệt kê và đưa cửa sổ lên trước. Tọa độ LUÔN theo ảnh chụp toàn màn hình.
Hai lối vào: (1) yêu cầu `{"loai": "man-hinh", "tren_may": "<tên máy>", "buoc": [...]}` trong `yeu-cau/` kho vlncn-laocai (bước và
khóa xem docstring `man_hinh.py`), kết quả ảnh + README.md vào `theo-doi/man-hinh/<ten>/`; sau mỗi yêu cầu màn hình TAY xem hàng đợi
mỗi 30 giây trong 15 phút để Claude làm tiếp từng nhịp chụp → bấm → chụp. (2) `tay/man_hinh_mcp.py`: máy chủ MCP stdio tự viết (không
cần gói `mcp`) cho Claude Code chạy trên máy: `claude mcp add --scope user man-hinh -- python D:\du-an\bot\man_hinh_mcp.py`.
CHỐT AN TOÀN: lối (1) TẮT cho tới khi Bạn tự ghi `"man_hinh": true` vào `bot-profile\config.json` của từng máy; chỉ làm khi Bạn đã rời
chuột, bàn phím `cho_ranh` giây (mặc định 60), không thì yêu cầu nằm `cho` (không làm lượt bê văn bản đêm phải nhường); màn khóa thì
không làm; kéo chuột lên GÓC TRÊN BÊN TRÁI là dừng khẩn (cả hai lối); bấm vào góc đó bị từ chối từ khâu kiểm bước. Tối đa 60 bước, gõ
4000 ký tự, chờ 30 giây mỗi bước. KHÔNG dùng để gõ mật khẩu, đăng nhập hộ, giải captcha, chuyển tiền, mở liên kết lạ.
`man_hinh.py`, `man_hinh_mcp.py` nằm cạnh `tay.py` và tự cập nhật như `tay.py` (`TEP_MA`); đổi `man_hinh.py` thì TAY khởi động lại.

**TAY 0.5.1 (22/11/2026, Bạn: TAY là "cánh tay, con mắt, con chuột, bàn phím" cho Claude trên máy VÀ Claude trên web).**
(1) CHUÔNG: giữa hai vòng 10 phút, cứ 20 giây `Chuong.rung()` hỏi `contents/yeu-cau` kho vlncn-laocai với `If-None-Match`; 304 không tính
giới hạn gọi API (đo 22/11: 3 lần hỏi tốn 1 lượt); đổi thì làm vòng mới ngay → mọi loại yêu cầu, không riêng màn hình, được nhận sau ~20 giây.
Bỏ chế độ "nhanh 15 phút" của 0.5.0. (2) `het_han` (ISO, có múi giờ) cho yêu cầu `man-hinh`: quá hạn thì nhận rồi ghi `loi` "quá hạn",
không bấm theo tọa độ của ảnh cũ. (3) Chờ Bạn rời máy mặc định 20 giây (Bạn hay ngồi ngay máy nhắn Claude trên web); đang chờ thì cứ 20
giây xem lại, Bạn rời máy là làm ngay. (4) Bước `mo-web` (chỉ http/https, `os.startfile`) — cả MCP (`mo_web`). (5) Ảnh qua hàng đợi là JPG
(nhẹ 3–5 lần; `"dinh_dang": "png"` nếu cần nét). (6) Nhịp tim `trang-thai/tay.json` (và `cac_may`) thêm `man_hinh`, `man_hinh_khoa`,
`ranh_giay` để Claude trên web chọn máy. Phía gửi: `scripts/tay_man_hinh.py` kho vlncn-laocai (`may`, `chup`, `gui`, `ket-qua`) — chỉ dùng git,
commit đúng một tệp lên main bằng `mktree --missing` (không nạp cả cây: kho có tên tệp Windows không cho, và clone `--filter=blob:none`).

**TAY 0.5.3–0.5.4 (03/12/2026, Bạn chốt cấu trúc mới: kho riêng tư + máy chủ MCP điều phối, bản gốc cũ phải xuất được ngay).**
Kho vlncn-laocai đã 1,9 GB (chữ chỉ ~130 MB). Tệp gốc (.pdf .doc .docx .xls .xlsx .ppt .pptx .rar .zip .7z) dưới `theo-doi/` được
`gh_ghi`, `gh_mot_commit` đưa sang kho RIÊNG TƯ chứa tệp gốc, giữ nguyên đường dẫn; chữ, `inbox/`, `du-thao/` ở lại. Chọn kho theo
dung lượng (`chon_kho_goc`, hàm thuần có phép thử): `kho-van-ban-sct`, rồi `-2`, `-3`…; kho đầu tiên dưới 3,5 GB; mọi kho đầy mà chưa
có kho kế thì dùng kho cuối tới 4,5 GB và báo "cần tạo kho <tên>" ở ô `kho_goc` của nhịp tim. Không có kho dùng được: tệp gốc lượt
quét ngày về vlncn-laocai như cũ (không mất tệp). 0.5.4: lượt bê văn bản cũ và lượt gom nay đẩy cả tệp gốc (≤ 40 MB) khi có kho tệp
gốc; riêng bê văn bản cũ dùng `goc_chi_kho_rieng=True` (không vào được kho tệp gốc thì tệp chỉ nằm trên máy, không làm phình kho chính).
`day_tep_goc` (yêu cầu `{"loai": "day-tep-goc", "phut": 30}`, và 15 phút đầu mỗi lượt bê văn bản cũ) đẩy bù tệp gốc đã cất ở OneDrive
"Kho van ban SCT" từ 30/10/2026; sổ `bot-profile\day-tep-goc.json`. Máy chủ sct-mcp tìm bản gốc theo cây tệp của các kho này (công cụ
`lay_tep_goc`). Tắt trên một máy: `"tep_goc_kho_rieng": false` trong config.json.

**TAY 0.5.5–0.5.6 (05/12/2026).** 0.5.5: hai máy chia đôi hàng bê văn bản cũ (`lay_lui_cua_may`, băm crc32 theo khóa),
cuối tuần chạy cả ban ngày 07:30–21:30, bot không nhường lượt bê cho yêu cầu `lay` tự sinh (`-van-ban-di.json`, `-bu-gp.json`);
thứ tự hàng đọc danh sách ưu tiên `uu-tien-lay.json` ở nhánh `chi-muc` kho vlncn-laocai (`scripts/uu_tien_lay.py`: dự thảo đang soạn
dẫn tới → việc còn mở → hồ sơ đang theo dõi → văn bản lĩnh vực dẫn tới). 0.5.6 (Bạn chốt 05/12/2026: "ưu tiên tải giấy phép, giấy
chứng nhận, quyết định, kế hoạch, thông báo, tờ trình, báo cáo trước, công văn sẽ lấy sau cùng"): `tang_loai` (hàm thuần) 0 GP/GCN/GXN ·
1 QĐ/KH/TB/TTr/BC · 2 loại khác · 3 công văn; `lay_lui_thu_tu` = (tầng loại, nhóm, thứ hạng, mới trước) — loại đứng TRƯỚC danh sách
ưu tiên; giấy mời, nhân sự, thi đua vẫn cuối cùng. Lượt gom hằng ngày cũng xếp theo tầng loại (chạm trần 120 thì công văn để lượt
sau). `bu_van_ban_di.py` (kho vlncn-laocai) KHÔNG đổi: công văn SCT-CN vẫn ở bậc 1 vì khâu tự đóng việc cần văn bản đi trả lời.
Chạy `tay.py --chay-thu` trên Linux sinh thư mục rác `tay/C:\du-an/…` — đã chặn trong `.gitignore`, đừng `git add -A` trước khi xóa.

**TAY 0.5.7 (06/12/2026, Bạn: "nhất trí, tiếp tục").** Đêm 05/12 lượt bê văn bản cũ mở 282, lấy 170, lỗi 112 — 86 lỗi là văn bản ĐI cũ
chuyển từ vOffice: mã guid toàn chữ số (vd 2969074 = 5667/QĐ-SCT) nên bot không mở thẳng (chỉ nhận mã 32 ký tự), đi tìm trên danh
sách, "không thấy dòng", ~50 giây mỗi văn bản. `la_ma_van_ban_di` (hàm thuần, có phép thử) nhận cả mã chữ số → mở thẳng
`/document/xem-di-360-xem?documentId=<mã>` (soi 22/11/2026: trang hiện đủ tệp). Trong lượt bê văn bản cũ (`_EGOV_KHONG_TIM_DANH_SACH`),
văn bản đi có mã mà trang không có tệp thì ghi lỗi, không tìm lại trên danh sách. `LAY_LUI_BO_DOC` 4 → 5: danh sách đọc lại và
văn bản lỗi các lượt trước được thử lại ngay đêm sau.

**TAY 0.5.8 (06/12/2026, Bạn: "làm công cụ ghi lịch sử antigravity").** Hook sổ bộ nhớ chung trên máy (`phien.py cuoi-luot`) không ghi
được mục nào từ 22/11/2026 → `ghi_lich_su_ide` (gọi mỗi vòng, tự giãn 30 phút): đọc `%USERPROFILE%\.claude\projects\*\*.jsonl` đã im
5 phút và đổi so với lần ghi trước (sổ `bot-profile\lich-su-ide.json`; lần đầu nạp 30 ngày, tối đa 40 phiên/lượt), tải thư mục skill
`bo-nho-chung-sct-vn` + `plugin.json` + `marketplace.json` của kho vlncn-laocai vào thư mục tạm, dựng mục bằng CHÍNH `phien.py` của sổ
(`doc_phien`, `muc_tu_phien`, `ghi_muc`, `dung_moi_nhat`, `tang_phien_ban` — một nguồn, sửa định dạng ở phien.py), đẩy MỘT commit
"bo-nho-chung: TAY <máy> ghi N phiên…" lên main. Mã mục = 8 ký tự đầu mã phiên nên hook và TAY cùng ghi cũng không trùng. Không nạp hộp
thư Google Drive (tệp bị chuyển trước khi commit chắc chắn). Hàm thuần `phien_ide_can_ghi` có phép thử. Tắt trên một máy:
`"lich_su_ide": false`; thư mục khác: `"lich_su_ide_thu_muc"` trong config.json. Lượt bê văn bản cũ chạy đêm giữ vòng lặp nên phiên đêm
được ghi khi lượt xong.

**TAY 0.5.9 (06/12/2026, Bạn: "từ nay tự động lưu file trong các phiên chat tới" và "cho bot thêm quyền đọc thư mục tất cả các ổ trên
tất cả các máy của tôi").** `ghi_lich_su_ide` đổi thành `so_chung_tren_may` (mỗi 30 phút): (1) phiên Claude Code trên máy như 0.5.8;
(2) ghi chép cuối phiên chat claude.ai trong thư mục Drive `Claude-bo-nho-chung` (TAY dò chỗ Google Drive cho máy tính đồng bộ về:
`~/My Drive`, `<ổ>:\My Drive`, `Drive của tôi`…; config `"hop_thu_drive"`) → nạp bằng `phien.nap_hop_thu` của sổ trên bản sao tạm, tệp
trên Drive để nguyên, tên đã nạp ghi `nhat-ky/da-nap-drive.txt`; (3) `day_tep_chat`: đọc mục "Tệp, văn bản đã giao" của các ghi chép chat
45 ngày gần đây (`ten_tep_tu_ghi_chep`, `muc_chat_tu_nhat_ky`, `chon_tep_chat` — hàm thuần có phép thử), `quet_o_dia` tìm ĐÚNG các tên đó trên
mọi ổ (cứng, rời, mạng; Tải xuống, Màn hình, Tài liệu, OneDrive trước; bỏ thư mục hệ thống `QUET_BO_QUA`; chỉ so tên, không mở tệp khác;
luồng riêng tối đa 15 phút, 3 giờ một lượt khi còn tệp chưa thấy), đẩy vào `du-thao/<YYYY.MM.DD>-chat-<đầu đề>/` kho vlncn-laocai kèm
README.md (commit "TAY <máy>: đẩy N tệp phiên chat…"). Một tên ở nhiều ghi chép chỉ đẩy theo ghi chép mới nhất; không thấy sau 7 ngày thì
thôi; tệp > 25 MB không đẩy. Sổ `bot-profile\tep-chat.json`; nhịp tim có `so_chung` (`hop_thu_drive`, `tep_chat_cho`). Tắt: `"tep_chat": false`,
`"hop_thu_drive": false`.

**Vercel dựng lại cả trang web mỗi lần sửa bot (phát hiện 19/11/2026, Vercel báo dùng 75% dung lượng 10 GB).** `.vercelignore` có dòng `.git`
nên bước `ignoreCommand` không còn kho git → `git rev-parse` lỗi → luôn dựng: mỗi bản TAY tạo 2 lượt dựng (preview + production) của toàn bộ
trang (~100 MB), 27 lượt trong 7 ngày. Đã bỏ dòng `.git` khỏi `.vercelignore`; `ignoreCommand` (≤ 256 ký tự) nay: có git thì so tệp đổi
(bỏ qua khi chỉ đổi `bot/`, `scripts/`, `tay/`, `docs/`, `.github/`, `.claude/`, `*.md`), không có git thì xét câu commit — bỏ qua khi bắt đầu
bằng "TAY ", "Bot ", "Ô ". **Commit sửa bot luôn bắt đầu bằng "TAY <phiên bản>:"**. Kiểm: sau khi merge một bản TAY, danh sách deployments của
dự án Vercel `deploy` phải ra CANCELED chứ không phải READY.
