import math, random, sys
sys.path.insert(0, sys.argv[2] if len(sys.argv) > 2 else ".")
from banner import raster, texture

# === Canvas ===
NAME = sys.argv[1] if len(sys.argv) > 1 else "JULIAN S"
R = random.Random(7)
name = texture(raster(NAME))
TOP, BOT, SIDE = 7, 7, 10
W = max(map(len, name)) + 2 * SIDE
H = len(name) + TOP + BOT
cells = {}
for y, line in enumerate(name):
    for x, c in enumerate(line):
        if c != " ":
            cells[(y + TOP, x + SIDE)] = (c, "name")

def put(y, x, ch, cls, force=False):
    if not (0 <= y < H and 0 <= x < W): return False
    cur = cells.get((y, x))
    if cur and (cur[1] == "name" or (cur[1] == "flower" and not force)): return False
    if cur and not force and cls == "vine": return False
    cells[(y, x)] = (ch, cls)
    return True

FLOWERS = [
    [" .:. ", ":(@):", " ':' "],
    ["\\|/", "-*-", "/|\\"],
    ["(@)"],
    ["{*}"],
    [" _ ", "(_)"],
    ["@"], ["*"], ["%"],
]
def flower(y, x, f=None):
    f = f or R.choice(FLOWERS)
    for dy, row in enumerate(f):
        for dx, ch in enumerate(row):
            if ch != " ":
                put(y + dy - len(f) // 2, x + dx - len(row) // 2, ch, "flower", force=True)

def leaf(y, x, above):
    put(y - 1 if above else y + 1, x, R.choice(["'", "\\", "/", "`"] if above else [",", ".", "/", "\\"]), "leaf")

# === Horizontal vines ===
def hvine(y0, x0, x1, amp, freq, phase):
    prev = None
    step = 1 if x1 > x0 else -1
    for x in range(x0, x1, step):
        y = round(y0 + amp * math.sin(freq * x + phase))
        if prev is None or y == prev: ch = R.choice("~~~-")
        else: ch = "/" if (y < prev) == (step > 0) else "\\"
        if put(y, x, ch, "vine") and R.random() < 0.22: leaf(y, x, R.random() < 0.5)
        if R.random() < 0.035: flower(y, x)
        prev = y
    flower(prev, x1 - step, ["@"])

# === Hanging / climbing tendrils ===
def tendril(x, y0, length, down=True):
    y, step = y0, (1 if down else -1)
    for i in range(length):
        x += R.choice([0, 0, 0, 1, -1])
        put(y, x, R.choice("|()|"), "vine")
        if R.random() < 0.3: put(y, x + R.choice([-1, 1]), R.choice(["'", ",", "~"]), "leaf")
        y += step
    flower(y, x, R.choice(FLOWERS[2:] if down else FLOWERS))

# === Grow ===
for y0, amp, freq in [(2, 1.5, 0.11), (4, 1.2, 0.17), (H - 3, 1.5, 0.13), (H - 5, 1.0, 0.21)]:
    hvine(y0, 0, W, amp, freq, R.uniform(0, 6.28))
for y0 in [TOP + 5, TOP + 11, TOP + 16]:
    hvine(y0, 0, R.randint(20, 50), 1.2, 0.3, R.uniform(0, 6.28))
    hvine(y0, W - 1, W - R.randint(20, 50), 1.2, 0.3, R.uniform(0, 6.28))
for x in range(6, W - 6, 9):
    if R.random() < 0.75: tendril(x + R.randint(-3, 3), R.randint(3, 5), R.randint(3, 10), down=True)
for x in range(10, W - 10, 13):
    if R.random() < 0.6: tendril(x + R.randint(-3, 3), H - R.randint(3, 5), R.randint(3, 9), down=False)
# === Climbers hugging letter edges ===
edges = [(y, x) for (y, x), (c, k) in list(cells.items()) if k == "name" and (y, x - 1) not in cells and c == ":"]
for y, x in R.sample(edges, min(9, len(edges))):
    side = R.choice([-1, -2])
    for i in range(R.randint(4, 10)):
        put(y - i, x + side + (i % 2 if side == -2 else 0), "()"[i % 2], "vine")
        if R.random() < 0.35: put(y - i, x + side - 1, R.choice("'~,"), "leaf")
    flower(y - i - 1, x + side, R.choice([["@"], ["*"], ["(@)"]]))
for _ in range(14):
    flower(R.randint(1, H - 2), R.randint(2, W - 3))
for _ in range(40):
    put(R.randint(0, H - 1), R.randint(0, W - 1), R.choice(".'`,*"), "leaf")

# === Rockets & spacemen ===
ROCKET = ["  /\\  ", " /  \\ ", " |()| ", " |  | ", "/|/\\|\\", " ^**^ "]
ROCKET_R = ["   _    ", "==/ \\__ ", "*=|o ___>", "==\\_/   "]
SPACEMAN = ["  .-.  ", " |[_]| ", " /| |\\ ", "  /'\\  "]
SPACEMAN2 = [" .-. ", "(o_o)", "/|=|\\", " / \\ "]
def sprite(art, y0, x0):
    for y in range(y0 - 1, y0 + len(art) + 1):
        for x in range(x0 - 1, x0 + max(map(len, art)) + 1):
            if cells.get((y, x), ("", ""))[1] not in ("name", ""): del cells[(y, x)]
    for dy, row in enumerate(art):
        for dx, ch in enumerate(row):
            if ch != " " and cells.get((y0 + dy, x0 + dx), ("", ""))[1] != "name":
                cells[(y0 + dy, x0 + dx)] = (ch, "flame" if ch in "*^=" else "space")
NB = TOP + len(name)
sprite(ROCKET, 0, int(W * 0.30))
sprite(ROCKET, NB, int(W * 0.83))
sprite(ROCKET_R, NB + 2, int(W * 0.47))
sprite(SPACEMAN, 1, int(W * 0.68))
sprite(SPACEMAN2, NB + 2, int(W * 0.12))
sprite(SPACEMAN, TOP + 7, int(W * 0.795))

# === SVG ===
COLORS = {"vine": "#363d46", "leaf": "#4d5560", "flower": "#8b6cc9", "space": "#b1bac4", "flame": "#f778ba"}
fs = 11; cw, lh = fs * 0.6, fs * 1.15
w, h = W * cw + 60, H * lh + 40
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def layer(cls, fill, extra=""):
    rows = []
    for y in range(H):
        rows.append("".join(cells[(y, x)][0] if cells.get((y, x), ("", ""))[1] == cls else " " for x in range(W)).rstrip())
    ts = "\n".join(f'<tspan x="30" y="{20 + fs + i * lh:.1f}">{esc(r)}</tspan>' for i, r in enumerate(rows) if r)
    return f'<text fill="{fill}" {extra} xml:space="preserve">{ts}</text>'
print(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">
<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w:.0f}" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="0.5" stop-color="#e2d4ff"/><stop offset="1" stop-color="#c29bff"/></linearGradient>
<filter id="glow" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="2.2" result="b"/><feFlood flood-color="#a371f7" flood-opacity="0.55"/><feComposite in2="b" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect width="100%" height="100%" rx="10" fill="#0d1117"/>
<g font-family="'DejaVu Sans Mono','Courier New',monospace" font-size="{fs}" font-weight="bold">
{layer("vine", COLORS["vine"])}
{layer("leaf", COLORS["leaf"])}
{layer("flower", COLORS["flower"])}
{layer("space", COLORS["space"])}
{layer("flame", COLORS["flame"])}
{layer("name", "#0d1117", 'stroke="#0d1117" stroke-width="6" stroke-linejoin="round"')}
<g filter="url(#glow)">{layer("name", "url(#g)", 'stroke="url(#g)" stroke-width="0.7"')}</g>
</g></svg>''')
