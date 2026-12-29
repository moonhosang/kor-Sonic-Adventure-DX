# 이 패치를 만든 방법

Claude Code(Claude Opus 5.6)로 만들었습니다.

## A. 번역문으로 다시 만들기
1. Python 3.12에서 `pip install -r requirements.txt`. 글꼴 `NotoSansKR-VF.ttf`가 Windows 글꼴 폴더에 있어야 합니다.
2. 저장소를 게임 폴더 안에 두고, **패치하지 않은 원본 파일**을 `backup/`에 복사합니다.
   - `Sonic Adventure DX.exe`, `Data/StringData/test_translation.xml` → `backup/`
   - `system/FONTDATA0.BIN`, `system/SOC_fontdata0.bin`, `system/*_E.BIN`, 그리고 `work/images.txt`의 `[ ]`에 적힌 그림 파일 → `backup/system/` (하위 폴더 유지)
3. `python -X utf8 tools/build.py` 로 `work/payload.bin`을 만듭니다(약 30초).
4. `compile.bat` 으로 exe를 만듭니다.

번역은 `work/ko.tsv`(자막과 대사), `work/images.txt`(그림 글자), `work/launcher.txt`(설정 창)를 고치면 됩니다.
`python -X utf8 tools/images.py <폴더>`는 다시 그린 그림을 한눈에 볼 수 있는 미리보기로 저장합니다.

## B. 처음부터 번역하기
1. 실행 파일의 자막 포인터 표와 `system\*_E.BIN`에서 영어 문장을 뽑아 중복을 빼고 4,826줄을 6개 묶음으로 나눕니다.
2. 묶음마다 작업자 하나씩, 6개를 동시에 번역합니다. 지시 내용:
   > GLOSSARY.md를 먼저 끝까지 읽고 반드시 따른다. 모든 줄을 직접, 빠짐없이 자연스러운 한국어로 번역한다. 요약, 문장 누락, 기계 번역, 스크립트 치환은 금지. 결과를 스스로 검사해 번호 누락, 머리표, 줄 수, 폭(한글 20자), 쓸 수 없는 글자 오류가 0이 될 때까지 고친다.
3. 묶음끼리 갈린 표기를 통일합니다.

## 기술 메모
- 영어판도 글자 표에 0x80~0xFF 첫 바이트와 전각 글꼴이 연결되어 있어 2바이트 글자가 나옵니다. 일본어판이 쓰지 않는 글꼴 칸(첫 바이트 0xA0~0xAF, 2,992칸)에 완성형 한글 2,350자를 그려 넣었습니다. 글꼴은 `FONTDATA0.BIN`(1비트)과 `SOC_fontdata0.bin`(ARGB4444) 두 벌입니다.
- 실행 파일 수정은 세 가지입니다. ① `.kor` 구역을 덧붙여 한국어 문장을 넣고 자막 포인터 2,490개를 그쪽으로 돌림 ② 전각 글자 간격 24→21 ③ 차오 가든 글자 해독 함수가 영어에서도 2바이트를 읽게 함.
- 그림 글자는 PVM/PVR(ARGB1555/4444, 직선·트위들)과 DDS(DXT1/DXT5)입니다. 바뀐 화소나 4x4 블록만 다시 씁니다. 버튼 그림은 원본에서 찾아 그대로 옮깁니다.
