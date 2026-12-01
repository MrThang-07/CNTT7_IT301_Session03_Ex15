"""Thống kê chi tiêu theo nhóm lồng nhau trên màn hình "Quản lý chi tiêu" của ví MoMo."""


def total_spending(items):
    # Tổng tiền của mọi giao dịch trong items, kể cả giao dịch nằm trong các nhóm con.
    # Số âm là hoàn tiền: được cộng vào như mọi số khác (tức là trừ khỏi tổng).
    total = 0
    for item in items:
        if isinstance(item, list):
            total += total_spending(item)
        else:
            total += item
    return total


def count_transactions(items):
    # Số giao dịch (số tiền) trong items, kể cả trong các nhóm con.
    # Nhóm con chỉ để sắp xếp nên KHÔNG được tính là một giao dịch.
    count = 0
    for item in items:
        if isinstance(item, list):
            count += count_transactions(item)
        else:
            count += 1
    return count


def deepest_level(items):
    # Số cấp sâu nhất: list không có nhóm con là 1 cấp.
    deepest = 1
    for item in items:
        if isinstance(item, list):
            deepest = max(deepest, deepest_level(item) + 1)
    return deepest


def total_spending_loop(items):
    # Cùng kết quả với total_spending nhưng KHÔNG đệ quy: dùng một ngăn xếp tự quản lý
    # (list các iterator đang duyệt dở). Không sửa list đầu vào.
    total = 0
    stack = [iter(items)]
    while stack:
        for item in stack[-1]:
            if isinstance(item, list):
                stack.append(iter(item))   # đi xuống nhóm con, quay lại sau
                break
            total += item
        else:
            stack.pop()                    # duyệt hết list này, lên cấp trên
    return total


def _nest(depth, value=1):
    # Dựng dữ liệu lồng depth cấp bằng vòng lặp (không đệ quy). Chỉ dùng để thử.
    data = [value]
    for _ in range(depth - 1):
        data = [data]
    return data


# Các bộ dữ liệu thử: (tên, dữ liệu, tổng đúng, số giao dịch đúng, số cấp đúng)
BO_DU_LIEU = [
    ("1 hoàn tiền ở cấp ngoài", [120000, -20000], 100000, 2, 1),
    ("2 hoàn tiền trong nhóm con", [100000, [50000, -50000]], 100000, 3, 2),
    ("3 ví dụ của đề", [120000, [45000, -45000], [[250000], -50000]], 320000, 5, 3),
    ("4 đếm có nhóm con", [10, [20, 30], 40], 100, 4, 2),
    ("5 nhóm rỗng", [10, []], 10, 1, 2),
    ("6 nhóm sâu nhất đứng đầu", [[[1]], [2]], 3, 2, 3),
    ("7 nhóm sâu nhất ở giữa", [[[1]], 2, [3]], 6, 3, 3),
]


if __name__ == "__main__":
    import sys

    print("Hàm đã sửa:")
    for ten, du_lieu, tong, dem, cap in BO_DU_LIEU:
        kq = (total_spending(du_lieu), count_transactions(du_lieu), deepest_level(du_lieu))
        loop = total_spending_loop(du_lieu)
        ok = kq == (tong, dem, cap) and loop == tong
        print(("ĐÚNG" if ok else "SAI "), "|", ten, du_lieu, "->", kq, "| loop:", loop,
              "| đúng phải là", (tong, dem, cap))
    print("Tháng chưa có giao dịch:", total_spending([]), total_spending_loop([]))

    sau = _nest(5000)
    print("5.000 cấp, total_spending_loop:", total_spending_loop(sau))
    try:
        total_spending(sau)
    except RecursionError:
        print("5.000 cấp, total_spending đệ quy: RecursionError (giới hạn", sys.getrecursionlimit(), ")")
