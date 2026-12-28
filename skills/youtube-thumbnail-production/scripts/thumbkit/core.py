"""썸네일 공용 부품. 1280×720 기준.
"""
import glob, math, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720


def find_font(name):
    """Paperlogy 글꼴 찾기: THUMBKIT_FONT_DIR → 스킬 fonts/ → macOS·Linux·Windows 글꼴 폴더."""
    dirs = [os.environ.get("THUMBKIT_FONT_DIR"), str(Path(__file__).resolve().parents[2] / "fonts"),
            str(Path.home() / "Library/Fonts"), "/Library/Fonts", str(Path.home() / ".local/share/fonts"), str(Path.home() / ".fonts"),
            "/usr/share/fonts", "/usr/local/share/fonts", os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft/Windows/Fonts")]
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
        hits = glob.glob(os.path.join(d, "**", name), recursive=True)
        if hits:
            return hits[0]
    raise FileNotFoundError(f"글꼴 {name}을(를) 찾지 못했습니다. Paperlogy 글꼴을 설치하거나 THUMBKIT_FONT_DIR에 글꼴 폴더를 지정하세요.")


F9 = find_font("Paperlogy-9Black.ttf")
F8 = find_font("Paperlogy-8ExtraBold.ttf")
NAVY, YELLOW, WHITE, INK = (15, 30, 63), (255, 210, 31), (255, 255, 255), (8, 12, 32)
CYAN, GREEN, MINT, LAV, ORANGE, RED = (60, 228, 240), (120, 240, 70), (110, 235, 185), (196, 170, 255), (255, 170, 60), (232, 36, 44)
HALO = (70, 40, 210)
DUR = (1100, 630, W, H)          # YouTube 재생시간 표시 자리
BOTTOM = 598
ASSETS = Path(__file__).resolve().parents[2] / "assets"
GRAD = {  # 글자 색 → (위, 아래) 그라데이션
    YELLOW: ((255, 238, 110), (255, 176, 0)), WHITE: ((255, 255, 255), (214, 226, 255)),
    CYAN: ((150, 245, 255), (30, 200, 230)), GREEN: ((200, 255, 120), (70, 215, 40)),
    MINT: ((180, 255, 220), (60, 205, 150)), LAV: ((230, 215, 255), (160, 125, 250)),
    ORANGE: ((255, 225, 120), (255, 130, 40))}
COLORS = {"yellow": YELLOW, "white": WHITE, "cyan": CYAN, "green": GREEN, "mint": MINT, "lav": LAV, "orange": ORANGE, "red": RED}


class Ctx:
    """작업 폴더와 로고 목록. 상대 경로는 작업 폴더 기준.
    bg는 <root>/02_variations/bg/bg-<이름>.png(.jpg), 없으면 스킬 assets/bg-<이름>.png(.jpg)."""
    def __init__(self, root, logos):
        self.root = Path(root); self.logos = {k: self.path(v) for k, v in logos.items()}

    def path(self, p):
        p = Path(p).expanduser()
        return p if p.is_absolute() else self.root / p

    def bg_path(self, name):
        for d in (self.root / "02_variations/bg", ASSETS):
            for ext in ("png", "jpg"):
                p = d / f"bg-{name}.{ext}"
                if p.exists():
                    return p
        raise FileNotFoundError(f"배경 bg-{name}을(를) 찾지 못했습니다: {self.root / '02_variations/bg'} 또는 {ASSETS}")


def bg(ctx, name, dy=0):
    im = Image.open(ctx.bg_path(name)).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2 + dy
    canvas = Image.new("RGB", (W, H), im.getpixel((im.width // 2, im.height - 1)))
    canvas.paste(im, (-x, -y))
    return canvas.convert("RGBA")


def bg_fit(ctx, name, k, feather=110):
    """생성 장면을 k배로 줄여 위쪽 가운데에 얹고 둘레를 원래 장면과 섞는다(주인공이 문구 자리까지 내려왔을 때)."""
    base = bg(ctx, name)
    sw, sh = round(W * k), round(H * k)
    small = base.resize((sw, sh), Image.LANCZOS)
    m = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(m).rectangle((feather, 0, sw - feather, sh - feather), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather / 2.5))
    base.paste(small, ((W - sw) // 2, 0), m)
    return base


def scene(ctx, spec):
    """spec: {"bg": 이름, "fit": 0.8} 또는 {"bg": 이름, "dy": 24}."""
    return bg_fit(ctx, spec["bg"], spec["fit"]) if spec.get("fit") else bg(ctx, spec["bg"], spec.get("dy", 0))


def glow(base, center, r, color, alpha=170, blur=60):
    g = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((center[0] - r, center[1] - r, center[0] + r, center[1] + r), fill=color + (alpha,))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))


def card(base, src_path, crop, width, center, angle=0.0, border=10, radius=18, halo=None):
    src = Image.open(src_path).convert("RGB").crop(tuple(crop))
    h = round(src.height * width / src.width)
    src = src.resize((width, h), Image.LANCZOS)
    c = Image.new("RGBA", (width + 2 * border, h + 2 * border), (0, 0, 0, 0))
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), radius, fill=255)
    c.paste(Image.new("RGBA", c.size, WHITE + (255,)), (0, 0), m)
    c.paste(src, (border, border))
    c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
    x, y = center[0] - c.width // 2, center[1] - c.height // 2
    if halo:
        glow(base, center, int(max(c.size) * 0.55), halo, 150, 50)
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (x + 10, y + 18, x + c.width + 10, y + c.height + 18), c.split()[3])
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    base.alpha_composite(c, (x, y))
    return (x, y, x + c.width, y + c.height)


