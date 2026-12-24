import re

def angka(s):
    s = re.sub(r'\s', '', str(s)).replace(',', '.').replace('−', '-')
    m = re.fullmatch(r'(-?\d*\.?\d+)(?:/(\d*\.?\d+))?', s)
    if not m or (m[2] and float(m[2]) == 0): return None
    return float(m[1]) / float(m[2] or 1)

def cocok(isi, kunci, toleransi):
    a, b = angka(isi), angka(kunci)
    if a is not None and b is not None: return abs(a - b) <= toleransi + 1e-9
    return str(isi).strip().lower() == str(kunci).strip().lower()
