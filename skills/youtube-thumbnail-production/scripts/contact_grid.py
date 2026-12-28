#!/usr/bin/env python3
"""썸네일 비교판을 바둑판 좌표로 만든다. 가로 A·B·C…(열), 세로 1·2·3…(행). 칸마다 좌표(A1 등)를 썸네일 바로 위에 쓴다.
사용자가 "B2"처럼 글자로 바로 가리킬 수 있게 하는 것이 목적이다.

사용: python3 contact_grid.py <spec.json> <out.jpg>
spec.json = {
  "title": "비교판 제목(선택)",
  "cols": ["01 ChatGPT 가입과 Plus 결제", ...],      # 열 머리 설명. 좌표 글자 A·B·C는 자동
  "rows": ["F1 주인공 장면형", ...],                 # 행 머리 설명. 좌표 숫자 1·2·3은 자동
  "cells": [["path/A1.png", "path/B1.png", ...], ...],  # rows × cols. null = 빈 칸(아무것도 그리지 않음), 없는 파일 = "없음" 상자
  "cell_w": 480                                       # 선택, 칸 너비(px)
}
좌표 글자는 썸네일 그림 위에 겹치지 않는다. 썸네일 파일 자체에는 아무것도 쓰지 않는다.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _font(name):
    try:
        from thumbkit.core import find_font
        return find_font(name)
    except Exception:
        return None


BOLD = _font("Paperlogy-8ExtraBold.ttf") or _font("Paperlogy-9Black.ttf")
REG = _font("Paperlogy-5Medium.ttf") or BOLD
BG, INK, MUTED, BADGE, LINE = (238, 240, 246), (20, 26, 51), (90, 97, 128), (255, 210, 31), (213, 217, 230)


def font(path, size):
    for p in (path, "/System/Library/Fonts/AppleSDGothicNeo.ttc", "C:/Windows/Fonts/malgun.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except (OSError, TypeError):
            continue
    return ImageFont.load_default()


def fit(d, text, f, w):
    """칸 너비를 넘으면 말줄임."""
    if d.textlength(text, font=f) <= w:
        return text
    while text and d.textlength(text + "…", font=f) > w:
        text = text[:-1]
    return text + "…"


def wrap2(d, text, f, w):
    """행 머리 설명을 최대 2줄로 나눈다. 넘치면 둘째 줄을 말줄임."""
    if d.textlength(text, font=f) <= w:
        return [text]
    words, line1 = text.split(" "), ""
    for k in range(len(words), 0, -1):
        cand = " ".join(words[:k])
        if d.textlength(cand, font=f) <= w:
            line1 = cand; rest = " ".join(words[k:]); break
    else:
        line1, rest = fit(d, text, f, w), ""
    return [line1, fit(d, rest, f, w)] if rest else [line1]


def main(spec_path, out):
    sp = json.load(open(spec_path))
    cols, rows, cells = sp["cols"], sp["rows"], sp["cells"]
    cw = sp.get("cell_w", 480); ch = round(cw * 9 / 16)
    pad, head_w, col_h, cap_h = 24, 260, 64, 40
    title_h = 56 if sp.get("title") else 0
    W = pad * 2 + head_w + len(cols) * (cw + pad)
    H = pad * 2 + title_h + col_h + len(rows) * (cap_h + ch + pad)
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    fb, fbig, fs, fbadge = font(BOLD, 26), font(BOLD, 40), font(REG, 20), font(BOLD, 22)
    y0 = pad
    if title_h:
        tf = fb   # 긴 제목은 판 너비에 맞게 글자를 줄인다
        for sz in range(26, 13, -1):
            tf = font(BOLD, sz)
            if d.textlength(sp["title"], font=tf) <= W - 2 * pad:
                break
        d.text((pad, y0), fit(d, sp["title"], tf, W - 2 * pad), font=tf, fill=INK); y0 += title_h
    for j, c in enumerate(cols):  # 열 머리: 큰 A·B·C + 설명
        x = pad + head_w + j * (cw + pad)
        L = chr(ord("A") + j)
        d.text((x, y0 + 8), L, font=fbig, fill=INK)
        d.text((x + 44, y0 + 22), fit(d, c, fs, cw - 50), font=fs, fill=MUTED)
    y0 += col_h
    for i, r in enumerate(rows):
        y = y0 + i * (cap_h + ch + pad)
        d.line((pad, y - pad // 2, W - pad, y - pad // 2), fill=LINE, width=2)
        d.text((pad, y + cap_h - 6), str(i + 1), font=fbig, fill=INK)  # 행 머리: 큰 숫자 + 설명(최대 2줄)
        lx = pad + d.textlength(str(i + 1), font=fbig) + 12
        for k, ln in enumerate(wrap2(d, r, fs, head_w - (lx - pad) - 8)):
            d.text((lx, y + cap_h + 8 + k * 26), ln, font=fs, fill=MUTED)
        for j in range(len(cols)):
            x = pad + head_w + j * (cw + pad)
            p = cells[i][j] if j < len(cells[i]) else None
            if p is None:   # 빈 칸: 좌표도 그리지 않음
                continue
            co = f"{chr(ord('A') + j)}{i + 1}"
            bw = d.textlength(co, font=fbadge) + 20
            d.rounded_rectangle((x, y + 4, x + bw, y + cap_h - 6), 6, fill=BADGE)
            d.text((x + 10, y + 8), co, font=fbadge, fill=INK)
            if Path(p).exists():
                t = Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS)
                im.paste(t, (x, y + cap_h))
            else:
                d.rectangle((x, y + cap_h, x + cw, y + cap_h + ch), outline=LINE, width=2)
                d.text((x + cw / 2, y + cap_h + ch / 2), "없음", font=fs, fill=MUTED, anchor="mm")
    im.save(out, quality=90)
    print(out, im.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