def text_line(base, segs, size, x=None, bottom=None, top=None, align="center", stroke=None, track=-0.03, max_w=None, halo=None):
    """segs: [(글자, 색, 상자 색 또는 None)]. 테두리·그림자를 먼저 그리고 그 위에 그라데이션 글자를 얹는다."""
    f = ImageFont.truetype(F9, size)
    def width(t):
        return f.getlength(t) + track * size * len(t)
    total = sum(width(t) for t, _, _ in segs)
    if max_w and total > max_w:
        return text_line(base, segs, size - 4, x, bottom, top, align, stroke, track, max_w, halo)
    asc, desc = f.getmetrics()
    y = (bottom - asc - desc) if bottom is not None else top
    x0 = (W - total) / 2 if align == "center" else x
    st = stroke or max(6, round(size * 0.075))
    if halo:
        hl = Image.new("RGBA", base.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(hl); hx = x0
        for t, col, box in segs:
            for ch in t:
                dh.text((hx, y), ch, font=f, fill=halo + (150,), stroke_width=st * 2, stroke_fill=halo + (150,))
                hx += f.getlength(ch) + track * size
        base.alpha_composite(hl.filter(ImageFilter.GaussianBlur(28)))
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow)
    xx = x0
    for t, col, box in segs:
        if box:
            d.rounded_rectangle((xx - 14, y + size * 0.10, xx + width(t.rstrip()) + 14, y + asc + desc - size * 0.06), 16, fill=box)
        for ch in t:
            if not box:
                ds.text((xx + 4, y + size * 0.07), ch, font=f, fill=(0, 0, 0, 190), stroke_width=st, stroke_fill=(0, 0, 0, 190))
                d.text((xx, y), ch, font=f, fill=INK, stroke_width=st, stroke_fill=INK)
            xx += f.getlength(ch) + track * size
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    base.alpha_composite(layer)
    xx = x0
    for t, col, box in segs:
        gt, gb = GRAD.get(col, (col, col)) if not box else (col, col)
        mask = Image.new("L", base.size, 0); dm = ImageDraw.Draw(mask)
        for ch in t:
            dm.text((xx, y), ch, font=f, fill=255)
            xx += f.getlength(ch) + track * size
        g = Image.new("RGBA", base.size, gt + (255,))
        y0g, y1g = int(y + size * 0.15), int(y + asc + desc - size * 0.05)
        grad = Image.linear_gradient("L").resize((1, max(1, y1g - y0g)))
        col_img = Image.composite(Image.new("RGBA", (W, y1g - y0g), gb + (255,)), Image.new("RGBA", (W, y1g - y0g), gt + (255,)), grad.resize((W, y1g - y0g)))
        g.paste(col_img, (0, y0g)); g.paste(gb + (255,), (0, y1g, W, H))
        base.paste(g, (0, 0), mask)
    return (round(x0 - st), round(y + size * 0.08 - st), round(x0 + total + st), round(y + asc + desc + st)), size


