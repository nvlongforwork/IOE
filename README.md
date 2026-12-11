# IOE · Ruby School

Ứng dụng luyện thi IOE dạng trang web tĩnh, chạy bằng HTML, CSS và JavaScript.

## Cấu trúc

- `index.html`: các màn hình và thành phần giao diện.
- `css/tailwind.css`: CSS đã biên dịch, được trình duyệt tải trực tiếp.
- `css/styles.css`: các kiểu giao diện bổ sung.
- `js/app.js`: xử lý bài thi, chấm điểm và giao diện.
- `tailwind.config.cjs` và `css/tailwind.input.css`: cấu hình và nguồn để biên dịch lại CSS.
- [IOE-MEDIA](https://github.com/nvlongforwork/IOE-MEDIA): giữ toàn bộ thư mục
  `media/`, gồm 140 bộ JSON câu hỏi, ảnh, MP3 và `media/audio/sources.json`.
  `js/app.js` tải trực tiếp các file ở nhánh `main` qua `raw.githubusercontent.com`.
  Các đường dẫn `media/...` trong JSON vẫn giữ nguyên.

Ứng dụng cần kết nối Internet để tải câu hỏi, ảnh và audio từ repo media.
Để chạy trên máy, hãy dùng một máy chủ HTTP thay vì mở `index.html`
trực tiếp, ví dụ:

```bash
python -m http.server 8000
```

Sau đó mở `http://localhost:8000/`. Khi triển khai từ repository lên
Vercel, chỉ cần phục vụ thư mục gốc dưới dạng static site.

Khi sửa các lớp giao diện, chạy `npm install` rồi `npm run build:css` để tạo
lại `css/tailwind.css`. Bản triển khai chỉ cần phục vụ các tệp tĩnh, không
cần chạy npm trên máy chủ.

Font Awesome vẫn được tải từ CDN; tính năng lưu ảnh kết quả dùng html2canvas
và phông chữ dùng Google Fonts. CSS Tailwind được lưu trong repository và
không còn phụ thuộc CDN Tailwind khi chạy.

## Kiểm tra dữ liệu

Chạy hai lệnh sau mỗi khi thêm hoặc sửa nội dung:

- `IOE_MEDIA_ROOT=/duong/dan/IOE-MEDIA/media python3 scripts/verify_media.py`
  — kiểm mọi đường dẫn ảnh và audio trong repo media.
- `IOE_MEDIA_ROOT=/duong/dan/IOE-MEDIA/media python3 scripts/kiem_giai_thich.py`
  — kiểm phần giải thích của 27.808 câu.
  Thêm `--chi-tiet` để xem ví dụ, `--lop 5` để chỉ kiểm một khối. Thoát với
  mã 1 nếu có lỗi nên dùng được trong CI.

`scripts/kiem_giai_thich.py` bắt 16 kiểu sai, tất cả đều đã xảy ra thật
trong kho đề này: giải thích để trống hoặc chỉ chép lại đáp án; dùng lại
khuôn vòng vo kiểu "đáp án đúng vì nó phù hợp"; viết bằng tiếng Anh; câu
"hoàn chỉnh" mà vẫn còn ô trống; tách câu nhầm ở chữ viết tắt (`Mr.`,
`Mrs.`); số chữ cái hoặc số ô trống không khớp đáp án; giải thích kiểu câu
sắp xếp gắn nhầm vào câu không phải sắp xếp; tiền tố phương án (`C. `) lọt
vào giải thích hoặc vào đáp án của câu không có lựa chọn; nháy kép cong
không cân; và khuôn mới lặp trên 20 lần mà không chứa nội dung riêng của
câu nào.

Workflow CI tự clone IOE-MEDIA để chạy hai bộ kiểm. Khi thêm nội dung, hãy
chỉnh trong IOE-MEDIA rồi chạy bộ kiểm trước khi dùng trên app. Các script
`migrate_media.py` và `download_audio.py` chỉ ghi lại quá trình chuyển đổi cũ.
