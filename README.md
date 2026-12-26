# GTA IV (엑스박스 360 미국판) 한글 패치

Grand Theft Auto IV 본편과 DLC 두 편(The Lost and Damned · The Ballad of Gay Tony)의 글 전체를 한국어로 바꾸는 패치입니다. 번역은 [PS3판 한글 패치](https://github.com/hospi0/gta4-ps3-kr-patch)와 같습니다. 배포 묶음은 릴리즈에 있습니다.

## 필요한 것

- 미국판 게임 ISO
- 타이틀 업데이트 8 (한글을 찍는 코드가 여기에 들어가므로 꼭 있어야 합니다. 업데이트는 8 하나만 설치하세요)
- DLC 두 개 (갖고 있는 것만)

본편만 할 때는 `IV_ONLY` 묶음을 쓰면 업데이트 없이 ISO 하나로 됩니다. 디스크의 `default.xex` 에 한글 코드를 넣은 판이라(`x_solo.py`) 원본 타이틀 업데이트와는 같이 쓸 수 없습니다.

## 방식

- 글: 다섯 언어 자리에 모두 한글을 넣어 본체 언어와 상관없이 한국어로 나옵니다. 한글 한 자를 두 바이트로 적습니다.
- 글꼴: 한글(Noto Sans KR)을 글꼴 묶음에 그림 두 장으로 더합니다(`x_font.py`).
- 실행 파일: 타이틀 업데이트의 `default.xexp` 끝에 덮어쓰기 조각을 하나 더해, 두 바이트 글자를 읽고 그리는 코드를 넣습니다(`x_exe.py`, `x_tu.py`). 디스크의 `default.xex` 는 바꾸지 않습니다(본편 전용 묶음 제외).
- ISO: 바뀐 `common.rpf`·`xbox360.rpf` 를 뒤쪽 빈자리에 놓고 목차만 고쳐 크기를 그대로 둡니다. DLC·업데이트는 해시를 새로 계산합니다(`x_pack.py`). 서명은 새로 만들 수 없습니다.

## 폴더

- `tools/` — 글(`x_text.py`)·글꼴(`x_font.py`)·실행 파일(`x_exe.py`·`xexp.py`)·조립(`x_build.py`·`x_tu.py`)·묶기(`x_pack.py`)·배포(`x_patch.py`·`x_dist.py`)
- `docs/` — 조사·작업 기록

번역과 공용 도구는 PS3판 저장소의 것을 씁니다. 원본 게임 데이터와 영어 원문, 키는 들어 있지 않아 이 저장소만으로는 조립되지 않습니다.
