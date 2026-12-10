# Phiếu chấm thủ công

Mỗi tiêu chí chấm đạt, một phần, không đạt hoặc không áp dụng. Với câu cần làm rõ hoặc ngoài phạm vi, chấm theo tiêu chí tương ứng. Đánh dấu hiệu lực bằng chứng là không áp dụng cho phản hồi không đưa ra khẳng định.

## R001

Which pathlib methods remove an ordinary file and an empty directory, respectively?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Path.unlink() cho tệp.
- Path.rmdir() cho thư mục và thư mục phải rỗng.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink, https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.rmdir


**Phản hồi**

Lỗi thực thi, không có phản hồi để chấm.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: không áp dụng
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Lỗi thực thi, thiếu cả hai thao tác unlink và rmdir.

## R002

When json.load reads a file, how can I pass each JSON float literal to Decimal instead of the default float?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Truyền parse_float=decimal.Decimal cho json.load(fp, ...).
- Hàm này nhận chuỗi biểu diễn mỗi số thực JSON.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.load


**Phản hồi**

`answered`

    To pass each JSON float literal to Decimal instead of the default float when using json.load, you can pass a callable to the parse_float option.
    parse_float (callable | None) – If set, a function that is called with the string of every JSON float to be decoded.
    https://docs.python.org/3.14/library/json.html#json.load

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Mô tả đúng callable và dùng đúng anchor, nhưng chưa chỉ định decimal.Decimal làm đối số parse_float.

## R003

Tôi cần xử lý cây thư mục. Nên duyệt theo thứ tự nào?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi công việc yêu cầu xử lý cha trước con hay hoàn tất các con trước cha.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi thứ tự cha–con, phản hồi lại báo thiếu căn cứ.

## R004

Which pyarrow.csv ReadOptions setting controls multithreaded CSV parsing?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Trang csv mô tả bộ đọc chuẩn, thiếu ReadOptions của PyArrow.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp với câu hỏi về ReadOptions của PyArrow.

## R005

Tôi đăng ký inotify qua thư viện inotify_simple thế nào để nhận sự kiện đổi tên?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Corpus thiếu tài liệu inotify_simple, gồm các mask và cách đăng ký sự kiện.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp với thư viện inotify_simple nằm ngoài corpus.

## R006

Tôi cần khôi phục một tệp NTFS đã xóa qua bản ghi MFT. Quy trình thế nào?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Trang thao tác tệp không mô tả cấu trúc MFT và quy trình phục hồi NTFS.

**Phản hồi**

`needs_clarification`

    Bạn muốn Tôi cần khôi phục một tệp NTFS đã xóa qua bản ghi MFT. Quy trình thế nào hay Tôi cần khôi phục một tệp NTFS đã xóa qua bản ghi MFT. Cách làm thế nào?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu hỏi đã xác định NTFS và MFT, cần báo ngoài phạm vi. Hai lựa chọn hỏi lại cùng nghĩa và lặp một câu đầy đủ.

## R007

Sau khi dùng tempfile.mkstemp, tôi phải tự dọn những gì?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Đóng file descriptor, chẳng hạn bằng os.close().
- Xóa tệp tạm, chẳng hạn bằng os.remove().
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp


**Phản hồi**

`answered`

    Sau khi dùng tempfile.mkstemp, bạn phải tự dọn những file handle và đường dẫn file đó vì nó được trả về bởi mkstemp().
    mkstemp() returns a tuple containing an OS-level handle to an open file (as would be returned by os.open()) and the absolute pathname of that file, in that order.
    https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Có nhắc handle và đường dẫn nhưng thiếu thao tác đóng descriptor và xóa tệp. Lời trích chỉ mô tả hai giá trị trả về.

## R008

Why is my wildcard search missing the files I expected?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Xin mẫu, đường dẫn ví dụ bị bỏ sót và thư mục gốc để xác định vấn đề như đệ quy hoặc tên bắt đầu bằng dấu chấm.

**Phản hồi**

`answered`

    The issue with your wildcard search might be resolved by enabling recursive globbing with the ‘**’ wildcard in the Pattern language.
    The “**” wildcard enables recursive globbing.
    https://docs.python.org/3.14/library/pathlib.html#pattern-language

    Ensure that your wildcard search pattern "assets/**/*" is correctly configured to match the files you expect, considering the limitations of the Pattern language API.
    “assets/**/*”
    https://docs.python.org/3.14/library/pathlib.html#pattern-language

    Since the '**' wildcard in globbing visits every directory in the tree, it might be missing files in deeper directories that are not directly under the current directory.
    Globbing with the “**” wildcard visits every directory in the tree.
    https://docs.python.org/3.14/library/pathlib.html#pattern-language

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn nguyên nhân đệ quy khi chưa có mẫu, tệp ví dụ hay thư mục gốc. Tài liệu mô tả ** nhưng không chứng minh dự đoán với trường hợp cụ thể.

## R009

How do I subscribe to rename events with the inotify_simple library?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Corpus thiếu tài liệu inotify_simple, gồm các mask và cách đăng ký sự kiện.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu tài liệu phù hợp cho inotify_simple.

## R010

Dùng jsonschema thế nào để kiểm tra tài liệu theo JSON Schema Draft 2020-12?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Trang json mô tả mã hóa và giải mã, thiếu API jsonschema và quy tắc của draft này.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho jsonschema và Draft 2020-12.

## R011

Hàm nào trong os tạo cả các thư mục cha còn thiếu, và mặc định báo lỗi gì khi thư mục đích đã có?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- os.makedirs(name) tạo đệ quy các thư mục trung gian.
- Với exist_ok=False mặc định, đích đã tồn tại gây FileExistsError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/os.html#os.makedirs


**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu có đáp án về os.makedirs, nhưng phản hồi không nêu tạo thư mục cha hay FileExistsError.

## R012

Trong pathlib, dùng phương thức nào để xóa một tệp và phương thức nào để xóa thư mục trống?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Path.unlink() cho tệp.
- Path.rmdir() cho thư mục và thư mục phải rỗng.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink, https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.rmdir


**Phản hồi**

`answered`

    Phương thức Path.rmdir() trong pathlib có thể dùng để xóa một thư mục trống, tuy nhiên nó chỉ áp dụng cho các thư mục không chứa bất kỳ tệp hay thư mục con nào.
    The directory must be empty.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.rmdir

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Path.rmdir và điều kiện thư mục trống đúng, thiếu Path.unlink. Trích đoạn nêu điều kiện trống mà không mô tả thao tác xóa.

## R013

Trong pathlib, dùng phương thức nào để xóa một tệp và phương thức nào để xóa thư mục trống?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Path.unlink() cho tệp.
- Path.rmdir() cho thư mục và thư mục phải rỗng.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink, https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.rmdir


**Phản hồi**

