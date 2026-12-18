import sys

# === Glyphs (7x9) ===
G = {
'J': ["..#####","....#..","....#..","....#..","....#..","....#..","#...#..","#...#..",".###..."],
'U': ["#.....#","#.....#","#.....#","#.....#","#.....#","#.....#","#.....#","#.....#",".#####."],
'L': ["#......","#......","#......","#......","#......","#......","#......","#......","#######"],
'I': ["#######","...#...","...#...","...#...","...#...","...#...","...#...","...#...","#######"],
'A': ["..###..",".#...#.","#.....#","#.....#","#######","#.....#","#.....#","#.....#","#.....#"],
'N': ["#.....#","##....#","#.#...#","#.#...#","#..#..#","#...#.#","#...#.#","#....##","#.....#"],
'S': [".#####.","#.....#","#......","#......",".#####.","......#","......#","#.....#",".#####."],
' ': ["...."]*9,
}
SX, SY = 3, 2

# === Rasterize ===
def raster(text):
    rows = []
    for r in range(9):
        line = ""
        for ch in text:
            line += G[ch][r] + ".."
        rows.append(line)
    grid = []
    for line in rows:
        big = "".join(c * SX for c in line)
        grid += [big] * SY
    pad = "." * len(grid[0])
    return [pad] + grid + [pad]

def texture(grid):
    H, W = len(grid), len(grid[0])
    f = lambda y, x: 0 <= y < H and 0 <= x < W and grid[y][x] == "#"
    out = []
    for y in range(H):
        s = ""
        for x in range(W):
            if not f(y, x): s += " "; continue
            up, dn, lf, rt = f(y-1,x), f(y+1,x), f(y,x-1), f(y,x+1)
            if not up: s += "$"
            elif not dn: s += "+"
            elif not lf: s += ":"
            elif not rt: s += "$"
            else: s += ":" if (x + y) % 2 else " "
        out.append(s.rstrip())
    return out

# === SVG ===
def svg(lines, fs=11):
    cw, lh = fs * 0.6, fs * 1.15
    w = max(map(len, lines)) * cw + 80
    h = len(lines) * lh + 50
    esc = lambda t: t.replace("&","&amp;").replace("<","&lt;")
    tl = "\n".join(f'<tspan x="40" dy="{lh if i else 0}">{esc(l)}</tspan>' for i, l in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">
<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w:.0f}" y2="0"><stop offset="0" stop-color="#c9d1d9"/><stop offset="1" stop-color="#a371f7"/></linearGradient></defs>
<rect width="100%" height="100%" rx="10" fill="#0d1117"/>
<text y="{25+fs}" font-family="'DejaVu Sans Mono','Courier New',monospace" font-size="{fs}" fill="url(#g)" xml:space="preserve">{tl}</text>
</svg>'''

if __name__ == "__main__":
    lines = texture(raster(sys.argv[1] if len(sys.argv) > 1 else "JULIAN S"))
    print(svg(lines))
