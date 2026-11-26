import struct

SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
END = 0xFFFFFFFA


def cfb_streams(path):
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:8] != SIGNATURE:
        raise ValueError("not an OLE compound file")

    sector_size = 1 << struct.unpack_from("<H", data, 30)[0]
    first_dir_sector = struct.unpack_from("<I", data, 48)[0]
    num_fat_sectors = struct.unpack_from("<I", data, 44)[0]
    first_mini_fat_sector = struct.unpack_from("<I", data, 60)[0]
    num_mini_fat_sectors = struct.unpack_from("<I", data, 64)[0]
    first_difat_sector = struct.unpack_from("<I", data, 68)[0]
    num_difat_sectors = struct.unpack_from("<I", data, 72)[0]

    difat = list(struct.unpack_from("<109I", data, 76))
    next_sector = first_difat_sector
    for _ in range(num_difat_sectors):
        if next_sector >= END:
            break
        offset = (next_sector + 1) * sector_size
        values = struct.unpack_from("<%dI" % (sector_size // 4), data, offset)
        difat.extend(values[:-1])
        next_sector = values[-1]

    fat = []
    for sector in difat:
        if sector >= END or len(fat) >= num_fat_sectors * (sector_size // 4):
            continue
        offset = (sector + 1) * sector_size
        fat.extend(struct.unpack_from("<%dI" % (sector_size // 4), data, offset))

    def chain(start):
        output = []
        seen = set()
        sector = start
        while sector < END and sector not in seen and sector < len(fat):
            seen.add(sector)
            output.append(sector)
            sector = fat[sector]
        return output

    def chain_bytes(start):
        return b"".join(
            data[(sector + 1) * sector_size : (sector + 2) * sector_size]
            for sector in chain(start)
        )

    directory = chain_bytes(first_dir_sector)
    streams = []
    for offset in range(0, len(directory), 128):
        entry = directory[offset : offset + 128]
        if len(entry) < 128:
            break
        name_length = struct.unpack_from("<H", entry, 64)[0]
        if name_length < 2:
            continue
        name = entry[: name_length - 2].decode("utf-16le", errors="replace")
        entry_type = entry[66]
        start = struct.unpack_from("<I", entry, 116)[0]
        size = struct.unpack_from("<Q", entry, 120)[0]
        streams.append((name, entry_type, start, size))

    mini_fat = []
    if num_mini_fat_sectors:
        mini_fat_data = chain_bytes(first_mini_fat_sector)
        mini_fat = list(struct.unpack_from("<%dI" % (len(mini_fat_data) // 4), mini_fat_data, 0))

    root_start = root_size = None
    for name, entry_type, start, size in streams:
        if entry_type == 5:
            root_start, root_size = start, size
            break
    mini_stream = chain_bytes(root_start)[:root_size] if root_start is not None else b""

    def stream_bytes(start, size):
        if size < 4096 and mini_fat:
            output = []
            sector = start
            seen = set()
            while sector < END and sector not in seen and sector < len(mini_fat):
                seen.add(sector)
                output.append(mini_stream[sector * 64 : (sector + 1) * 64])
                sector = mini_fat[sector]
            return b"".join(output)[:size]
        return chain_bytes(start)[:size]

    return {
        name: stream_bytes(start, size)
        for name, entry_type, start, size in streams
        if entry_type == 2
    }, data


def iter_records(workbook):
    position = 0
    while position + 4 <= len(workbook):
        opcode, length = struct.unpack_from("<HH", workbook, position)
        payload = workbook[position + 4 : position + 4 + length]
        yield opcode, payload
        position += 4 + length


def decode_rk(rk):
    if rk & 0x2:
        value = rk >> 2
        if value & 0x20000000:
            value -= 0x40000000
    else:
        value = struct.unpack("<d", struct.pack("<Q", (rk & 0xFFFFFFFC) << 32))[0]
    if rk & 0x1:
        value /= 100.0
    return value


def sheet_names(workbook):
    names = []
    for opcode, payload in iter_records(workbook):
        if opcode != 0x0085 or len(payload) < 8:
            continue
        count = payload[6]
        flags = payload[7]
        width = 2 if flags & 1 else 1
        raw = payload[8 : 8 + count * width]
        names.append(raw.decode("utf-16le" if width == 2 else "latin-1", errors="replace"))
    return names


def parse_sst(records, biff8=True):
    for index, (opcode, payload) in enumerate(records):
        if opcode != 0x00FC:
            continue
        segments = [payload]
        cursor = index + 1
        while cursor < len(records) and records[cursor][0] == 0x003C:
            segments.append(records[cursor][1])
            cursor += 1
        if not biff8:
            total, unique = struct.unpack_from("<HH", segments[0], 0)
            state = {"segment": 0, "position": 4}

            def read_legacy(length):
                output = bytearray()
                while length > 0:
                    segment = segments[state["segment"]]
                    available = len(segment) - state["position"]
                    if available <= 0:
                        state["segment"] += 1
                        state["position"] = 0
                        continue
                    take = min(length, available)
                    output.extend(segment[state["position"] : state["position"] + take])
                    state["position"] += take
                    length -= take
                return bytes(output)

            strings = []
            for _ in range(unique):
                count = struct.unpack("<H", read_legacy(2))[0]
                strings.append(read_legacy(count).decode("latin-1", errors="replace"))
            return total, strings

        total, unique = struct.unpack_from("<II", segments[0], 0)
        state = {"segment": 0, "position": 8}

        def advance_segment(skip_flag):
            state["segment"] += 1
            if state["segment"] >= len(segments):
                raise IndexError("SST continuation data ended before all strings were read")
            high = bool(segments[state["segment"]][0] & 0x1)
            state["position"] = 1 if skip_flag else 0
            return high

        def read_exact(length):
            output = bytearray()
            while length > 0:
                segment = segments[state["segment"]]
                available = len(segment) - state["position"]
                if available <= 0:
                    advance_segment(False)
                    continue
                take = min(length, available)
                output.extend(segment[state["position"] : state["position"] + take])
                state["position"] += take
                length -= take
            return bytes(output)

        def read_chars(count, high):
            output = bytearray()
            remaining = count
            while remaining > 0:
                segment = segments[state["segment"]]
                if state["position"] >= len(segment):
                    high = advance_segment(True)
                    continue
                width = 2 if high else 1
                available = (len(segment) - state["position"]) // width
                if available <= 0:
                    high = advance_segment(True)
                    continue
                take = min(remaining, available)
                output.extend(segment[state["position"] : state["position"] + take * width])
                state["position"] += take * width
                remaining -= take
            return bytes(output)

        strings = []
        for _ in range(unique):
            try:
                header = read_exact(3)
                count = struct.unpack("<H", header[:2])[0]
                flags = header[2]
                high = bool(flags & 0x1)
                extended = bool(flags & 0x2)
                rich = bool(flags & 0x4)
                run_count = struct.unpack("<H", read_exact(2))[0] if rich else 0
                ext_size = struct.unpack("<I", read_exact(4))[0] if extended else 0
                raw = read_chars(count, high)
                value = raw.decode("utf-16le" if high else "latin-1", errors="replace")
                if rich:
                    read_exact(run_count * 4)
                if extended:
                    read_exact(ext_size)
            except (IndexError, struct.error):
                break
            strings.append(value)
        return total, strings
    return 0, []


def parse_cells(records, strings, biff8=True):
    sheets = {}
    sheet_index = -1
    for opcode, payload in records:
        if opcode == 0x0809 and len(payload) >= 4:
            substream = struct.unpack_from("<H", payload, 2)[0]
            if substream == 0x0010:
                sheet_index += 1
                sheets[sheet_index] = {}
            continue
        if sheet_index < 0 or sheet_index not in sheets:
            continue
        cells = sheets[sheet_index]
        if opcode == 0x00FD and len(payload) >= 10:
            row, column, _, string_index = struct.unpack_from("<HHHI", payload, 0)
            cells[(row, column)] = strings[string_index] if string_index < len(strings) else ""
        elif opcode == 0x0203 and len(payload) >= 14:
            row, column, _ = struct.unpack_from("<HHH", payload, 0)
            cells[(row, column)] = struct.unpack_from("<d", payload, 6)[0]
        elif opcode == 0x027E and len(payload) >= 10:
            row, column, _ = struct.unpack_from("<HHH", payload, 0)
            rk = struct.unpack_from("<I", payload, 6)[0]
            cells[(row, column)] = decode_rk(rk)
        elif opcode == 0x00BD and len(payload) >= 8:
            row, first_column = struct.unpack_from("<HH", payload, 0)
            count = (len(payload) - 6) // 6
            for offset in range(count):
                base = 4 + offset * 6
                rk = struct.unpack_from("<I", payload, base + 2)[0]
                cells[(row, first_column + offset)] = decode_rk(rk)
        elif opcode == 0x0204 and len(payload) >= (9 if biff8 else 8):
            row, column, _ = struct.unpack_from("<HHH", payload, 0)
            count = struct.unpack_from("<H", payload, 6)[0]
            if biff8:
                flags = payload[8]
                width = 2 if flags & 0x1 else 1
                raw = payload[9 : 9 + count * width]
                cells[(row, column)] = raw.decode("utf-16le" if width == 2 else "latin-1", errors="replace")
            else:
                raw = payload[8 : 8 + count]
                cells[(row, column)] = raw.decode("latin-1", errors="replace")
        elif opcode == 0x0006 and len(payload) >= 14:
            row, column, _ = struct.unpack_from("<HHH", payload, 0)
            result = payload[6:14]
            if result[:2] != b"\xff\xff":
                cells[(row, column)] = struct.unpack("<d", result)[0]
        elif opcode == 0x0205 and len(payload) >= 8:
            row, column, _ = struct.unpack_from("<HHH", payload, 0)
            cells[(row, column)] = bool(payload[6])
    return sheets


def load_workbook(path):
    streams, raw = cfb_streams(path)
    workbook = streams.get("Workbook") or streams.get("BOOK.DAT")
    records = list(iter_records(workbook))
    biff8 = True
    sst_payload = next((payload for opcode, payload in records if opcode == 0x00FC and len(payload) >= 11), None)
    if sst_payload is not None:
        biff8 = (sst_payload[10] & 0xF8) == 0
    total, strings = parse_sst(records, biff8)
    sheets = parse_cells(records, strings, biff8)
    return {
        "biff8": biff8,
        "sheet_names": sheet_names(workbook),
        "sheets": sheets,
        "sst_total": total,
        "strings": strings,
        "raw": raw,
    }