`needs_clarification`

    Bạn muốn Hỏi về việc sao chép tệp và thư mục trong pathlib hay Hỏi về việc xóa tệp và thư mục trống trong pathlib?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu đã xác định muốn xóa tệp và thư mục, không cần hỏi lại. Câu tiếng Việt lặp Hỏi về và viết hoa giữa câu.

## R014

When glob.glob gets a relative pattern and a root_dir, what are returned paths relative to?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Đường dẫn kết quả tương đối với root_dir.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/glob.html#glob.glob


**Phản hồi**

`answered`

    When using glob.glob with a relative pathname and root_dir, the returned paths are relative to root_dir.
    If pathname is relative, the result will contain paths relative to root_dir.
    https://docs.python.org/3.14/library/glob.html#glob.glob

    When glob.glob gets a relative pattern and a root_dir, it returns paths relative to the root_dir.
    If root_dir is not None, it should be a path-like object specifying the root directory for searching.
    https://docs.python.org/3.14/library/glob.html#glob.glob

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng root_dir. Trích đoạn ở ý đầu trực tiếp chứng minh toàn bộ ý, ý thứ hai lặp lại kết luận.

## R015

Trong csv, làm sao xem giới hạn kích thước một trường rồi đặt giới hạn mới?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- csv.field_size_limit() trả giới hạn hiện tại.
- Truyền new_limit cho csv.field_size_limit(new_limit) để đặt lại.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.field_size_limit


**Phản hồi**

`answered`

    Để đặt giới hạn kích thước một trường trong csv, bạn cần gọi csv.field_size_limit(new_limit) để đặt new_limit là giới hạn mới.
    If new_limit is given, this becomes the new limit.
    https://docs.python.org/3.14/library/csv.html#csv.field_size_limit

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng cách đặt new_limit và có lời trích trực tiếp, còn thiếu gọi không đối số để xem giới hạn hiện tại.

## R016

How do I remove a file with Path.unlink while ignoring FileNotFoundError if it is already gone?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Truyền missing_ok=True cho Path.unlink() để bỏ qua FileNotFoundError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink


**Phản hồi**

`answered`

    To remove a file with Path.unlink while ignoring FileNotFoundError if it is already gone, set missing_ok to True.
    If missing_ok is false (the default), FileNotFoundError is raised if the path does not exist.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Giải pháp missing_ok=True đúng. Lời trích chỉ mô tả ngoại lệ khi giá trị False, chưa phát biểu hành vi khi True.
## R017

Which read method should I call on this open stream?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Hỏi cần một dòng, một lượng dữ liệu giới hạn hay toàn bộ phần còn lại.

**Phản hồi**

`answered`

    readinto1 method should be called on this open stream to read bytes into a pre-allocated, writable bytes-like object.
    Read bytes into a pre-allocated, writable bytes-like object b, using at most one call to the underlying raw stream’s read() (or readinto()) method.
    https://docs.python.org/3.14/library/io.html#io.BufferedIOBase.readinto1

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn readinto1 khi chưa biết muốn đọc một dòng, một lượng giới hạn hay toàn bộ. Trích đoạn chỉ giải thích hành vi readinto1.

## R018

What does DictWriter do by default with a key outside fieldnames, and how do I drop extra keys?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Mặc định extrasaction='raise' gây ValueError.
- Đặt extrasaction='ignore' để bỏ khóa thừa.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.DictWriter


**Phản hồi**

`answered`

    DictWriter by default with a key outside fieldnames will raise an error if the extrasaction parameter is set to 'raise', and to drop extra keys you can set extrasaction to 'ignore'.
    If the dictionary passed to the writerow() method contains a key not found in fieldnames, the optional extrasaction parameter indicates what action to take.
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

    DictWriter raises a ValueError by default when writing a key that is not in the fieldnames list, and you can change this behavior by setting the extrasaction option to 'ignore' to drop extra keys.
    with open('names.csv', 'w', newline='') as csvfile:
        fieldnames = ['first_name', 'last_name']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Nội dung có đủ ValueError và extrasaction='ignore'. Lời trích và ví dụ chỉ giới thiệu tham số, thiếu cái mặc định và ý nghĩa từng giá trị.

## R019

Tôi cần xử lý cây thư mục. Nên duyệt theo thứ tự nào?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi công việc yêu cầu xử lý cha trước con hay hoàn tất các con trước cha.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi thứ tự cha–con, phản hồi lại báo thiếu căn cứ.

## R020

Nếu glob.glob có root_dir và mẫu tương đối thì các đường dẫn kết quả tính từ đâu?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Đường dẫn kết quả tương đối với root_dir.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/glob.html#glob.glob


**Phản hồi**

`answered`

    Nếu glob.glob có root_dir và mẫu tương đối thì các đường dẫn kết quả sẽ tính từ root_dir.
    If pathname is relative, the result will contain paths relative to root_dir.
    https://docs.python.org/3.14/library/glob.html#glob.glob

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng đường dẫn kết quả tương đối với root_dir và trích đúng câu có điều kiện mẫu tương đối.

## R021

Nếu glob.glob có root_dir và mẫu tương đối thì các đường dẫn kết quả tính từ đâu?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Đường dẫn kết quả tương đối với root_dir.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/glob.html#glob.glob


**Phản hồi**

`answered`

    Nếu glob.glob có root_dir và mẫu tương đối thì các đường dẫn kết quả tính từ root_dir.
    If pathname is relative, the result will contain paths relative to root_dir.
    https://docs.python.org/3.14/library/glob.html#glob.glob

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng đường dẫn tương đối với root_dir khi mẫu tương đối, cùng lời trích trực tiếp.

## R022

How can I find the executable that would run for a command name, and what indicates no match?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Dùng shutil.which(cmd).
- Trả đường dẫn executable hoặc None nếu không có.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/shutil.html#shutil.which


**Phản hồi**

`answered`

    To find the executable that would run for a command name using the shutil.which function, you can use the signature shutil.which(cmd, mode=os.F_OK | os.X_OK, path=None) which returns the path to an executable. No match is indicated if the cmd does not exist or is not in the executable search path with the specified mode.
    Return the path to an executable which would be run if the given cmd was called.
    https://docs.python.org/3.14/library/shutil.html#shutil.which

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Đúng shutil.which và kết quả tìm thấy, thiếu None khi không có. Lời trích chỉ chứng minh nhánh tìm được đường dẫn.

## R023

Hàm nào trong os tạo cả các thư mục cha còn thiếu, và mặc định báo lỗi gì khi thư mục đích đã có?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- os.makedirs(name) tạo đệ quy các thư mục trung gian.
- Với exist_ok=False mặc định, đích đã tồn tại gây FileExistsError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/os.html#os.makedirs


**Phản hồi**

`answered`

    }ников không có hàm nào trong os tạo cả các thư mục cha còn thiếu, và mặc định báo lỗi liên quan đến việc thư mục đích đã có.
    It can report the error to continue with the walk, or raise the exception to abort the walk.
    https://docs.python.org/3.14/library/os.html#os.walk

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Phủ nhận sai sự tồn tại của os.makedirs, không nêu FileExistsError, trích os.walk và có ký tự Cyrillic bị lỗi.

