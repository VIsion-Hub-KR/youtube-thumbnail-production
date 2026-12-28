"""1차 시안 7스타일. 편마다 다른 값(문구·아이콘·화면·생성 배경·좌표)은 작업 명세(job.json)의 편 항목에서 읽는다.
번호와 이름:
  1 주인공 장면형  2 아이콘 연결형  3 실제 화면형  4 에너지 고리 로고형
  5 결과 카드 흐름형  6 3D 캐릭터 장면형  7 검은 바탕 도식형
각 함수는 (ctx, ep) → (1280×720 RGBA, 문구 상자, [(이름, 상자)]).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from .core import (W, H, F9, YELLOW, WHITE, CYAN, GREEN, RED, HALO, BOTTOM, COLORS, scene, bg, glow, card, text_line,
                   stack, ink_box, tile, put, badge, pill, pill_size, tag, arrow, link, gold_tile, shear, round_crop,
                   two_lines, key_segs)

NAMES = ["주인공 장면형", "아이콘 연결형", "실제 화면형", "에너지 고리 로고형", "결과 카드 흐름형", "3D 캐릭터 장면형", "검은 바탕 도식형"]
# 큰 문구 기본형: 소주제 표지 38px(높이 73) → 흰 윗줄 112 → 노란 아랫줄 128, 잉크 간격 20·22
STACK = {"s1": 112, "s2": 128, "pill_h": 73, "gap_pill": 20, "gap_line": 22, "ink_bottom": 618}
S1_NOPILL = 124   # 소주제가 없을 때 윗줄 크기(아랫줄 152)


def titles(ep):
    return ep["title"][0], ep["title"][1]


def title_stack(base, ep):
    t1, t2 = titles(ep)
    it2, ib2 = ink_box(t2, STACK["s2"]); y2 = STACK["ink_bottom"] - ib2
    tb2, s2 = text_line(base, [(t2, YELLOW, None)], STACK["s2"], top=y2, max_w=1180, halo=HALO)
    assert s2 == STACK["s2"], "아랫줄이 너무 넓어 글자가 줄어듦"
    it1, ib1 = ink_box(t1, STACK["s1"]); y1 = y2 + it2 - STACK["gap_line"] - ib1
    tb1, _ = text_line(base, [(t1, WHITE, None)], STACK["s1"], top=y1, halo=HALO)
    ph = STACK["pill_h"]; pw = pill_size(ep["tag"], ph)[0]
    pb = pill(base, ep["tag"], round((W - pw) / 2), y1 + it1 - STACK["gap_pill"] - ph / 2, h=ph)
    st = max(6, round(STACK["s2"] * 0.075))
    return (min(tb1[0], tb2[0], pb[0]), pb[1], max(tb1[2], tb2[2], pb[2]), STACK["ink_bottom"] + st + 2)


def title_center(base, ep, s2=152, bottom=BOTTOM, max_w=1210):
    """기본형 큰 문구. 소주제가 있으면 [표지 / 흰 줄 / 노란 줄], 없으면 흰 줄을 크게 가운데에."""
    if ep.get("tag"):
        return title_stack(base, ep)
    t1, t2 = titles(ep)
    tb2, s2 = text_line(base, [(t2, YELLOW, None)], s2, bottom=bottom, max_w=max_w, halo=HALO)
    f2 = ImageFont.truetype(F9, s2); a2, d2 = f2.getmetrics()
    b1 = bottom - (a2 + d2) + round(s2 * 0.10) - 6
    tb1, _ = text_line(base, [(t1, WHITE, None)], S1_NOPILL, bottom=b1 + round(S1_NOPILL * 0.06), halo=HALO)
    return (min(tb1[0], tb2[0]), tb1[1], max(tb1[2], tb2[2]), tb2[3])


def _icons(ctx, b, objs, icons):
    """[[이름, 크기, [x, y], (각도), (빛 [r,g,b])], ...]"""
    for ic in icons:
        name, size, c = ic[0], ic[1], tuple(ic[2])
        angle = ic[3] if len(ic) > 3 and ic[3] is not None else 0.0
        halo = tuple(ic[4]) if len(ic) > 4 and ic[4] else None
        objs.append((name, put(b, tile(ctx, name, size), c, angle=angle, halo=halo)))


def S1(ctx, ep):
    """주인공 장면형: 편마다 생성한 3D 주인공(위쪽 약 40%) + 실제 앱 아이콘 + 기본형 큰 문구."""
    sp = ep["s1"]; b = scene(ctx, sp); objs = [(n, tuple(bx)) for n, bx in sp.get("objs", [])]
    _icons(ctx, b, objs, sp.get("icons", []))
    tb = title_center(b, ep, bottom=BOTTOM + 20)   # 문구를 20px 내려 주인공과 띄움
    return b, tb, objs


def S2(ctx, ep):
    """아이콘 연결형: 빛 고리 3개(시작 앱 → 연결 앱 둘). 연결 전이면 흐림·물음표, 연결 후면 체크. 가운데 주인공 메달."""
    sp = ep.get("s2", {}); dy = 26
    b = bg(ctx, sp.get("bg", "flow"), dy); objs = []
    rings = [(268, 187 - dy), (775, 187 - dy), (1058, 187 - dy)]
    chain = sp.get("chain", ["codex", "slack", "notion"])
    objs.append((chain[0], put(b, tile(ctx, chain[0], 150), rings[0], halo=(120, 110, 255))))
    dim = sp.get("dim", False)
    for nm, c in zip(chain[1:], rings[1:]):
        bx = put(b, tile(ctx, nm, 150), c, halo=None if dim else (255, 120, 230), alpha=0.45 if dim else 1.0)
        objs.append((nm, bx)); objs.append((nm + "-badge", badge(b, (bx[2] - 12, bx[1] + 12), "q" if dim else "check")))
    if sp.get("medal"):
        m = sp["medal"]
        objs.append(("medal", put(b, round_crop(ctx, m["bg"], m["box"], 136), (522, 187 - dy), halo=(255, 200, 80))))
    tb = title_center(b, ep)
    return b, tb, objs


def S3(ctx, ep):
    """실제 화면형: 왼쪽 큰 문구 3줄, 오른쪽 기울인 실제 화면 + 아이콘(카드 왼쪽 아래 모서리)."""
    sp = ep.get("s3", {}); b = bg(ctx, sp.get("bg", "screen")); objs = []
    p, crop = ep["screen"]
    objs.append(("screen", card(b, ctx.path(p), crop, 420, (1010, 335), -6, halo=(150, 90, 255))))
    sx0, sy1 = objs[-1][1][0], objs[-1][1][3]
    objs.append(("accent", put(b, tile(ctx, sp.get("accent_icon", "codex"), 118), (sx0 + 30, sy1 - 34), halo=(120, 110, 255))))
    ls = ep["title3"]
    tb = stack(b, [([(t, WHITE if i == 0 else YELLOW, None)], sz) for i, (t, sz) in enumerate(ls)],
               x=56, align="left", max_w=700, halo=HALO)
    if not ep.get("tag"):
        return b, tb, objs
    pb = pill(b, ep["tag"], 56, tb[1] - 52)
    return b, (tb[0], pb[1], max(tb[2], pb[2]), tb[3]), objs


def S4(ctx, ep):
    """에너지 고리 로고형: 우주 + 불꽃/번개 고리 속 큰 3D 로고. “따옴표” 노란 줄 + 하늘색 핵심어 흰 줄."""
    sp = ep["s4"]; b = scene(ctx, sp); objs = [("ring", tuple(sp["ring"]))] if sp.get("ring") else []
    _icons(ctx, b, objs, sp.get("icons", []))
    t1, t2 = titles(ep)
    tb, _ = two_lines(b, [(f"“{t1}”", YELLOW, None)], 116, key_segs(t2, ep.get("key"), WHITE, CYAN), 116, ink_bottom=612, gap=20, stroke=12)   # 612: 넓은 아랫줄도 재생시간 자리(y≥630) 위
    return b, tb, objs


def S5(ctx, ep):
    """결과 카드 흐름형: 검은 바탕, 빛나는 앱 아이콘 → 빛 화살표 → 실제 화면 카드 2~3장. 아래 기울인 큰 글자, 빨간 표지."""
    b = Image.new("RGBA", (W, H), (4, 4, 8, 255)); objs = []
    main = ep["main_icon"]
    gc = tuple(ep["s5_glow"]) if ep.get("s5_glow") else ((60, 220, 120) if main == "chatgpt" else (70, 130, 255))
    glow(b, (260, 230), 220, gc, 120, 90); glow(b, (900, 230), 300, (150, 60, 255), 70, 120)
    for i in range(14):
        y = 40 + i * 27; x0 = 40 + (i * 97) % 380
        ln = Image.new("RGBA", b.size, (0, 0, 0, 0))
        ImageDraw.Draw(ln).line((x0, y + 60, x0 + 380, y - 40), fill=gc + (60,), width=3)
        b.alpha_composite(ln.filter(ImageFilter.GaussianBlur(2)))
    if ep.get("tag"):
        objs.append(("tag", tag(b, ep["tag"], 40, 26, RED, YELLOW, size=30)))
    ic = put(b, tile(ctx, main, 230), (250, 245), halo=gc); objs.append(("icon", ic))
    cards = ep["cards"][:3]; n = len(cards)
    xs = {1: [880], 2: [760, 1010], 3: [700, 900, 1100]}[n]; angs = {1: [-4], 2: [-7, 6], 3: [-8, 0, 8]}[n]; wid = {1: 420, 2: 330, 3: 270}[n]
    for (p, crop), x, a in zip(cards, xs, angs):
        objs.append(("card", card(b, ctx.path(p), crop, wid, (x, 232), a, halo=None)))
    objs.append(("arrow", arrow(b, (ic[2] + 8, 250), (min(o[1][0] for o in objs if o[0] == "card") - 18, 240), 50, (255, 90, 200), 24, glow_col=(200, 60, 255))))
    t1, t2 = titles(ep)
    lay = Image.new("RGBA", b.size, (0, 0, 0, 0))
    tb, _ = two_lines(lay, [(t1, WHITE, None)], 112, key_segs(t2, ep.get("key"), WHITE, GREEN), 128, ink_bottom=612, gap=14,
                      x=58, align="left", stroke=11)
    b.alpha_composite(shear(lay))
    return b, (tb[0], tb[1], min(W, tb[2] + 20), tb[3]), objs


def S6(ctx, ep):
    """3D 캐릭터 장면형: 로고가 귀여운 캐릭터가 된 따뜻한 장면. 왼쪽 아래 [빨간 표지] 흰 줄 + 색 그라데이션 줄."""
    sp = ep["s6"]; b = bg(ctx, sp["bg"]); objs = []
    sh = Image.new("RGBA", b.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((0, 420, W, H), fill=(6, 6, 14, 210))
    b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(70)))
    if sp.get("bubble"):   # 캐릭터 옆 말풍선에 실제 아이콘 2개
        bub = Image.new("RGBA", b.size, (0, 0, 0, 0)); d = ImageDraw.Draw(bub)
        d.rounded_rectangle((150, 70, 430, 210), 34, fill=(255, 255, 255, 245)); d.polygon([(380, 205), (440, 250), (330, 208)], fill=(255, 255, 255, 245))
        b.alpha_composite(bub)
        for nm, size, c in zip(sp["bubble"], (96, 92), ((226, 140), (352, 140))):
            objs.append((nm, put(b, tile(ctx, nm, size), c)))
    col = COLORS[sp.get("color", "mint")]
    t1, t2 = titles(ep)
    tb, top = two_lines(b, [(t1, WHITE, None)], 92, [(t2, col, None)], 132, ink_bottom=616, gap=16, x=44, align="left", stroke=8)
    if ep.get("tag"):
        tg = tag(b, ep["tag"], 46, round(top - 68), RED, WHITE, size=28); objs.append(("tag", tg))
        tb = (tb[0], tg[1], tb[2], tb[3])
    return b, tb, objs


def S7(ctx, ep):
    """검은 바탕 도식형: 실제 앱 아이콘으로 짧은 도식(화살표→칸, 가운데 허브, 화살표→화면 카드). 빨간 표지, 아래 가운데 흰·노란 줄."""
    sp = ep["s7"]; b = Image.new("RGBA", (W, H), (0, 0, 0, 255)); objs = []
    glow(b, (640, 230), 330, (255, 150, 40), 55, 140)
    hal = lambda nm: (60, 220, 150) if nm == "chatgpt" else (90, 140, 255)
    if sp["kind"] == "to_tile":      # 앱 → 화살표 → 금색 설명 칸(체크)
        ic = put(b, tile(ctx, sp["from"], 210), (420, 240), halo=hal(sp["from"])); objs.append((sp["from"], ic))
        pl = put(b, gold_tile(210, sp["tile_text"]), (860, 240), halo=(255, 190, 60)); objs.append(("tile", pl))
        objs.append(("arrow", arrow(b, (ic[2] + 16, 240), (pl[0] - 18, 240), 40, YELLOW, 20)))
        objs.append(("check", badge(b, (pl[2] - 14, pl[1] + 14), "check", 34)))
    elif sp["kind"] == "hub":        # 가운데 앱과 양쪽 앱을 연결선으로 잇고 체크
        cx = (640, 250); spokes = sp["spokes"]
        pos = {1: [(960, 250)], 2: [(320, 250), (960, 250)]}[len(spokes)]
        for p_ in pos:
            link(b, cx, p_)
        objs.append((sp["center"], put(b, tile(ctx, sp["center"], 220), cx, halo=hal(sp["center"]))))
        for nm, p_ in zip(spokes, pos):
            bx = put(b, tile(ctx, nm, 150), p_); objs.append((nm, bx)); objs.append((nm + "-check", badge(b, (bx[2] - 10, bx[1] + 10), "check", 28)))
    else:                            # to_card: 앱 → 화살표 → 실제 화면 카드
        ic = put(b, tile(ctx, sp["from"], 200), (330, 250), halo=hal(sp["from"])); objs.append((sp["from"], ic))
        p, crop = sp["card"]; cd = card(b, ctx.path(p), crop, 470, (850, 250), -3, halo=None); objs.append(("card", cd))
        objs.append(("arrow", arrow(b, (ic[2] + 14, 250), (cd[0] - 16, 252), 40, YELLOW, 20)))
    if ep.get("tag"):
        objs.append(("tag", tag(b, ep["tag"], 34, 28, RED, WHITE, size=30)))
    t1, t2 = titles(ep)
    tb, _ = two_lines(b, [(t1, WHITE, None)], 92, [(t2, YELLOW, None)], 104, ink_bottom=612, gap=18, stroke=8)
    return b, tb, objs


STYLES = [S1, S2, S3, S4, S5, S6, S7]
