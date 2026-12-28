#!/bin/bash
# 사용: gen_bg.sh <작업 폴더> <이름> [참고 이미지]
#   <작업 폴더>/01_concepts/prompts/G-<이름>.txt 로 Codex 이미지 1장 생성 → <작업 폴더>/02_variations/bg/bg-<이름>.png (덮어쓰지 않음)
#   참고 이미지를 주면 첨부한다(실제 로고 모양을 지키게 할 때). 여러 장은 & 로 동시에 돌려도 된다.
J="$1"; n="$2"; ref="$3"; out="$J/02_variations/bg/bg-$n.png"; log="$J/02_variations/bg/codex_$n.log"
mkdir -p "$J/02_variations/bg"
[ -e "$out" ] && { echo "이미 있음: $out"; exit 1; }
img=(); [ -n "$ref" ] && img=(--image="$ref")
cd "$J/02_variations/bg" && codex exec --skip-git-repo-check -s read-only -c model_reasoning_effort='"medium"' "${img[@]}" "$(cat "$J/01_concepts/prompts/G-$n.txt")" </dev/null >"$log" 2>&1
p=$(grep -oE "/[^ ]*generated_images/[^ ]*\.png" "$log" | tail -1)
[ -f "$p" ] && cp -n "$p" "$out" && echo "$n OK $(python3 -c 'import sys; from PIL import Image; print("%dx%d" % Image.open(sys.argv[1]).size)' "$out") <- $p" || echo "$n FAIL (log $log)"