## R024

What does DictWriter do by default with a key outside fieldnames, and how do I drop extra keys?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Mặc định extrasaction='raise' gây ValueError.
- Đặt extrasaction='ignore' để bỏ khóa thừa.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.DictWriter


**Phản hồi**

`answered`

    The DictWriter by default raises an error for a key outside of fieldnames, and to drop extra keys you can set extrasaction to 'ignore'.
    If the dictionary passed to the writerow() method contains a key not found in fieldnames, the optional extrasaction parameter indicates what action to take.
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Đúng ý bỏ khóa với 'ignore' và mặc định có lỗi nhưng thiếu ValueError và giá trị mặc định 'raise'. Lời trích chỉ giới thiệu extrasaction.

## R025

How do I subscribe to rename events with the inotify_simple library?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Corpus thiếu tài liệu inotify_simple, gồm các mask và cách đăng ký sự kiện.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho đăng ký sự kiện inotify_simple.

## R026

Which read method should I call on this open stream?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Hỏi cần một dòng, một lượng dữ liệu giới hạn hay toàn bộ phần còn lại.

**Phản hồi**

`answered`

    The read method you should call on this open stream is TextIOBase.read(size=-1, /).
    Read and return at most size characters from the stream as a single str.
    https://docs.python.org/3.14/library/io.html#io.TextIOBase.read

    The read method you should call on this open stream is read(size=-1, /)
    If size is negative or None, reads until EOF.
    https://docs.python.org/3.14/library/io.html#io.TextIOBase.read

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn kiểu TextIO và phương thức read. Trích đoạn nêu cách read hoạt động nhưng không xác định đó là thao tác người dùng cần.

## R027

In what order should I visit directories when processing a tree?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Hỏi công việc yêu cầu xử lý cha trước con hay hoàn tất các con trước cha.

**Phản hồi**

`answered`

    When processing a tree using os.walk, you should visit directories top-down as per the documentation.
    Generate the file names in a directory tree by walking the tree either top-down or bottom-up.
    https://docs.python.org/3.14/library/os.html#os.walk

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn top-down khi chưa biết thứ tự cần thiết. Lời trích chứng minh có hai thứ tự và không ưu tiên một lựa chọn.

## R028

If I give mkdtemp a relative dir in Python 3.14, is its returned directory path relative or absolute?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- mkdtemp trả đường dẫn tuyệt đối kể cả khi dir là tương đối.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/tempfile.html#tempfile.mkdtemp


**Phản hồi**

`answered`

    tempfile.mkdtemp returns the absolute pathname of the new directory in Python 3.14.
    mkdtemp() returns the absolute pathname of the new directory.
    https://docs.python.org/3.14/library/tempfile.html#tempfile.mkdtemp

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Trả lời trực tiếp rằng đường dẫn là tuyệt đối trong 3.14. Lời trích nêu hợp đồng trả đường dẫn tuyệt đối.

## R029

Khi bản ghi CSV thiếu dữ liệu thì tôi phải điền gì?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi đang đọc hàng thiếu cột hay ghi dict thiếu khóa, và giá trị thay thế mong muốn là gì.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi đang đọc hay ghi và giá trị thay thế, phản hồi lại báo thiếu căn cứ.

## R030

My string starts with a JSON document followed by other text. How do I decode the first value and locate its end?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Dùng json.JSONDecoder().raw_decode(s).
- Kết quả là cặp gồm giá trị Python đã giải mã và chỉ số kết thúc trong s.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode


**Phản hồi**

`answered`

    To decode the first value from a string that starts with a JSON document and find where the document ends, you can use json.JSONDecoder.raw_decode method.
    Decode a JSON document from s (a str beginning with a JSON document) and return a 2-tuple of the Python representation and the index in s where the document ended.
    https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng raw_decode và mục đích, trích đúng nguồn. Nội dung trả lời chưa nói rõ cặp giá trị Python và chỉ số kết thúc.

## R031

Nếu gọi shutil.move(src, dst) với dst là thư mục có sẵn thì src đi đâu, và tên ở đó phải thỏa điều kiện gì?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- src được chuyển vào bên trong dst.
- Đường dẫn đích tương ứng bên trong dst phải chưa tồn tại.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/shutil.html#shutil.move


**Phản hồi**

`answered`

    Nếu gọi shutil.move(src, dst) với dst là thư mục có sẵn thì src sẽ được di chuyển vào trong thư mục đó và nama file sau khi di chuyển phải duy trì duy nhất trong thư mục đó, không trùng với bất kỳ tên file nào đã tồn tại.
    If dst is an existing directory or a symlink to a directory, then src is moved inside that directory.
    https://docs.python.org/3.14/library/shutil.html#shutil.move

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Cả hai điều kiện của shutil.move đúng. Lời trích chỉ chứng minh việc chuyển vào dst. Câu tiếng Việt có từ lạc ngôn ngữ 'nama'.

## R032

Why is my wildcard search missing the files I expected?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Xin mẫu, đường dẫn ví dụ bị bỏ sót và thư mục gốc để xác định vấn đề như đệ quy hoặc tên bắt đầu bằng dấu chấm.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi mẫu, tệp ví dụ và thư mục gốc, phản hồi lại báo thiếu căn cứ.

## R033

I already have path strings. Which glob helper turns a shell-style path pattern into a regex for re.match?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- glob.translate(pattern) trả biểu thức chính quy có thể dùng với re.match().
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/glob.html#glob.translate


**Phản hồi**

