import os


def _table():
    # Prebuilt encodings for short runs: table[letter][count], counts 1..15.
    return [None] * 97 + [
        [bytes((c,)) + str(i).encode() for i in range(16)]
        for c in range(97, 123)
    ]


def plain_encode(data):
    # One pass over the bytes, appending a prebuilt encoding per run.
    # Fastest when repeats are dense (most large tests).
    table = _table()
    out = []
    append = out.append
    prev = data[0]
    count = 1
    for c in data[1:]:
        if c == prev:
            count += 1
        else:
            append(
                table[prev][count]
                if count < 16
                else bytes((prev,)) + str(count).encode()
            )
            prev = c
            count = 1
    append(
        table[prev][count] if count < 16 else bytes((prev,)) + str(count).encode()
    )
    return b"".join(out)


def groupby_encode(data):
    # Fastest when there are very few runs (e.g. one 900,000-letter run):
    # groupby scans the run in C instead of a Python loop over every byte.
    from itertools import groupby

    table = _table()
    return b"".join(
        [
            table[k][n] if n < 16 else bytes((k,)) + str(n).encode()
            for k, g in groupby(data)
            if (n := len(list(g)))
        ]
    )


def expand_encode(data):
    # Fastest when repeats are sparse. First expand every letter to
    # letter + "1" with strided slice assignment (all C), which is already
    # the answer when no two neighbours match. Equal neighbours are found
    # with a big-integer xor: byte i of x ^ (x >> 8) is zero exactly where
    # data[i] == data[i-1]. Each longer run is then spliced to its true
    # count. Returns None if repeats turn out dense, so the caller can
    # fall back to the plain loop.
    n = len(data)
    x = int.from_bytes(data, "big")
    diff = (x ^ (x >> 8)).to_bytes(n, "big")
    zeros = diff.count(b"\x00")
    if zeros > n // 8:
        return None
    base = bytearray(b"1" * (2 * n))
    base[0::2] = data
    if zeros == 0:
        return bytes(base)
    pieces = []
    append = pieces.append
    prev = 0
    pos = diff.find(b"\x00")
    while pos != -1:
        end = pos + 1
        while end < n and diff[end] == 0:
            end += 1
        start = pos - 1
        append(base[prev:2 * start + 1])
        append(str(end - start).encode())
        prev = 2 * end
        pos = diff.find(b"\x00", end)
    append(base[prev:])
    return b"".join(pieces)


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if n < 30000:
        return plain_encode(data)
    # Estimate repeat density from three windows (start, middle, end):
    # in the xor of the sample, a zero byte marks an equal neighbour.
    sample = data[:4096] + data[n // 2:n // 2 + 4096] + data[-4096:]
    x = int.from_bytes(sample, "big")
    zeros = (x ^ (x >> 8)).to_bytes(len(sample), "big").count(b"\x00")
    if zeros * 8 < len(sample):
        result = expand_encode(data)
        return plain_encode(data) if result is None else result
    if zeros * 20 > len(sample) * 19:
        return groupby_encode(data)
    return plain_encode(data)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    fd = os.open(in_dir + "/" + name, os.O_RDONLY)
    data = os.read(fd, 1000005).rstrip(b"\r\n")
    os.close(fd)
    result = encode(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = os.open(out_dir + "/" + out_name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    view = memoryview(result)
    while view:
        view = view[os.write(fd, view):]
    os.close(fd)


main()
