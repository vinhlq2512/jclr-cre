# HUST Master's Thesis — LaTeX starter

Template không chính thức, được tự xây dựng dựa trên tài liệu công khai của Thư viện Đại học Bách khoa Hà Nội, dành cho luận văn thạc sĩ SoICT. Không phải bản LaTeX được HUST phê duyệt. Nội dung trong 6 chương là khung soạn thảo; không phải báo cáo kết quả đã được kiểm chứng.

## Bắt đầu

**Overleaf:** New Project → Upload Project → tải ZIP → chọn Main document là main.tex → Compiler: XeLaTeX → Recompile. Để tạo tóm tắt nộp riêng, chọn summary.tex làm Main document.

**macOS:** Cài MacTeX (hoặc BasicTeX với đủ packages), rồi chạy:
```bash
latexmk -xelatex main.tex
latexmk -xelatex summary.tex
# hoặc make all
```
VS Code: cài LaTeX Workshop và dùng recipe latexmk (XeLaTeX).

## Chỉnh sửa
- config.tex: tên đề tài theo quyết định giao chính thức, email HUST, mã học viên, khóa, tên/học hàm chính xác của hai GVHD và tháng/năm bảo vệ.
- main.tex: tùy chọn en/vi chỉ chuyển ngôn ngữ nhãn LaTeX; bìa theo mẫu tiếng Việt. Tiêu đề chương được cung cấp song ngữ, nhưng phần gợi ý nội dung/tiêu đề mục hiện viết bằng tiếng Anh; dịch khi viết bản tiếng Việt. Xác nhận với SoICT liệu luận văn tiếng Anh được chấp thuận.
- main.tex: oneside hoặc twoside (lề đối xứng). Khi in hai mặt, kiểm tra thêm trang trắng/chẵn-lẻ theo yêu cầu in.
- chapters/: nội dung theo từng chương, không sửa định dạng tại đây.
- references.bib: bổ sung metadata tài liệu đã kiểm chứng. ieeetr cho danh mục dạng số IEEE-style; nếu yêu cầu chi tiết IEEEtran, thay bằng IEEEtran trên hệ có gói tương ứng và đối chiếu định dạng Word.
- forms/: thêm biểu mẫu chính thức đã ký; xem README riêng.
- summary.tex: bản tóm tắt nộp lưu chiểu riêng theo các trường trong mẫu PDF của thư viện.
- figures/: hình minh họa. Bảng caption ở trên, hình caption ở dưới; tham chiếu tự động.

## Đối chiếu và lưu ý
- Nguồn chính: https://library.hust.edu.vn/sites/default/files/QUY%20%C4%90%E1%BB%8ANH%20H%C3%8CNH%20TH%E1%BB%A8C%20LU%E1%BA%ACN%20V%C4%82N%20V%C3%80%20M%E1%BA%AAU%20T%C3%93M%20T%E1%BA%AET.pdf
- Hướng dẫn lưu chiểu: https://library.hust.edu.vn/vi/node/1145
- Kế hoạch SoICT: https://soict.hust.edu.vn/ke-hoach-nop-ho-so-va-bao-ve-luan-van-cao-hoc-dot-thang-12-2026.html
- Mẫu tham khảo cộng đồng (không dùng source của tác giả): https://www.overleaf.com/latex/templates/thesis-template-for-hanoi-university-of-science-and-technology/nfpspdwmgjmz

| Hạng mục | Trong template |
|---|---|
| A4, 35mm trái, 25mm phải, trên/dưới 20mm | geometry; hỗ trợ mirror margins |
| Kiểu chữ | 13pt Times New Roman nếu được cài; fallback TeX Gyre Termes hoặc Liberation Serif gần tương đương |
| Giãn dòng | 1.15, lựa chọn triển khai gần mẫu; đối chiếu Style Normal trong file Word chính thức trước khi nộp |
| Bìa ngoài, bìa ký, trang giao đề tài | tái hiện bố cục PDF; 2 GVHD; trang giao đề tài placeholder phải thay bằng bản ký chính thức |
| Cảm ơn, tóm tắt, chữ ký | gộp 1 trang; kiểm tra không tràn khi điền nội dung thật |
| Chương/mục | chương mới, in hoa; 3 cấp gồm chương, section, subsection |
| Hình, bảng, phương trình | đánh số theo chương |
| Mục lục/danh mục | sinh tự động; phần đầu không đánh số hiện thị, nội dung từ 1 |
| Tài liệu tham khảo | numeric IEEE-style; cần kiểm tra lại chi tiết theo mẫu |
| Phụ lục | đặt sau tài liệu tham khảo theo mẫu mục lục PDF (danh sách mô tả trong PDF lại đặt trước tài liệu tham khảo); xác nhận với SoICT |
| Bìa cuối/gáy | trang trắng; in đóng quyển phải thực hiện riêng theo quy định |

Chưa xác minh trực tiếp style Word (SharePoint không đọc được qua tìm kiếm); PDF nguồn có bản biểu mẫu phát hành 28/04/2023. Cần đối chiếu lần cuối với giáo vụ và bản DOCX, đặc biệt khi có hai GVHD, ngôn ngữ, giãn dòng, mục lục, thứ tự phụ lục và tài liệu tham khảo. Không dùng số liệu ví dụ thay cho thực nghiệm.