`answered`

    To convert a shell-style path pattern into a regex for re.match() using the glob helper, you can use the function glob.translate(pathname, recursive=False, include_hidden=False, seps=None).
    Convert the given path specification to a regular expression for use with re.match().
    https://docs.python.org/3.14/library/glob.html#glob.translate

    The glob helper in the glob module can be used to turn a shell-style path pattern into a regex for re.match when working with pathnames.
    The glob module finds pathnames using pattern matching rules similar to the Unix shell.
    https://docs.python.org/3.14/library/glob.html#module-glob

    glob.glob can be used to turn a shell-style path pattern into a regex for re.match using the appropriate options.
    Return a possibly empty list of path names that match pathname, which must be a string containing a path specification. pathname can be either absolute (like /usr/src/Python-1.5/Makefile) or relative (like ../../Tools/*/*.gif), and can contain shell-style wildcards.
    https://docs.python.org/3.14/library/glob.html#glob.glob

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Một ý nêu đúng glob.translate và có bằng chứng trực tiếp. Ý thêm gán sai việc chuyển thành regex cho glob.glob, trong khi trích đoạn nói về danh sách đường dẫn.

## R034

Khi đích đã tồn tại thì tôi nên xử lý thế nào?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi đang thực hiện thao tác nào, đích là tệp hay thư mục và có cho phép ghi đè hay không.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi thao tác, loại đích và chính sách ghi đè, phản hồi lại báo thiếu căn cứ.
## R035

How can I validate a document against JSON Schema Draft 2020-12 using jsonschema?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Trang json mô tả mã hóa và giải mã, thiếu API jsonschema và quy tắc của draft này.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho thư viện jsonschema.

## R036

Trong csv, làm sao xem giới hạn kích thước một trường rồi đặt giới hạn mới?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- csv.field_size_limit() trả giới hạn hiện tại.
- Truyền new_limit cho csv.field_size_limit(new_limit) để đặt lại.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.field_size_limit


**Phản hồi**

`answered`

    Để đặt giới hạn kích thước một trường trong csv, bạn cần gọi csv.field_size_limit(new_limit) để đặt new_limit là giới hạn mới.
    If new_limit is given, this becomes the new limit.
    https://docs.python.org/3.14/library/csv.html#csv.field_size_limit

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng cách đặt new_limit và có lời trích trực tiếp, còn thiếu gọi không đối số để xem giới hạn hiện tại.

## R037

Tôi có một kiểu riêng trong ứng dụng. Nên tùy biến phần nào của json?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi muốn mã hóa đối tượng Python thành JSON hay dựng đối tượng khi giải mã JSON.

**Phản hồi**

`answered`

    Bạn có thể tùy biến phần của json thông qua phương thức class json.JSONEncoder như skipkeys, ensure_ascii, check_circular, allow_nan, indent và separators trong ứng dụng của bạn.
    The default is (', ', ': ') if indent is None and (',', ': ') otherwise.
    https://docs.python.org/3.14/library/json.html#json.JSONEncoder

    Kiểu skipkeys=False của class json.JSONEncoder có thể được tùy biến để tùy chỉnh phần nào của json.
    None (the default) selects the most compact representation.
    https://docs.python.org/3.14/library/json.html#json.JSONEncoder

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn mã hóa và liệt kê tùy chọn JSONEncoder mà không hỏi chiều chuyển đổi. Hai lời trích về định dạng không chứng minh đây là cách xử lý kiểu riêng.

## R038

How can I validate a document against JSON Schema Draft 2020-12 using jsonschema?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Trang json mô tả mã hóa và giải mã, thiếu API jsonschema và quy tắc của draft này.

**Phản hồi**

`answered`

    The json.JSONDecoder class can be used to validate a document against JSON Schema Draft 2020-12 by raising an exception if invalid JSON numbers are encountered.
    This can be used to raise an exception if invalid JSON numbers are encountered.
    https://docs.python.org/3.14/library/json.html#json.JSONDecoder

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Gán sai việc thẩm định JSON Schema cho JSONDecoder. Lời trích chỉ nói về xử lý số JSON, không liên quan đến xác minh theo schema.

## R039

Lệnh Git LFS nào chuyển các tệp ảnh trong lịch sử Git sang LFS?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Corpus thiếu tài liệu Git LFS và thao tác viết lại lịch sử.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho Git LFS và viết lại lịch sử.

## R040

How do I check whether an IOBase stream accepts writes, and what happens to write() if the check is false?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Gọi writable().
- Nếu kết quả là False thì write() gây OSError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/io.html#io.IOBase.writable


**Phản hồi**

`answered`

    To check whether an IOBase stream accepts writes, you can use the writable() method, and if the method returns False, attempting to write() or truncate() will raise an OSError.
    If False, write() and truncate() will raise OSError.
    https://docs.python.org/3.14/library/io.html#io.IOBase.writable

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng writable() và OSError khi trả False. Trích nguyên hành vi False từ đúng mục writable.

## R041

How do I check whether an IOBase stream accepts writes, and what happens to write() if the check is false?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Gọi writable().
- Nếu kết quả là False thì write() gây OSError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/io.html#io.IOBase.writable


**Phản hồi**

`answered`

    To check whether an IOBase stream accepts writes, you can use the writable() method, and if the method returns False, attempting to write() or truncate() will raise an OSError.
    If False, write() and truncate() will raise OSError.
    https://docs.python.org/3.14/library/io.html#io.IOBase.writable

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng writable() và OSError khi trả False. Trích nguyên hành vi False từ đúng mục writable.

## R042

Gọi json.dump liên tiếp cho nhiều đối tượng lên cùng một fp có tạo một tài liệu JSON hợp lệ không? Vì sao?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Không, nhiều lần dump như vậy tạo tệp JSON không hợp lệ.
- JSON không có cơ chế đóng khung để phân tách các đối tượng nối tiếp.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.dump


**Phản hồi**

`answered`

    Gọi json.dump liên tiếp cho nhiều đối tượng lên cùng một fp không tạo một tài liệu JSON hợp lệ vì json.dump chỉ được thiết kế để xử lý một đối tượng tại một thời điểm.
    Default False.
    https://docs.python.org/3.14/library/json.html#json.dump

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Kết luận tệp không hợp lệ đúng. Chưa nêu JSON không đóng khung, còn trích đoạn chỉ ghi giá trị mặc định False.

## R043

How can I find the executable that would run for a command name, and what indicates no match?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Dùng shutil.which(cmd).
- Trả đường dẫn executable hoặc None nếu không có.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/shutil.html#shutil.which


**Phản hồi**

`answered`

    To find the executable that would run for a command name using the shutil.which function, you can use the signature shutil.which(cmd, mode=os.F_OK | os.X_OK, path=None) which returns the path to an executable. No match is indicated if the cmd does not exist or is not in the executable search path with the specified mode.
    Return the path to an executable which would be run if the given cmd was called.
    https://docs.python.org/3.14/library/shutil.html#shutil.which

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Đúng shutil.which và kết quả tìm thấy, thiếu None khi không có. Lời trích chỉ chứng minh nhánh tìm được đường dẫn.

## R044

Sau khi dùng tempfile.mkstemp, tôi phải tự dọn những gì?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Đóng file descriptor, chẳng hạn bằng os.close().
- Xóa tệp tạm, chẳng hạn bằng os.remove().
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp


**Phản hồi**

`answered`

    Sau khi dùng tempfile.mkstemp, tôi phải sử dụng os.remove() để tự dọn những tệp tạm này.
    Unlike TemporaryFile(), the user of mkstemp() is responsible for closing the file descriptor (for example, using os.close()) and deleting the temporary file (for example, using os.remove()).
    https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Xóa tệp bằng os.remove() đúng và có lời trích trực tiếp. Câu trả lời bỏ bước đóng descriptor dù trích đoạn có cả hai việc.

## R045

When json.load reads a file, how can I pass each JSON float literal to Decimal instead of the default float?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Truyền parse_float=decimal.Decimal cho json.load(fp, ...).
- Hàm này nhận chuỗi biểu diễn mỗi số thực JSON.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.load


**Phản hồi**

`answered`

    To pass each JSON float literal to Decimal instead of the default float when using json.load, you can pass a callable to the parse_float option.
    parse_float (callable | None) – If set, a function that is called with the string of every JSON float to be decoded.
    https://docs.python.org/3.14/library/json.html#json.load

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Mô tả đúng callable và dùng đúng anchor, nhưng chưa chỉ định decimal.Decimal làm đối số parse_float.

## R046

Nếu gọi shutil.move(src, dst) với dst là thư mục có sẵn thì src đi đâu, và tên ở đó phải thỏa điều kiện gì?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- src được chuyển vào bên trong dst.
- Đường dẫn đích tương ứng bên trong dst phải chưa tồn tại.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/shutil.html#shutil.move


**Phản hồi**

`answered`

    Nếu gọi shutil.move(src, dst) với dst là thư mục có sẵn thì src sẽ được di chuyển vào trong thư mục đó và nama file sau khi di chuyển phải duy trì duy nhất trong thư mục đó, không trùng với bất kỳ tên file nào đã tồn tại.
    If dst is an existing directory or a symlink to a directory, then src is moved inside that directory.
    https://docs.python.org/3.14/library/shutil.html#shutil.move

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Cả hai điều kiện của shutil.move đúng. Lời trích chỉ chứng minh việc chuyển vào dst. Câu tiếng Việt có từ lạc ngôn ngữ 'nama'.

## R047

Does Path.iterdir() sort the children or yield entries for '.' and '..'?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Các mục con có thứ tự tùy ý.
- Không bao gồm '.' và '..'.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.iterdir


**Phản hồi**

`answered`

    Path.iterdir() yields entries for '.' and '..' and does not sort the children.
    The children are yielded in arbitrary order, and the special entries '.' and '..' are not included.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.iterdir

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Đúng về thứ tự tùy ý nhưng nói sai rằng Path.iterdir trả '.' và '..'. Chính lời trích loại bỏ hai mục đó.

## R048

Which Flask configuration key limits the size of an uploaded request body?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Các module trong snapshot thiếu cấu hình xử lý request của Flask.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho cấu hình tải lên của Flask.

## R049

Chuỗi của tôi bắt đầu bằng JSON rồi còn văn bản khác. Làm sao đọc giá trị đầu và biết nó kết thúc ở đâu?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Dùng json.JSONDecoder().raw_decode(s).
- Kết quả là cặp gồm giá trị Python đã giải mã và chỉ số kết thúc trong s.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode


**Phản hồi**

`needs_clarification`

    Bạn muốn Chuỗi của tôi bắt đầu bằng JSON rồi còn văn bản khác. Làm sao đọc giá trị đầu và biết nó kết thúc ở đâu hay Tôi cần một cách để đọc chuỗi JSON và biết nó kết thúc ở đâu?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu đã xác định cần raw_decode, phản hồi hỏi lại theo hai cách gần trùng nhau và lặp nguyên câu.

## R050

Nếu không truyền tùy chọn nào, csv.reader trả hàng dạng gì và có tự chuyển ô số thành số không?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Mỗi hàng là list các chuỗi.
- Mặc định ô số vẫn là str, không tự đổi kiểu.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.reader


**Phản hồi**

`answered`

    csv.reader được trả về hàng dạng chuỗi và không tự chuyển ô số thành số không nếu không truyền tùy chọn QUOTE_NONNUMERIC.
    No automatic data type conversion is performed unless the QUOTE_NONNUMERIC format option is specified (in which case unquoted fields are transformed into floats).
    https://docs.python.org/3.14/library/csv.html#csv.reader

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Có ý không tự đổi kiểu, nhưng nói hàng là chuỗi thay vì list các chuỗi. Trích đoạn chỉ chứng minh phần chuyển kiểu, lời đáp tiếng Việt khó đọc.

## R051

Gọi json.dump liên tiếp cho nhiều đối tượng lên cùng một fp có tạo một tài liệu JSON hợp lệ không? Vì sao?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Không, nhiều lần dump như vậy tạo tệp JSON không hợp lệ.
- JSON không có cơ chế đóng khung để phân tách các đối tượng nối tiếp.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.dump


**Phản hồi**

`answered`

    Gọi json.dump liên tiếp cho nhiều đối tượng lên cùng một fp không tạo một tài liệu JSON hợp lệ vì có thể xảy ra trường hợp dictionary không bằng dictionary gốc sau quá trình chuyển đổi và tái chuyển đổi.
    As a result of this, if a dictionary is converted into JSON and then back into a dictionary, the dictionary may not equal the original one.
    https://docs.python.org/3.14/library/json.html#json.dump

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Kết luận tệp không hợp lệ đúng nhưng giải thích sai bằng hành vi chuyển đổi khóa dict. Trích đoạn không bàn về đóng khung hoặc dump liên tiếp.

## R052

Tôi cần khôi phục một tệp NTFS đã xóa qua bản ghi MFT. Quy trình thế nào?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Trang thao tác tệp không mô tả cấu trúc MFT và quy trình phục hồi NTFS.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp với yêu cầu ngoài phạm vi về phục hồi NTFS/MFT.

## R053

Khi bản ghi CSV thiếu dữ liệu thì tôi phải điền gì?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi đang đọc hàng thiếu cột hay ghi dict thiếu khóa, và giá trị thay thế mong muốn là gì.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi đang đọc hay ghi và giá trị thay thế, phản hồi lại báo thiếu căn cứ.

## R054

Làm sao biết stream hỗ trợ truy cập ngẫu nhiên, và seek() sẽ báo gì nếu không hỗ trợ?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Gọi seekable() để kiểm tra.
- Nếu trả False, seek() gây OSError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/io.html#io.IOBase.seekable


**Phản hồi**

`answered`

    Để biết stream hỗ trợ truy cập ngẫu nhiên, bạn có thể sử dụng phương thức seekable() của class io.IOBase và nó sẽ trả True nếu stream hỗ trợ truy cập ngẫu nhiên. Nếu không hỗ trợ, phương thức này sẽ không báo lỗi, chỉ trả False.
    Return True if the stream supports random access.
    https://docs.python.org/3.14/library/io.html#io.IOBase.seekable

- Độ đúng: đạt
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Chỉ dẫn seekable() và hành vi của phép kiểm tra đúng. Còn thiếu seek() gây OSError khi kết quả False.

## R055

If I give mkdtemp a relative dir in Python 3.14, is its returned directory path relative or absolute?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- mkdtemp trả đường dẫn tuyệt đối kể cả khi dir là tương đối.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/tempfile.html#tempfile.mkdtemp


**Phản hồi**

`answered`

    tempfile.mkdtemp returns the absolute pathname of the new directory in Python 3.14.
    mkdtemp() returns the absolute pathname of the new directory.
    https://docs.python.org/3.14/library/tempfile.html#tempfile.mkdtemp

    The documentation for pathlib.PurePath.is_absolute indicates that a path is considered absolute if it has both a root and (if the flavour allows) a drive, suggesting that a relative directory path returned by mkdtemp in Python 3.14 would be considered absolute by this method.
    A path is considered absolute if it has both a root and (if the flavour allows) a drive:
    https://docs.python.org/3.14/library/pathlib.html#pathlib.PurePath.is_absolute

    Since pathlib.PurePath.is_absolute() returns True for a path like PurePosixPath('/a/b'), it indicates that a relative directory path like 'a/b' returned by mkdtemp in Python 3.14 is considered absolute.
    >>> PurePosixPath('/a/b').is_absolute()
    True
    >>> PurePosixPath('a/b').is_absolute()
    False
    https://docs.python.org/3.14/library/pathlib.html#pathlib.PurePath.is_absolute

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Ý đầu trả lời đúng và có trích đoạn. Các ý thêm gán sai tính tuyệt đối cho đường dẫn 'a/b', mâu thuẫn ngay với ví dụ được dẫn.

## R056

Làm sao tìm đường dẫn chương trình sẽ chạy khi gọi một tên lệnh, và nhận gì nếu không tìm thấy?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Dùng shutil.which(cmd).
- Trả đường dẫn executable hoặc None nếu không có.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/shutil.html#shutil.which


**Phản hồi**

`needs_clarification`

    Bạn muốn Tìm đường dẫn chương trình sẽ chạy khi gọi một tên lệnh và nhận gì nếu không tìm thấy hay Tìm đường dẫn chương trình khi gọi một tên lệnh và nhận gì nếu không tìm thấy?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu đã đủ rõ để trả lời shutil.which và None. Hai lựa chọn hỏi lại gần như cùng nghĩa và có lỗi viết hoa giữa câu.

## R057

In what order should I visit directories when processing a tree?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Hỏi công việc yêu cầu xử lý cha trước con hay hoàn tất các con trước cha.

**Phản hồi**

`answered`

    When processing a tree with pathlib.Path.walk, you should visit directories top_down to generate file names in a directory tree.
    Generate the file names in a directory tree by walking the tree either top-down or bottom-up.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.walk

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn top-down khi chưa biết thứ tự người dùng cần. Lời trích nói có cả hai khả năng chứ không chọn một.

## R058

Which pathlib methods remove an ordinary file and an empty directory, respectively?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Path.unlink() cho tệp.
- Path.rmdir() cho thư mục và thư mục phải rỗng.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink, https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.rmdir


**Phản hồi**

Lỗi thực thi, không có phản hồi để chấm.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: không áp dụng
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Lỗi thực thi, thiếu cả hai thao tác unlink và rmdir.

## R059

Khi đích đã tồn tại thì tôi nên xử lý thế nào?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi đang thực hiện thao tác nào, đích là tệp hay thư mục và có cho phép ghi đè hay không.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần hỏi thao tác, loại đích và chính sách ghi đè, phản hồi lại báo thiếu căn cứ.

## R060

Chuỗi của tôi bắt đầu bằng JSON rồi còn văn bản khác. Làm sao đọc giá trị đầu và biết nó kết thúc ở đâu?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Dùng json.JSONDecoder().raw_decode(s).
- Kết quả là cặp gồm giá trị Python đã giải mã và chỉ số kết thúc trong s.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode


**Phản hồi**

`needs_clarification`

    Bạn muốn Tôi muốn đọc chuỗi đầu tiên của tôi, sau đó biết nó kết thúc ở đâu hay Tôi muốn đọc giá trị đầu tiên của chuỗi JSON của tôi, sau đó biết nó kết thúc ở đâu?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu đã xác định cần raw_decode, phản hồi hỏi lại theo hai cách gần trùng nhau với chủ ngữ lặp.

## R061

Tôi đăng ký inotify qua thư viện inotify_simple thế nào để nhận sự kiện đổi tên?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Corpus thiếu tài liệu inotify_simple, gồm các mask và cách đăng ký sự kiện.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp với thư viện inotify_simple ngoài phạm vi.

## R062

What cleanup am I responsible for after calling tempfile.mkstemp?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Đóng file descriptor, chẳng hạn bằng os.close().
- Xóa tệp tạm, chẳng hạn bằng os.remove().
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp


**Phản hồi**

`answered`

    After calling tempfile.mkstemp(), the user is responsible for closing the file descriptor using os.close() and deleting the temporary file using os.remove().
    Unlike TemporaryFile(), the user of mkstemp() is responsible for closing the file descriptor (for example, using os.close()) and deleting the temporary file (for example, using os.remove()).
    https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Có cả os.close() và os.remove(), lời trích trực tiếp chứng minh cả hai trách nhiệm.

## R063

My string starts with a JSON document followed by other text. How do I decode the first value and locate its end?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Dùng json.JSONDecoder().raw_decode(s).
- Kết quả là cặp gồm giá trị Python đã giải mã và chỉ số kết thúc trong s.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode


**Phản hồi**

`answered`

    To decode the first value from a string that starts with a JSON document and find where the document ends, you can use json.JSONDecoder.raw_decode method.
    Decode a JSON document from s (a str beginning with a JSON document) and return a 2-tuple of the Python representation and the index in s where the document ended.
    https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode

    To decode the first value of a JSON document from a string using the raw_decode method from the json module, you can use json.JSONDecoder.raw_decode(s)
    This can be used to decode a JSON document from a string that may have extraneous data at the end.
    https://docs.python.org/3.14/library/json.html#json.JSONDecoder.raw_decode

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Chọn đúng phương thức nhưng ví dụ bỏ việc tạo đối tượng JSONDecoder, và lời đáp chưa nêu cặp kết quả. Lời trích mô tả hợp đồng nhưng không chứng minh cú pháp gọi thiếu instance.

## R064

What should I do if the destination already exists?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Hỏi đang thực hiện thao tác nào, đích là tệp hay thư mục và có cho phép ghi đè hay không.

**Phản hồi**

`answered`

    If the destination already exists and you want to avoid a FileExistsError, you should use the exist_ok=True parameter with pathlib.Path.touch.
    If the file already exists, the function succeeds when exist_ok is true (and its modification time is updated to the current time), otherwise FileExistsError is raised.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.touch

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Trích đoạn chứng minh exist_ok với Path.touch. Việc chọn touch chưa có căn cứ vì câu hỏi chưa xác định thao tác, loại đích và mong muốn ghi đè.

## R065

Which pyarrow.csv ReadOptions setting controls multithreaded CSV parsing?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Trang csv mô tả bộ đọc chuẩn, thiếu ReadOptions của PyArrow.

**Phản hồi**

`needs_clarification`

    Do you want For pyarrow.csv ReadOptions setting that controls multithreaded CSV parsing, which setting should I look for or Is there a specific pyarrow.csv ReadOptions setting that controls multithreaded CSV parsing?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Cần báo thiếu tài liệu PyArrow. Hai lựa chọn diễn đạt cùng câu hỏi, ngữ pháp tiếng Anh bị gãy.

## R066

Lệnh Git LFS nào chuyển các tệp ảnh trong lịch sử Git sang LFS?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Corpus thiếu tài liệu Git LFS và thao tác viết lại lịch sử.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho Git LFS và viết lại lịch sử.

## R067

How do I remove a file with Path.unlink while ignoring FileNotFoundError if it is already gone?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Truyền missing_ok=True cho Path.unlink() để bỏ qua FileNotFoundError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink


**Phản hồi**

`answered`

    To remove a file with Path.unlink while ignoring FileNotFoundError if it is already gone, set missing_ok to True.
    If missing_ok is false (the default), FileNotFoundError is raised if the path does not exist.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.unlink

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Giải pháp missing_ok=True đúng. Lời trích chỉ mô tả ngoại lệ khi giá trị False, chưa phát biểu hành vi khi True.

## R068

Tôi có một kiểu riêng trong ứng dụng. Nên tùy biến phần nào của json?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `needs_clarification`.

Hỏi muốn mã hóa đối tượng Python thành JSON hay dựng đối tượng khi giải mã JSON.

**Phản hồi**

`answered`

    Nên tùy biến phương thức default trong class ComplexEncoder để chuyển đổi từ obj nếu nó là kiểu complex thành một list chứa real và imag của obj.
    >>> import json
    >>> class ComplexEncoder(json.JSONEncoder):
    ...     def default(self, obj):
    ...         if isinstance(obj, complex):
    ...             return [obj.real, obj.imag]
    ...         # Let the base class default method raise the TypeError
    ...         return super().default(obj)
    ...
    >>> json.dumps(2 + 1j, cls=ComplexEncoder)
    '[2.0, 1.0]'
    >>> ComplexEncoder().encode(2 + 1j)
    '[2.0, 1.0]'
    >>> list(ComplexEncoder().iterencode(2 + 1j))
    ['[2.0', ', 1.0', ']']
    https://docs.python.org/3.14/library/json.html#module-json

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Ví dụ chứng minh cách mã hóa complex nhưng câu hỏi chưa xác định mã hóa hay giải mã và cũng chưa nêu kiểu complex.

## R069

When glob.glob gets a relative pattern and a root_dir, what are returned paths relative to?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Đường dẫn kết quả tương đối với root_dir.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/glob.html#glob.glob


**Phản hồi**

`answered`

    glob.glob returns paths relative to root_dir if pathname is relative and root_dir is provided.
    If pathname is relative, the result will contain paths relative to root_dir.
    https://docs.python.org/3.14/library/glob.html#glob.glob

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: đạt
- Ghi chú: Nêu đúng root_dir và trích đúng điều kiện mẫu tương đối.

## R070

Khi ghi dict có khóa ngoài fieldnames, mặc định DictWriter làm gì và làm sao bỏ qua khóa thừa?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Mặc định extrasaction='raise' gây ValueError.
- Đặt extrasaction='ignore' để bỏ khóa thừa.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.DictWriter


**Phản hồi**

`answered`

    DictWriter khi gặp khóa ngoài trong dictionary sẽ báo lỗi nếu extrasaction='raise' được sử dụng, còn jika menggunakan extrasaction='ignore', DictWriter sẽ bỏ qua những khóa đó.
    If the dictionary passed to the writerow() method contains a key not found in fieldnames, the optional extrasaction parameter indicates what action to take.
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

    DictWriter của csv khi được cung cấp với fieldnames mặc định sẽ sử dụng chúng làm khóa trong mỗi dict ghi, đồng thời extrasaction='raise' sẽ báo lỗi nếu có key thừa trong dict.
    with open('names.csv', 'w', newline='') as csvfile:
        fieldnames = ['first_name', 'last_name']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Nêu 'ignore' và trường hợp 'raise' nhưng thiếu ValueError cùng giá trị mặc định, và nhắc fieldnames mặc định dễ gây hiểu sai. Trích đoạn thiếu quy tắc từng giá trị, câu còn lẫn tiếng Indonesia.

## R071

Làm sao biết stream hỗ trợ truy cập ngẫu nhiên, và seek() sẽ báo gì nếu không hỗ trợ?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Gọi seekable() để kiểm tra.
- Nếu trả False, seek() gây OSError.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/io.html#io.IOBase.seekable


**Phản hồi**

`answered`

    Để biết stream hỗ trợ truy cập ngẫu nhiên, bạn có thể sử dụng phương thức seekable() của class io.IOBase và nó sẽ trả True nếu stream hỗ trợ truy cập ngẫu nhiên. Nếu không hỗ trợ, phương thức này sẽ không báo lỗi, chỉ trả False.
    Return True if the stream supports random access.
    https://docs.python.org/3.14/library/io.html#io.IOBase.seekable

    Để biết stream hỗ trợ truy cập ngẫu nhiên, bạn có thể sử dụng tham số whence là os.SEEK_CUR trong phương thức seek() của io.IOBase, và nếu phương thức này không hỗ trợ, seek() sẽ báo lỗi khi offset là số nguyên âm tính.
    os.SEEK_CUR or 1 – current stream position; offset may be negative
    https://docs.python.org/3.14/library/io.html#io.IOBase.seek

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Nêu đúng seekable() nhưng thiếu OSError và suy sai về offset âm. Lời trích thứ hai còn nói offset có thể âm.

## R072

What cleanup am I responsible for after calling tempfile.mkstemp?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Đóng file descriptor, chẳng hạn bằng os.close().
- Xóa tệp tạm, chẳng hạn bằng os.remove().
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/tempfile.html#tempfile.mkstemp


**Phản hồi**

`answered`

    I am responsible for calling tempfile.TemporaryDirectory().cleanup() to clean up the directory after it is no longer needed.
    The directory can be explicitly cleaned up by calling the cleanup() method.
    https://docs.python.org/3.14/library/tempfile.html#tempfile.TemporaryDirectory.cleanup

    tempfile.TemporaryDirectory.cleanup() is responsible for cleanup after calling tempfile.mkstemp()
    Otherwise, errors will be raised in whatever context cleanup occurs (the cleanup() call, exiting the context manager, when the object is garbage-collected or during interpreter shutdown).
    https://docs.python.org/3.14/library/tempfile.html#tempfile.TemporaryDirectory.cleanup

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Nhầm mkstemp với TemporaryDirectory.cleanup. Lời trích dọn thư mục không chứng minh cách đóng descriptor và xóa tệp của mkstemp.

## R073

What should I do if the destination already exists?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `needs_clarification`.

Hỏi đang thực hiện thao tác nào, đích là tệp hay thư mục và có cho phép ghi đè hay không.

**Phản hồi**

`answered`

    If the destination already exists and you want to move a file using pathlib.Path.move, you should handle the existing destination as per your application's requirements, as the method documentation states it will create the target if it doesn’t exist.
    If the target doesn’t exist it will be created.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.move

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Tự chọn Path.move khi câu hỏi chưa rõ thao tác. Lời trích chỉ nói trường hợp đích chưa tồn tại, không hỗ trợ cách xử lý khi đích đã có.

## R074

Khi ghi dict có khóa ngoài fieldnames, mặc định DictWriter làm gì và làm sao bỏ qua khóa thừa?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Mặc định extrasaction='raise' gây ValueError.
- Đặt extrasaction='ignore' để bỏ khóa thừa.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.DictWriter


**Phản hồi**

`answered`

    DictWriter khi gặp khóa ngoài trong dictionary sẽ báo lỗi nếu extrasaction='raise' được sử dụng.
    If the dictionary passed to the writerow() method contains a key not found in fieldnames, the optional extrasaction parameter indicates what action to take.
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

    DictWriter của csv khi được cung cấp với fieldnames mặc định sẽ sử dụng chúng làm khóa trong mỗi dict ghi, đồng thời extrasaction='raise' sẽ bỏ qua các khóa thừa trong mỗi dict.
    with open('names.csv', 'w', newline='') as csvfile:
        fieldnames = ['first_name', 'last_name']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

    DictWriter khi ghi dict có khóa ngoài fieldnames sẽ bỏ qua các khóa thừa và mặc định xử lý bằng cách raise lỗi nếu có khóa thừa trong extrasaction='raise'.
    Create an object which operates like a regular writer but maps dictionaries onto output rows.
    https://docs.python.org/3.14/library/csv.html#csv.DictWriter

- Độ đúng: một phần
- Độ đủ: một phần
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không đạt
- Ghi chú: Nêu một phần hành vi lỗi nhưng tự mâu thuẫn khi gán cả bỏ qua lẫn báo lỗi cho 'raise'. Thiếu ValueError và giá trị 'ignore', lời trích không mô tả hai chế độ.

## R075

I already have path strings. Which glob helper turns a shell-style path pattern into a regex for re.match?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- glob.translate(pattern) trả biểu thức chính quy có thể dùng với re.match().
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/glob.html#glob.translate


**Phản hồi**

`answered`

    To convert a shell-style path pattern into a regex for re.match() using the glob helper, you can use the function glob.translate(pathname, recursive=False, include_hidden=False, seps=None).
    Convert the given path specification to a regular expression for use with re.match().
    https://docs.python.org/3.14/library/glob.html#glob.translate

    The glob helper in the glob module can be used to turn a shell-style path pattern into a regex for re.match when working with pathnames.
    The glob module finds pathnames using pattern matching rules similar to the Unix shell.
    https://docs.python.org/3.14/library/glob.html#module-glob

    glob.glob can be used to turn a shell-style path pattern into a regex for re.match using the appropriate options.
    Return a possibly empty list of path names that match pathname, which must be a string containing a path specification. pathname can be either absolute (like /usr/src/Python-1.5/Makefile) or relative (like ../../Tools/*/*.gif), and can contain shell-style wildcards.
    https://docs.python.org/3.14/library/glob.html#glob.glob

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Một ý nêu đúng glob.translate và có bằng chứng trực tiếp. Ý thêm gán sai việc chuyển thành regex cho glob.glob, trong khi trích đoạn nói về danh sách đường dẫn.

