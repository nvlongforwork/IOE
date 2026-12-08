# IOE · Ruby School

Ứng dụng luyện thi IOE dạng trang web tĩnh, chạy bằng HTML, CSS và JavaScript.

## Cấu trúc

- `index.html`: các màn hình và thành phần giao diện.
- `css/tailwind.css`: CSS đã biên dịch, được trình duyệt tải trực tiếp.
- `css/styles.css`: các kiểu giao diện bổ sung.
- `js/app.js`: xử lý bài thi, chấm điểm và giao diện.
- `tailwind.config.cjs` và `css/tailwind.input.css`: cấu hình và nguồn để biên dịch lại CSS.
- `media/json/lop<lớp>/vong<vòng>/cd<chuyên đề>.json`: 140 bộ câu hỏi, chia từ lớn
  đến nhỏ theo lớp, vòng thi rồi chuyên đề (ví dụ `media/json/lop3/vong2/cd4.json`).
- `media/images/lop<lớp>/vong<vòng>/cd<chuyên đề>/`: ảnh minh họa của câu hỏi,
  chia cùng cách với câu hỏi. Ảnh dùng ở nhiều chuyên đề được nhân bản vào
  từng thư mục để mỗi chuyên đề là một bộ hoàn chỉnh.
- `media/audio/lop<lớp>/`: các MP3 dùng trong câu hỏi, chia theo lớp. Bản ghi
  dùng chung giữa các vòng của cùng một lớp chỉ lưu một lần; dùng chung giữa
  nhiều lớp thì nhân bản vào từng lớp. `sources.json` ghi nguồn gốc tải về.

Ứng dụng tải câu hỏi và tài nguyên qua đường dẫn từ thư mục gốc của website.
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

- `python3 scripts/verify_media.py` — kiểm ảnh và audio: mọi đường dẫn đều
  tồn tại và nằm trong `media/`.
- `python3 scripts/kiem_giai_thich.py` — kiểm phần giải thích của 27.808 câu.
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

`scripts/migrate_media.py` và `scripts/download_audio.py` ghi lại quy trình
chuyển đổi từ cấu trúc dữ liệu cũ.
