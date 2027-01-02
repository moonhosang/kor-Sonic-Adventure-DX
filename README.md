# (kor) Sonic Adventure DX

Sonic Adventure DX (Steam) 비공식 한국어 패치입니다. 이야기 자막, 마을 사람들의 대사, 힌트, 차오 가든, 미션을 번역했고(고유 문장 4,826개), 메뉴와 임무 카드처럼 그림으로 된 글자도 한글로 다시 그렸습니다(300여 개).

![한국어 자막](images/ingame_boss.jpg)

**[패치 내려받기 (v1.0)](SonicAdventureDX_Korean_Patch_v1.0.zip)** (열린 화면에서 "Download raw file"을 누르세요)

## 설치
1. 게임을 종료합니다.
2. Steam 라이브러리에서 게임 우클릭 > 관리 > "로컬 파일 탐색"으로 게임 폴더를 열고, 그곳에 압축을 풉니다.

   ![Steam 라이브러리에서 게임 우클릭 > 관리 > 로컬 파일 탐색](images/steam_sonic_adventure_dx.png)

3. `SonicAdventureDX_Korean_Patch.exe`를 실행하고 "한국어 패치 설치"를 누릅니다.

   ![한국어 패치 설치 프로그램](images/installer.png)

   "Windows의 PC 보호" 창이 뜨면 "추가 정보 > 실행"을 누릅니다. 서명이 없는 프로그램이라 나오는 경고입니다.
4. 게임을 실행합니다. 영어 자리에 한국어가 들어가므로 **게임 옵션의 언어는 English**로 두세요.

   ![메인 메뉴](images/main_menu.jpg)

## 백신이 자꾸 막을 때
일부 백신이 서명 없는 설치기를 오진해 막거나 지울 수 있습니다. 먼저 백신의 **보호 기록에서 이 파일을 "허용" 또는 "복원"**한 뒤 다시 실행해 보세요. 그래도 자꾸 막으면, 내려받은 **`SonicAdventureDX_Korean_Patch.exe` 파일 하나만** 예외로 둘 수 있습니다(**마지막 방법**). 백신 전체를 끄지는 마세요.

1. 검색에 **"Windows 보안"**을 쳐서 엽니다.
2. **"바이러스 및 위협 방지"**를 누르고, "바이러스 및 위협 방지 설정" 아래의 **"설정 관리"**를 누릅니다.
3. 맨 아래 **"제외"**에서 **"제외 추가 또는 제거"**를 누릅니다. "예"가 뜨면 누릅니다.
4. **"제외 추가 > 파일"**을 누르고, 내려받은 **`SonicAdventureDX_Korean_Patch.exe`**를 고릅니다.

설치기는 한 번만 실행하므로, 설치가 끝나면 이 예외는 지워도 됩니다. 설치기가 하는 일은 공개된 소스 [`tools/Installer.cs`](tools/Installer.cs)에 모두 적혀 있습니다.

> 예외로 둔 파일은 백신이 검사하지 않습니다. 백신 전체를 끄지는 마세요.

## exe가 걱정된다면
소스는 [`tools/Installer.cs`](tools/Installer.cs) 파일 하나이고, 배포한 exe가 그 소스에서 나왔는지 직접 확인할 수 있습니다.

| 코드 | 하는 일 |
|---|---|
| `Find()` | 압축을 푼 위치와 Steam 라이브러리에서 게임 폴더를 찾음 (레지스트리는 Steam 설치 경로를 **읽기만** 함) |
| `Install()` | 고칠 파일이 모두 지원하는 원본인지 해시로 확인하고, 바뀌는 바이트만 고침. 하나라도 다르면 아무것도 바꾸지 않음 |
| `Restore()` | 되돌리기 기록(`KoreanPatch_undo.bin`)으로 원본과 바이트까지 같게 되돌림 |

- **게임 실행 파일(`Sonic Adventure DX.exe`)도 고칩니다.** 이 게임은 자막이 실행 파일 안에 있기 때문입니다. 한국어 문장을 뒤에 덧붙이고, 자막 위치, 글자 간격, 글자 읽는 방식만 바꿉니다. 자세한 내용은 [`PROMPTS.md`](PROMPTS.md)의 기술 메모에 있습니다.
- 인터넷 접속, 레지스트리 쓰기, 시작 프로그램 등록, 관리자 권한 요구가 없습니다.
- 게임 폴더에만 씁니다. 예외로, 명령줄(`/install`, `/restore`)로 실행해 실패하면 임시 폴더에 `sadxko_error.txt`를 남깁니다.

### 받은 파일 확인하기
| 파일 | MD5 | SHA-256 |
|---|---|---|
| `SonicAdventureDX_Korean_Patch_v1.0.zip` | <!--zip:md5-->`156af0bada9c84462344612a285d7d47`<!--/--> | <!--zip:sha256-->`36b3634c42ebc03d1542de9191c31f2cf03dddc15b3450bd65d01deefef65449`<!--/--> |
| `SonicAdventureDX_Korean_Patch.exe` | <!--exe:md5-->`b855cf6b035ef884b1ff15a29f59c178`<!--/--> | <!--exe:sha256-->`f58833f61c5c0a174130f0dc25f2f18a9ee9a88d3fef60020d2ed4dfa5f41d56`<!--/--> |
| `work/payload.bin` | <!--payload:md5-->`42c47fb9372bc7b7b5831c655bd560c2`<!--/--> | <!--payload:sha256-->`0ab9baf1b77cbd9b5bd22fe0a1ecfa034dce300b8897ecaddeee4ce7ef902ee6`<!--/--> |