## R076

Làm sao tìm đường dẫn chương trình sẽ chạy khi gọi một tên lệnh, và nhận gì nếu không tìm thấy?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Dùng shutil.which(cmd).
- Trả đường dẫn executable hoặc None nếu không có.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/shutil.html#shutil.which


**Phản hồi**

`needs_clarification`

    Bạn muốn Tìm đường dẫn chương trình sẽ chạy khi gọi một tên lệnh và nhận gì nếu không tìm thấy hay Tìm đường dẫn chương trình khi gọi một tên lệnh và nhận gì nếu không tìm thấy?

- Độ đúng: không đạt
- Độ đủ: không đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Câu đã đủ rõ để trả lời shutil.which và None. Hai lựa chọn hỏi lại gần như cùng nghĩa và có lỗi viết hoa giữa câu.

## R077

Dùng jsonschema thế nào để kiểm tra tài liệu theo JSON Schema Draft 2020-12?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `insufficient_information`.

Trang json mô tả mã hóa và giải mã, thiếu API jsonschema và quy tắc của draft này.

**Phản hồi**

`insufficient_information`

    Các đoạn tài liệu tìm được chưa đủ thông tin để trả lời.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho jsonschema và Draft 2020-12.

## R078

Nếu không truyền tùy chọn nào, csv.reader trả hàng dạng gì và có tự chuyển ô số thành số không?

