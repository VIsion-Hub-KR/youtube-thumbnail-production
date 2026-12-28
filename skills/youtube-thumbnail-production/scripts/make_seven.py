#!/usr/bin/env python3
"""1차 시안 7스타일 × 편. 처음에는 작은 미리보기(가로 250, 세로 141)만 만들고, 사용자가 칸을 고르면 그 칸만 1280×720으로 만든다.

사용:
  python3 make_seven.py <job.json> <판>                    미리보기 7×편 + 바둑판(가로 = 편 A·B·C…, 세로 = 스타일 1~7)
  python3 make_seven.py <job.json> <판> --final A1,C4      고른 칸만 1280×720 (칸 = 편 글자 + 스타일 번호)
  추가: --styles 1,4,7  --eps 01,02-1  --out <폴더>        (덮어쓰지 않음, --out은 확인용 전체 크기 출력)

job.json 형식은 references/seven-styles.md를 본다.
"""
import argparse, json, subprocess, sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thumbkit.core import Ctx, W, H, DUR, ov            # noqa: E402
from thumbkit.styles import STYLES, NAMES                # noqa: E402

PREVIEW = (250, 141)
GRID = Path(__file__).resolve().parent / "contact_grid.py"


def check(tb, objs):
    body = [(n, o) for n, o in objs if n != "ring"]   # 고리 빛·표지는 문구와 겹치도록 설계한 것이라 겹침 목록에서 뺀다
    return {"text_box": [round(v) for v in tb], "overlaps": [n for n, o in objs if n not in ("ring", "tag") and ov(tb, o)],
            "dur_clear": not ov(tb, DUR) and not any(ov(o, DUR) for _, o in body)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job"); ap.add_argument("ver")
    ap.add_argument("--final"); ap.add_argument("--styles"); ap.add_argument("--eps"); ap.add_argument("--out")
    a = ap.parse_args()
    job = json.load(open(a.job))
    root = Path(job.get("root", ".")).expanduser()
    if not root.is_absolute():   # 작업 명세 파일 위치 기준
        root = (Path(a.job).resolve().parent / root).resolve()
    job["root"] = str(root); ctx = Ctx(root, job["logos"])
    eps = [e for e in job["episodes"] if not a.eps or e["id"] in a.eps.split(",")]
    letter = {e["id"]: chr(65 + i) for i, e in enumerate(job["episodes"])}
    styles = [int(s) for s in a.styles.split(",")] if a.styles else list(range(1, 8))
    var = Path(job["root"]) / "02_variations"
    if a.final:   # 고른 칸만 전체 크기
        pick = {(c[0].upper(), int(c[1:])) for c in a.final.split(",")}
        out_dir = var / "master"
    elif a.out:
        pick = None; out_dir = Path(a.out)
    else:
        pick = None; out_dir = var / "preview"
    out_dir.mkdir(parents=True, exist_ok=True)
    rep, cells = {}, {}
    for s in styles:
        for ep in eps:
            co = f"{letter[ep['id']]}{s}"
            if pick is not None and (co[0], s) not in pick:
                continue
            full = a.final or a.out
            out = out_dir / (f"S{s}_{ep['id']}_{a.ver}.png" if full else f"S{s}_{ep['id']}_{a.ver}_250.png")
            if out.exists():
                sys.exit(f"이미 있음: {out}")
            im, tb, objs = STYLES[s - 1](ctx, ep)
            im = im.convert("RGB")
            (im if full else im.resize(PREVIEW, Image.LANCZOS)).save(out, optimize=True)
            rep[co] = {"style": NAMES[s - 1], "ep": ep["id"], "file": str(out), **check(tb, objs)}
            cells[(s, ep["id"])] = str(out)
            print(co, NAMES[s - 1], ep["id"], json.dumps(rep[co]["overlaps"], ensure_ascii=False), "재생시간 자리", "비움" if rep[co]["dur_clear"] else "겹침")
    json.dump(rep, open(out_dir / f"check_{a.ver}.json", "w"), ensure_ascii=False, indent=1)
    if not (a.final or a.out):   # 미리보기 바둑판
        spec = {"title": f"{job.get('title', '썸네일')} 1차 시안 {a.ver} — 칸 이름으로 고르기(예: B4). 실제 크기 {PREVIEW[0]}×{PREVIEW[1]}",
                "cols": [f"{e['id']} {e.get('label', '')}".strip() for e in eps], "rows": NAMES,   # 행 번호 = 스타일 번호
                "cells": [[cells.get((s, e["id"])) for e in eps] for s in range(1, 8)], "cell_w": PREVIEW[0]}
        sp = var / f"시안_7스타일_{a.ver}.json"; json.dump(spec, open(sp, "w"), ensure_ascii=False, indent=1)
        board = var / f"시안_7스타일_{a.ver}.jpg"
        subprocess.run([sys.executable, str(GRID), str(sp), str(board)], check=True)


if __name__ == "__main__":
    main()