def stack(base, lines, bottom=BOTTOM, x=None, align="center", gap=6, max_w=1180, halo=None):
    """lines: [(segs, size)] 위에서 아래 순서. 아래 줄부터 겹치지 않게 쌓는다."""
    boxes, cur = [], bottom
    for segs, size in reversed(lines):
        f = ImageFont.truetype(F9, size); asc, desc = f.getmetrics()
        tb, _ = text_line(base, segs, size, x=x, bottom=cur, align=align, max_w=max_w, halo=halo)
        boxes.append(tb)
        cur = cur - (asc + desc) + round(size * 0.10) - gap
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def ink_box(t, size):
    """글자 잉크의 위·아래 끝(그리기 기준 y에서의 거리)."""
    f = ImageFont.truetype(F9, size); _, top, _, bot = f.getbbox(t)
    return top, bot


def ov(a, b, m=0):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])


def tile(ctx, name, size):
    """실제 앱 아이콘을 투명 여백 없이 size 크기로. Notion은 흰 둥근 칸 위에 얹는다."""
    if name == "notion":
        t = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), round(size * 0.22), fill=255)
        t.paste(Image.new("RGBA", (size, size), WHITE + (255,)), (0, 0), m)
        c = Image.open(ctx.logos["notion"]).convert("RGBA"); c = c.crop(c.getchannel("A").getbbox())
        s = round(size * 0.74); c = c.resize((s, round(c.height * s / c.width)), Image.LANCZOS)
        t.alpha_composite(c, ((size - c.width) // 2, (size - c.height) // 2))
        return t
    im = Image.open(ctx.logos[name]).convert("RGBA"); im = im.crop(im.getchannel("A").getbbox())
    return im.resize((size, round(im.height * size / im.width)), Image.LANCZOS)


def put(base, im, center, angle=0.0, halo=None, alpha=1.0):
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: round(v * alpha)))
    x, y = round(center[0] - im.width / 2), round(center[1] - im.height / 2)
    if halo:
        glow(base, center, int(max(im.size) * 0.62), halo, 190, int(max(im.size) * 0.22))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, round(150 * alpha)), (x + 6, y + 12, x + im.width + 6, y + im.height + 12), im.getchannel("A"))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    base.alpha_composite(im, (x, y))
    return (x, y, x + im.width, y + im.height)


def badge(base, center, kind, r=30):
    d = ImageDraw.Draw(base); cx, cy = center
    fill = (40, 200, 90) if kind == "check" else (120, 130, 160)
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=WHITE)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    if kind == "check":
        d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=WHITE, width=max(6, r // 4), joint="curve")
    else:
        f = ImageFont.truetype(F9, round(r * 1.5)); d.text((cx, cy + 2), "?", font=f, fill=WHITE, anchor="mm")
    return (cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4)


def pill_size(text, h=66):
    fl = ImageFont.truetype(F8, round(h * 0.52))
    return fl.getlength(text) + 56, h


def pill(base, text, x, cy, h=66):
    """소주제 표지: 남색 바탕, 노란 테두리, 흰 글자."""
    w, h = pill_size(text, h)
    fl = ImageFont.truetype(F8, round(h * 0.52)); y = round(cy - h / 2)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(10, 18, 52, 235), outline=YELLOW + (255,), width=4)
    d.text((x + w / 2, y + h / 2 + 1), text, font=fl, fill=WHITE, anchor="mm")
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 4, y + 8, x + w + 4, y + h + 8), h // 2, fill=(0, 0, 0, 160))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); base.alpha_composite(lay)
    return (x, y, round(x + w), y + h)


def tag(base, text, x, y, fill, ink, size=30, center=False):
    """작은 표지(노란 알약 또는 빨간 상자)."""
    f = ImageFont.truetype(F9, size); w = f.getlength(text) + 36; h = round(size * 1.6)
    if center:
        x = round((W - w) / 2)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x, y, x + w, y + h), h // 2 if fill != RED else 10, fill=fill + (255,))
    d.text((x + w / 2, y + h / 2 + 1), text, font=f, fill=ink, anchor="mm")
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 3, y + 6, x + w + 3, y + h + 6), 10, fill=(0, 0, 0, 150))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); base.alpha_composite(lay)
    return (x, y, round(x + w), y + h)


