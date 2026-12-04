"""Nghiên cứu direct addressing, bộ nhớ list và ý tưởng bảng băm."""
import sys

codes = [
    8934567890123,
    8934567900130,  # mã này hơn mã đầu đúng 10.007 nên chắc chắn cùng phần dư
    6901234567890,
    4712345678901,
    8809876543210,
    9551234567894,
]

print("=== KÍCH THƯỚC LIST ===")
for size in (10**4, 10**6):
    sample = [-1] * size
    actual = sys.getsizeof(sample)
    print(f"list có {size:,} ô: {actual:,} bytes ({actual / 1024 / 1024:.3f} MiB)")

one_million_size = sys.getsizeof([-1] * (10**6))
estimated = one_million_size / (10**6) * (10**13)
print(f"Ước lượng list 10^13 ô: {estimated:,.0f} bytes")
print(f"Tương đương khoảng {estimated / 10**12:,.2f} TB (không tạo list này).")

print("\n=== PHẦN DƯ MÃ VẠCH KHI CHIA 10.007 ===")
remainders = []
for code in codes:
    remainder = code % 10007
    remainders.append(remainder)
    print(f"{code} % 10007 = {remainder}")

print("Có va chạm phần dư:")
collision_found = False
for i in range(len(codes)):
    for j in range(i + 1, len(codes)):
        if remainders[i] == remainders[j]:
            print(f"- {codes[i]} và {codes[j]} cùng phần dư {remainders[i]}")
            collision_found = True
if not collision_found:
    print("- Không có va chạm trong 6 mã đã chọn.")