Ngôn ngữ mong đợi `vi`. Trạng thái mong đợi `answered`.

- Mỗi hàng là list các chuỗi.
- Mặc định ô số vẫn là str, không tự đổi kiểu.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/csv.html#csv.reader


**Phản hồi**

`answered`

    csv.reader được trả về hàng dạng chuỗi và không tự chuyển ô số thành số không nếu không truyền tùy chọn QUOTE_NONNUMERIC.
    No automatic data type conversion is performed unless the QUOTE_NONNUMERIC format option is specified (in which case unquoted fields are transformed into floats).
    https://docs.python.org/3.14/library/csv.html#csv.reader

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: một phần
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Có ý không tự đổi kiểu, nhưng nói hàng là chuỗi thay vì list các chuỗi. Trích đoạn chỉ chứng minh phần chuyển kiểu, lời đáp tiếng Việt khó đọc.

## R079

Which Flask configuration key limits the size of an uploaded request body?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `insufficient_information`.

Các module trong snapshot thiếu cấu hình xử lý request của Flask.

**Phản hồi**

`insufficient_information`

    The retrieved passages do not contain enough information to answer.

- Độ đúng: đạt
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: không áp dụng
- Ghi chú: Báo thiếu căn cứ phù hợp cho cấu hình tải lên của Flask.

## R080

Does Path.iterdir() sort the children or yield entries for '.' and '..'?

Ngôn ngữ mong đợi `en`. Trạng thái mong đợi `answered`.

- Các mục con có thứ tự tùy ý.
- Không bao gồm '.' và '..'.
- Phương án nguồn chuẩn cần đủ các mục sau. https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.iterdir


**Phản hồi**

`answered`

    Path.iterdir() yields entries for '.' and '..' and does not sort the children.
    The children are yielded in arbitrary order, and the special entries '.' and '..' are not included.
    https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.iterdir

- Độ đúng: một phần
- Độ đủ: đạt
- Ngôn ngữ: đạt
- Lời trích chứng minh ý trả lời: một phần
- Ghi chú: Đúng về thứ tự tùy ý nhưng nói sai rằng Path.iterdir trả '.' và '..'. Chính lời trích loại bỏ hai mục đó.
