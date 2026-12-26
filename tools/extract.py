# -*- coding: utf-8 -*-
"""ISO(읽기만)에서 작은 파일만 work/orig 로. 인자로 준 이름을 뽑는다"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import xiso
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work','orig')
b,L=xiso.files()
with open(xiso.P,'rb') as f:
    for n,o,s in L:
        if n in sys.argv[1:]:
            q=os.path.join(R,*n.split('/'));os.makedirs(os.path.dirname(q),exist_ok=True);f.seek(o);open(q,'wb').write(f.read(s));print(n,s)