def arrow(base, p0, p1, bend, col, width=26, glow_col=None):
    """두 점을 잇는 휘어진 화살표(2차 곡선)."""
    cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - bend
    pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * cx + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * cy + t * t * p1[1]) for t in [i / 40 for i in range(37)]]
    ex, ey = p1; px, py = pts[-1]; a = math.atan2(ey - py, ex - px); hl = width * 2.1
    head = [(ex, ey), (ex - hl * math.cos(a - 0.55), ey - hl * math.sin(a - 0.55)), (ex - hl * math.cos(a + 0.55), ey - hl * math.sin(a + 0.55))]
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line(pts, fill=col + (255,), width=width, joint="curve"); d.polygon(head, fill=col + (255,))
    if glow_col:
        g = Image.new("RGBA", base.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
        dg.line(pts, fill=glow_col + (200,), width=width * 3, joint="curve"); dg.polygon(head, fill=glow_col + (200,))
        base.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), (0, 0), lay.getchannel("A"))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)).transform(base.size, Image.AFFINE, (1, 0, -4, 0, 1, -8)))
    base.alpha_composite(lay)
    xs = [p[0] for p in pts] + [h[0] for h in head]; ys = [p[1] for p in pts] + [h[1] for h in head]
    return (min(xs), min(ys), max(xs), max(ys))


def link(base, p0, p1, col=YELLOW, width=8):
    """두 아이콘을 잇는 빛나는 연결선."""
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line((tuple(p0), tuple(p1)), fill=col + (255,), width=width)
    g = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(g).line((tuple(p0), tuple(p1)), fill=col + (170,), width=width * 4)
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(12))); base.alpha_composite(lay)


def gold_tile(size, text):
    """금색 둥근 칸에 짧은 글자(예: Plus). 실제 로고가 아닌 설명용 칸."""
    t = Image.new("RGBA", (size, size), (0, 0, 0, 0)); m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), round(size * 0.22), fill=255)
    g = Image.linear_gradient("L").resize((size, size))
    col = Image.composite(Image.new("RGBA", (size, size), (255, 170, 30, 255)), Image.new("RGBA", (size, size), (255, 232, 120, 255)), g)
    t.paste(col, (0, 0), m)
    f = ImageFont.truetype(F9, round(size * 0.3)); ImageDraw.Draw(t).text((size / 2, size / 2 + 2), text, font=f, fill=(40, 24, 0), anchor="mm")
    return t


def shear(layer, k=0.16):
    """글자 층을 오른쪽으로 기울인다(기울임꼴). 아래 기준선은 그대로."""
    return layer.transform(layer.size, Image.AFFINE, (1, k, -k * H, 0, 1, 0), resample=Image.BICUBIC)


def round_crop(ctx, name, box, size):
    """장면 일부를 둥글게 잘라 작은 메달로(흰 테두리)."""
    im = bg(ctx, name).crop(tuple(box)).resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new("RGBA", (size + 16, size + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size + 15, size + 15), fill=WHITE + (255,))
    out.paste(im, (8, 8), m)
    return out


def two_lines(base, seg1, s1, seg2, s2, ink_bottom=618, gap=18, x=None, align="center", halo=None, stroke=None):
    """두 줄을 잉크 기준으로 아래에서 위로 쌓는다. 반환: (글자 상자, 윗줄 잉크 위 끝)."""
    t1 = "".join(s[0] for s in seg1); t2 = "".join(s[0] for s in seg2)
    it2, ib2 = ink_box(t2, s2); y2 = ink_bottom - ib2
    b2, _ = text_line(base, seg2, s2, x=x, top=y2, align=align, halo=halo, stroke=stroke)
    it1, ib1 = ink_box(t1, s1); y1 = y2 + it2 - gap - ib1
    b1, _ = text_line(base, seg1, s1, x=x, top=y1, align=align, halo=halo, stroke=stroke)
    st = stroke or max(6, round(s2 * 0.075))   # 아래 끝은 글꼴 높이가 아니라 실제 잉크 + 테두리 기준
    return (min(b1[0], b2[0]), b1[1], max(b1[2], b2[2]), ink_bottom + st + 2), y1 + it1


def key_segs(t, key, base_col, key_col):
    """줄 t에서 핵심어 key만 다른 색으로."""
    i = t.find(key) if key else -1
    if i < 0:
        return [(t, base_col, None)]
    segs = [(t[:i], base_col, None), (key, key_col, None), (t[i + len(key):], base_col, None)]
    return [s for s in segs if s[0]]