### 직접 컴파일해서 비교하기
저장소를 내려받아 `compile.bat`을 실행하면 Windows에 들어 있는 C# 컴파일러로 `build\SonicAdventureDX_Korean_Patch.exe`를 만들고 해시를 보여 줍니다. 빌드 시각과 모듈 ID를 고정하므로 같은 컴파일러(14.8.10001.0)라면 값이 같습니다. 컴파일러 버전이 다르면 값은 다를 수 있지만 기능은 같습니다.

## 제거
설치기에서 "원본으로 복원"을 누릅니다. 복원에 필요하니 게임 폴더의 `KoreanPatch_undo.bin`은 지우지 마세요.

## 알아두기
- 원래의 Steam판 파일에만 설치됩니다. 다른 모드로 파일이 바뀌어 있으면 설치하지 않고 알려 줍니다. Steam에서 무결성 검사를 하면 영어로 돌아가니 다시 설치하세요.
- 음성은 바뀌지 않습니다.
- 메뉴, 캐릭터 선택, 첫 보스전까지의 자막, 차오 스타디움 입구의 대사는 게임에서 한국어로 나오는 것을 확인했습니다. **차오 가든의 버튼 안내 상자와 미션 카드, 게임 뒷부분은 아직 화면으로 확인하지 못했습니다.**
- 영어로 남는 것: "Create New File" 버튼, 로고와 스테이지 제목 띠, 캐릭터 이름 로고, 게임패드용 플레이 방법 그림과 버튼 배치 그림, 차오 가든 일부 메뉴 그림, 온라인 순위표, 제작진 목록, 사운드 테스트의 곡 제목, PDF 설명서.
- 번역은 Claude로 했으며 사람이 전체를 감수하지는 않았습니다. 잘리거나 어색한 글자는 Issues에 스크린샷으로 알려 주세요.

## 저장소 구성
- `GLOSSARY.md`: 용어집과 번역 지침
- `work/`: 번역문(`ko.tsv`, `images.txt`, `launcher.txt`), 문장이 들어갈 위치(`refs.json`), exe에 넣는 데이터(`payload.bin`). 영어 원문과 게임 파일은 올리지 않습니다.
- `tools/`: 빌드 도구와 설치기 소스
- `compile.bat`: exe를 직접 컴파일
- [`PROMPTS.md`](PROMPTS.md): 만든 방법과 다시 만드는 방법

## 글꼴과 권리
글꼴은 Noto Sans KR로 그렸습니다([SIL Open Font License 1.1](NOTO_LICENSE.txt)). 게임 원본 파일은 들어 있지 않으며 정품 게임이 필요합니다. Sonic, SEGA는 각 소유자의 상표이며 이 패치와 관련이 없습니다.

## 한국어 패치 목록
| 게임 | 한글 이름 | 공개한 날 | 최근 수정 |
|---|---|---|---|
| [Super Mega Baseball 4](https://github.com/moonhosang/kor-Super-Mega-Baseball-4) | 슈퍼 메가 베이스볼 4 | 2026-12-29 |  |
| [Field of Glory II](https://github.com/moonhosang/kor-Field-of-Glory-2) | 필드 오브 글로리 2 | 2026-12-30 |  |
| [Field of Glory II: Medieval](https://github.com/moonhosang/kor-Field-of-Glory-2-Medieval) | 필드 오브 글로리 2: 미디블 | 2026-12-30 |  |
| [Sengoku Jidai](https://github.com/moonhosang/kor-Sengoku-Jidai) | 전국시대 - 필드 오브 글로리 | 2026-12-30 |  |
| [Sonic Adventure DX](https://github.com/moonhosang/kor-Sonic-Adventure-DX) | 소닉 어드벤처 DX | 2026-12-30 |  |
| [Wizardry 8](https://github.com/moonhosang/kor-Wizardry-8) | 위저드리 8 | 2026-12-31 |  |
| [Stranger of Sword City](https://github.com/moonhosang/kor-Stranger-of-Sword-City) | 스트레인저 오브 소드 시티 | 2026-12-31 |  |
| [Mordheim: City of the Damned](https://github.com/moonhosang/kor-Mordheim) | 모드하임: 저주받은 자들의 도시 | 2026-12-31 |  |
| [METAL GEAR SOLID V: THE PHANTOM PAIN](https://github.com/moonhosang/kor-Metal-Gear-Solid-V) | 메탈기어 솔리드 V: 더 팬텀 페인 | 2026-12-31 | 2027-01-01 (v1.1) |
| [Warhammer: Vermintide 2](https://github.com/moonhosang/kor-Warhammer-Vermintide-2) | 워해머: 버민타이드 2 | 2026-12-31 | 2027-01-02 (v1.2.12) |
| [Heroes of Might & Magic III - HD Edition](https://github.com/moonhosang/kor-Heroes-3-HD) | 히어로즈 오브 마이트 앤 매직 3 HD | 2027-01-01 |  |
| [Mary Skelter Finale](https://github.com/moonhosang/kor-Mary-Skelter-Finale) | 신옥탑 메리스켈터 Finale | 2027-01-02 |  |
| [XenoShyft](https://github.com/moonhosang/kor-XenoShyft) | 제노쉬프트 | 2027-01-02 |  |
| [Heroes of Might and Magic III](https://github.com/moonhosang/kor-Heroes-of-Might-and-Magic-III) | 히어로즈 오브 마이트 앤 매직 III | 2027-01-02 |  |
| [Fell Seal: Arbiter's Mark](https://github.com/moonhosang/kor-Fell-Seal-Arbiters-Mark) | 펠 씰: 아비터의 표식 | 2027-01-03 |  |
| [The Witcher Adventure Game](https://github.com/moonhosang/kor-The-Witcher-Adventure-Game) | 위쳐 어드벤처 게임 | 2027-01-03 |  |
