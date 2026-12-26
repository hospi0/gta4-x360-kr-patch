# -*- coding: utf-8 -*-
r"""본편 전용 배포 묶음 — x_patch.py solo 를 마친 뒤  python tools/x_dist_solo.py → dist/GTA4_X360_USA_KR_v0.9_본편전용/ + .zip"""
import hashlib, os, shutil, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import x_dist as X, x_patch as P
NAME = X.NAME + '_본편전용'; OUT = os.path.join(ROOT, 'dist', NAME); T = X.T + ' - 본편 전용'
BAT = r'''@echo off
chcp 949 >nul
setlocal
title @T@
if "%~1"=="" goto NOFILE
if not "%~z1"=="@SIZE@" goto UNKNOWN
set "DIR=%~dp0한글판"
set "NEW=%DIR%\%~nx1"
if exist "%NEW%" goto EXIST
if not exist "%DIR%" mkdir "%DIR%"
echo.
echo  원본은 그대로 두고, 이 파일 옆 「한글판」 폴더에 한글판 ISO 를 새로 만듭니다.
echo  이 드라이브에 빈 공간이 8GB 넘게 있어야 합니다. 몇 분 걸릴 수 있습니다.
echo.
"%~dp0xdelta.exe" -d -s "%~1" "%~dp0본편전용.xdelta" "%NEW%"
if errorlevel 1 goto FAIL
echo  마쳤습니다. 「한글판」 폴더의 ISO 를 쓰세요.
pause
exit /b 0
:NOFILE
echo.
echo  [오류] 원본 ISO 를 이 파일 위에 끌어다 놓으세요.
pause
exit /b 1
:UNKNOWN
echo.
echo  [오류] 대상 ISO 가 아니거나 다른 판입니다.
pause
exit /b 1
:EXIST
echo.
echo  [오류] 「한글판」 폴더에 이미 있습니다. 옮기거나 지운 뒤 다시 하세요.
pause
exit /b 1
:FAIL
if exist "%NEW%" del "%NEW%"
echo.
echo  [오류] 만들지 못했습니다. 빈 공간이 모자라거나 원본md5 가 다릅니다.
pause
exit /b 1
'''


def info():
    s = X.INFO.replace('본편과 The Lost and Damned, The Ballad of Gay Tony 의 대사 자막', '본편의 대사 자막'); L = s.split('\n'); n = len(L)
    L = [l for l in L if not l.startswith('* 에피소드는')]; assert len(L) == n - 1; i = next(i for i, l in enumerate(L) if l.startswith('* 제니아(Xenia Canary)에서'))
    L[i] = '* 실행 파일(default.xex)이 바뀝니다. 서명은 새로 만들 수 없어 제니아나 개조한 본체에서만 쓸 수 있습니다.'; return '\n'.join(L)


README = T + '\n' + '=' * 64 + '''

타이틀 업데이트 없이 ISO 하나로 본편만 하는 판입니다. DLC 두 편까지 하려면 @FULL@.zip 을 쓰세요.

[적용 방법]
1. 압축을 풀고, 원본 ISO 를 「한글패치_적용.bat」 위에 끌어다 놓습니다.
2. 옆에 생긴 「한글판」 폴더의 ISO 로 게임을 켭니다. 원본은 바뀌지 않습니다.
* 빈 공간이 8GB 넘게 있어야 합니다.
* 원본 타이틀 업데이트와 같이 쓰면 안 됩니다. 게임이 멈출 수 있습니다. 설치되어 있으면 지우거나, 제니아 설정의 apply_title_update 를 false 로 바꾸세요.

'''


def main():
    assert not os.path.exists(OUT + '.zip') and set(os.listdir(OUT)) <= {'본편전용.xdelta'}; a, b = open(os.path.join(P.D, 'solo.md5')).read().split(); assert a != b
    r = README.replace('@FULL@', X.NAME) + info() + '\n[파일 확인]\n%s\n  원본md5 %s\n  패치md5 %s\n' % (os.path.basename(P.SRC['solo']), a.upper(), b.upper())
    shutil.copyfile(P.XD, os.path.join(OUT, 'xdelta.exe')); shutil.copyfile(os.path.join(P.D, 'solo.xdelta'), os.path.join(OUT, '본편전용.xdelta'))
    open(os.path.join(OUT, '한글패치_적용.bat'), 'w', encoding='cp949', newline='\r\n').write(BAT.replace('@T@', T).replace('@SIZE@', str(os.path.getsize(P.SRC['solo'])))); open(os.path.join(OUT, 'readme.txt'), 'w', encoding='utf-8-sig', newline='\r\n').write(r)
    with zipfile.ZipFile(OUT + '.zip', 'w', zipfile.ZIP_DEFLATED) as q:
        for n in sorted(os.listdir(OUT)): q.write(os.path.join(OUT, n), NAME + '/' + n)
    print(os.path.getsize(OUT + '.zip'), hashlib.md5(open(OUT + '.zip', 'rb').read()).hexdigest().upper()); print(r)


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
