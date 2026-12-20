"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: duyệt tuyến chờ tuyến tính; O(n^2) thời gian, O(n) bộ nhớ."""
    pairs = []
    waiting = []  # [customer, pickup, dropoff]

    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)

        # Một khách chỉ được giữ một lần trên cùng tuyến.
        repeated = False
        for waiting_customer, waiting_route in waiting:
            if waiting_customer == customer and waiting_route == route:
                repeated = True
                break
        if repeated:
            continue

        match_index = -1
        for index, (_, waiting_route) in enumerate(waiting):
            if waiting_route == route:
                match_index = index
                break

        if match_index == -1:
            waiting.append([customer, route])
        else:
            waiting_customer, _ = waiting.pop(match_index)
            pairs.append((waiting_customer, customer))

    return pairs, [customer for customer, _ in waiting]


def match_v2(requests):
    """Giải pháp 2: tra tuyến bằng dict; O(n) thời gian trung bình, O(n) bộ nhớ."""
    pairs = []
    waiting = []  # [customer, route]
    route_to_customer = {}  # tuyến -> [khách, vị trí trong waiting]

    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        waiting_entry = route_to_customer.get(route)

        if waiting_entry is not None and waiting_entry[0] == customer:
            continue
        if waiting_entry is None:
            route_to_customer[route] = [customer, len(waiting)]
            waiting.append([customer, route])
        else:
            del route_to_customer[route]
            waiting_customer, waiting_index = waiting_entry
            waiting[waiting_index] = None
            pairs.append((waiting_customer, customer))

    return pairs, [entry[0] for entry in waiting if entry is not None]


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
    pairs, waiting = match_v2(requests)
    lines = ["Ghép " + first + " + " + second for first, second in pairs]
    if waiting:
        lines.append("Còn chờ: " + ", ".join(waiting))
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
