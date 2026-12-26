# -*- coding: utf-8 -*-
r"""배포 묶음 — x_patch.py 네 개를 마친 뒤  python tools/x_dist.py → dist/GTA4_X360_USA_KR_v0.9/ + .zip"""
import hashlib, os, shutil, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import x_patch as P
VER = '0.9'; NAME = 'GTA4_X360_USA_KR_v' + VER; OUT = os.path.join(ROOT, 'dist', NAME)
T = 'GTA IV (엑스박스 360 미국판) 한글 패치 v' + VER
KO = [('iso', '게임 ISO', ''), ('tlad', 'The Lost and Damned (DLC)', r'545407F2\00000002'), ('tbogt', 'The Ballad of Gay Tony (DLC)', r'545407F2\00000002'), ('tu8', '타이틀 업데이트 8', r'545407F2\000B0000')]
BAT = r'''@echo off
chcp 949 >nul
setlocal
title @T@
set "OUT=%~dp0한글판"
set "BAD="
if "%~1"=="" goto NOFILE
echo.
echo  원본은 그대로 두고, 이 파일 옆 「한글판」 폴더에 새로 만듭니다.
echo  네 개를 모두 만들려면 이 드라이브에 빈 공간이 12GB 넘게 있어야 합니다.
echo.
:NEXT
if "%~1"=="" goto DONE
call :ONE "%~1"
shift
goto NEXT
:DONE
echo.
if defined BAD goto FAILED
echo  마쳤습니다. 「한글판」 폴더의 파일을 쓰세요. 넣는 곳은 readme.txt 에 있습니다.
pause
exit /b 0
:FAILED
echo  만들지 못한 파일이 있습니다. 위의 [오류] 줄을 확인하세요.
pause
exit /b 1
:NOFILE
echo.
echo  [오류] 원본 파일을 이 파일 위에 끌어다 놓으세요. 여러 개를 한꺼번에 놓아도 됩니다.
pause
exit /b 1
:ONE
set "K="
set "SUB="
@SIZES@
if not defined K goto UNKNOWN
set "DIR=%OUT%%SUB%"
set "NEW=%DIR%\%~nx1"
if exist "%NEW%" goto EXIST
if not exist "%DIR%" mkdir "%DIR%"
echo  만드는 중: %~nx1
"%~dp0xdelta.exe" -d -s "%~1" "%~dp0%K%.xdelta" "%NEW%"
if errorlevel 1 goto FAIL
echo    끝
exit /b 0
:UNKNOWN
echo  [오류] 대상 파일이 아니거나 다른 판입니다: %~nx1
set "BAD=1"
exit /b 0
:EXIST
echo  [오류] 「한글판」 폴더에 이미 있습니다: %~nx1
set "BAD=1"
exit /b 0
:FAIL
if exist "%NEW%" del "%NEW%"
echo  [오류] 만들지 못했습니다. 빈 공간이 모자라거나 원본md5 가 다릅니다: %~nx1
set "BAD=1"
exit /b 0
'''
INFO = '''[바뀌는 것]
* 본편과 The Lost and Damned, The Ballad of Gay Tony 의 대사 자막, 임무 안내, 메뉴, 휴대폰, 이메일, 웹사이트, 경찰 데이터베이스 등 게임 안의 글
* 한글 글꼴 (Noto Sans KR, SIL Open Font License)

[알려진 점]
* 영어 원문을 바탕으로 번역했습니다. 욕설과 거친 표현이 나옵니다.
* 음성, 간판 같은 그림 속 글자, 노래 제목, 제작진 명단은 원문 그대로입니다.
* 일시정지 메뉴 위쪽 제목(Map, Game 등)과 임무·차량·경주·라디오 방송 이름 등은 영어로 나옵니다.
* 본체 언어와 상관없이 한국어로 나옵니다.
* 에피소드는 본편을 불러온 뒤 일시정지 메뉴의 Game → 새로 시작 에서 고릅니다.
* 제니아(Xenia Canary)에서 확인했습니다. 파일의 서명은 새로 만들 수 없어 개조하지 않은 본체에서는 쓸 수 없고, 실제 본체에서 돌려 본 적은 없습니다.
'''
README = T + '\n' + '=' * 64 + '''

[꼭 필요한 것]
* 미국판 게임 ISO 와 타이틀 업데이트 8. 한글을 찍는 코드가 업데이트 8 에 들어가므로, 이것 없이 켜면 글자가 깨집니다.
* 업데이트는 8 하나만 설치하세요. 4·5·6 을 같이 두면 제니아가 다른 번호로 실행할 수 있습니다.
* DLC 두 개는 갖고 있는 것만 적용하면 됩니다.

[적용 방법]
1. 압축을 풀고, 원본 파일(ISO, 업데이트 8, DLC)을 「한글패치_적용.bat」 위에 끌어다 놓습니다. 한꺼번에 놓아도, 하나씩 놓아도 됩니다.
2. 옆에 「한글판」 폴더가 생기고 그 안에 새 파일이 만들어집니다. 원본은 바뀌지 않습니다.
3. 제니아를 끄고, 「한글판」 폴더 안의 545407F2 폴더를 제니아의 content\\0000000000000000 폴더에 덮어씁니다.
4. 「한글판」 폴더의 ISO 로 게임을 켭니다. 업데이트와 DLC 를 한글판으로 바꾼 뒤에 원본 ISO 로 켜면 글자가 깨집니다.
* 네 개를 모두 만들려면 빈 공간이 12GB 넘게 있어야 합니다.
* 업데이트와 DLC 파일의 이름은 바꾸지 마세요.
* 세이브는 그대로 쓸 수 있습니다.

''' + INFO + '''
[파일 확인]
'''


def main():
    assert not os.path.exists(OUT), OUT
    chk = ''; sz = []
    for k, n, sub in KO:
        a, b = open(os.path.join(P.D, k + '.md5')).read().split(); assert a != b; chk += '%s\n  %s\n  원본md5 %s\n  패치md5 %s\n' % (n, os.path.basename(P.SRC[k]), a.upper(), b.upper()); s = os.path.getsize(P.SRC[k])
        sz += ['if "%%~z1"=="%d" set "K=%s"' % (s, k)] + (['if "%%~z1"=="%d" set "SUB=\\%s"' % (s, sub)] if sub else [])
    os.makedirs(OUT); shutil.copyfile(P.XD, os.path.join(OUT, 'xdelta.exe'))
    for k, _, _ in KO: shutil.copyfile(os.path.join(P.D, k + '.xdelta'), os.path.join(OUT, k + '.xdelta'))
    open(os.path.join(OUT, '한글패치_적용.bat'), 'w', encoding='cp949', newline='\r\n').write(BAT.replace('@T@', T).replace('@SIZES@', '\n'.join(sz)))
    open(os.path.join(OUT, 'readme.txt'), 'w', encoding='utf-8-sig', newline='\r\n').write(README + chk); z = OUT + '.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as q:
        for n in sorted(os.listdir(OUT)): q.write(os.path.join(OUT, n), NAME + '/' + n)
    print(z, os.path.getsize(z), hashlib.md5(open(z, 'rb').read()).hexdigest().upper()); print(README + chk)


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
