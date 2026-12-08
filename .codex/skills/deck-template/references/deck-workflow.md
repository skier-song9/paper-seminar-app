# 등록된 양식으로 세미나 덱 만들기

이 절차는 `paper-seminar`가 만든 `seminars/<short-title>/` 폴더(또는 임의 프로젝트 폴더) 안에서 발표 덱을
만든다. 산출물은 `<folder>/<short-title>-seminar.pptx`, 생성 스크립트 `build/build_deck.py`, 대본 `script.md`.

## 1. 양식 고르기

- `python3 scripts/register_template.py list` 로 이름을 확인한다. 사용자가 양식을 말하지 않으면 **yonsei**를 쓴다.
  등록된 양식은 이 컴퓨터에만 있다(git에 올리지 않는다). 목록에 없으면 쓸 양식이나 등록할 `.pptx`를 사용자에게 묻는다.
- `references/templates/<name>/style.md`(규칙)와 `layouts.md`(레이아웃 이름)를 읽는다. `preview.jpg`가 있으면 본다.

## 2. build 폴더 준비

```text
seminars/<short-title>/
├── build/
│   ├── pptlib.py        # references/templates/<name>/pptlib.py 복사 (수정 금지)
│   └── build_deck.py    # 이 덱 전용. example_build_deck.py를 출발점으로
├── figures/             # paper-seminar가 뽑아 둔 그림
├── <short-title>-seminar.pptx
└── script.md
```

- `build_deck.py`의 `TEMPLATE`은 **스킬 안의 등록 파일을 절대 경로로** 가리킨다
  (`Path("<skill>/references/templates/<name>/template.pptx")`). 템플릿을 세미나 폴더로 복사하지 않는다(4MB).
  스킬 경로는 심링크를 따라 `~/.codex/skills/deck-template` 또는 `~/.claude/skills/deck-template`에서 찾는다.
- 실행: `cd build && uv run --with python-pptx --with lxml python build_deck.py`
  (`uv`가 없으면 `pip install python-pptx lxml` 후 `python3 build_deck.py`).

## 3. 슬라이드 구성 (논문 세미나 기본 골격)

표지 → 01 연구의 문제와 목적(2~3장) → 02 Related Works → 03 핵심 아이디어 → 04 핵심 방법론(3~4장) →
05 실험(데이터셋·주결과·ablation·효율) → 06 한계 → 07 Contributions 재점검 → 08 후속 연구 → 마무리.
20분 발표면 18~22장. 섹션 번호는 `header()`의 첫 인자. 그림은 `figures/`에서 `picture()`로 넣고 출처는 `source()`.
모든 슬라이드에 `notes()`로 2~3문장 요약을 남긴다.

## 4. 렌더 검수 (필수)

```bash
soffice --headless --convert-to pdf --outdir build <short-title>-seminar.pptx
pdftoppm -jpeg -r 50 build/<short-title>-seminar.pdf build/thumb      # thumb-01.jpg …
```

썸네일을 **모두 열어 보고** 넘침·겹침·잘림·교표와의 충돌을 고친 뒤 다시 빌드한다. 두 번 이상 반복한다.
`soffice`가 없으면 python-pptx로 저장만 하고, 보고서에 "렌더 검수를 하지 못했다"고 적는다.
`build/` 안의 pdf·thumb 파일은 검수 후 지워도 된다(스크립트와 pptlib는 남긴다).

## 5. 대본 `script.md`

```markdown
# <제목> 발표 대본 (<총 시간>, 발표 속도 기준)

## 슬라이드 1. 표지 (20초)
(읽을 문장 그대로)

## 슬라이드 2. <덱의 제목과 동일> (55초)
...
```

- 슬라이드 번호·제목은 덱과 1:1로 맞춘다. 덱을 고치면 대본도 고친다.
- 처음 나오는 용어는 대본 안에서 바로 풀어 준다. 표의 숫자는 읽어 주고 해석한다.
- 발표체 완성 문장만 쓴다("이 슬라이드는…" 같은 메타 문장 금지).

## 6. 끝내기 전 확인

- `len(prs.slides)`와 대본의 슬라이드 수가 같다.
- 모든 `picture()` 경로가 존재한다.
- 제목 글꼴·색·도형 규칙이 `style.md`와 어긋나지 않는다.
- 세미나 폴더에 임시 파일(`thumb-*.jpg`, `.~lock`)이 남지 않았다.
