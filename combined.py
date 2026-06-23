import os
import sys
import glob

# Ép output ra console dùng UTF-8 để in được tiếng Việt (tránh lỗi cp1252 trên Windows)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# 1. Đường dẫn (tự xác định theo vị trí file này, chạy ở máy nào cũng đúng)
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))          # thư mục "Data training"
OUTPUT_DIR = os.path.dirname(ROOT_DIR)                          # thư mục "data" (nơi train cnn.py tìm CSV)

# 2. Map: tên hoạt động -> (tên file txt trong từng thư mục, tên file CSV xuất ra)
ACTIVITIES = {
    "WALK": "walk.txt",
    "RUN":  "run.txt",
    "JUMP": "jump.txt",
}

# Chỉ xuất 6 cột cảm biến (không kèm cột thời gian) vì train cnn.py chỉ dùng các cột này,
# và cột thời gian dạng chuỗi sẽ làm hỏng bước to_numeric().dropna() bên đó.
HEADER = "acc_x,acc_y,acc_z,gyro_x,gyro_y,gyro_z\n"


def normalize_line(line):
    """Chuẩn hóa 1 dòng raw về dạng CSV 6 giá trị cảm biến: v1,v2,...,v6
    Hỗ trợ cả định dạng 'timestamp<space>v1,v2,...' lẫn 'timestamp,v1,v2,...'.
    Trả về None nếu dòng rỗng/không hợp lệ."""
    line = line.strip()
    if not line:
        return None
    # Bỏ qua dòng tiêu đề nếu lỡ có trong file raw
    if line.lower().startswith("time"):
        return None

    # Tách (và bỏ) timestamp khỏi phần giá trị
    if " " in line:
        _, values = line.split(" ", 1)
    else:
        # Đã ở dạng comma sẵn -> phần tử đầu là timestamp, bỏ đi
        parts = line.split(",", 1)
        if len(parts) < 2:
            return None
        _, values = parts[0], parts[1]

    values = values.strip()
    cols = [c.strip() for c in values.split(",")]
    if len(cols) != 6:        # phải đủ 6 giá trị cảm biến
        return None

    return f"{','.join(cols)}\n"


for activity, txt_name in ACTIVITIES.items():
    output_file = os.path.join(OUTPUT_DIR, f"Activity_{activity}_data.csv")

    # Tìm tất cả file txt của hoạt động này trong mọi thư mục con
    pattern = os.path.join(ROOT_DIR, "**", txt_name)
    files = sorted(glob.glob(pattern, recursive=True))

    file_count = 0
    row_count = 0
    with open(output_file, "w", encoding="utf-8") as outfile:
        outfile.write(HEADER)
        for file_path in files:
            file_count += 1
            print(f"[{activity}] {file_count}. Đang gộp: {file_path}")
            with open(file_path, "r", encoding="utf-8") as infile:
                for raw in infile:
                    norm = normalize_line(raw)
                    if norm:
                        outfile.write(norm)
                        row_count += 1

    print("-" * 40)
    print(f"✅ {activity}: gộp {file_count} file, {row_count} dòng -> {output_file}")
    print("-" * 40)

print("\n🎉 Hoàn tất! Đã tạo 3 file CSV trong thư mục:", OUTPUT_DIR)
