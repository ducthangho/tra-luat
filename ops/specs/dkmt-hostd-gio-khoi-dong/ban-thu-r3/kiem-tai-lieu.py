# kiem-tai-lieu.py <dac ta> <devtunnel.md>: ca doan van phai co nguyen van, moi khoang trang coi nhu mot dau cach
import re,sys
gon=lambda s: re.sub(r'\s+',' ',s).strip()
dt,tl=(open(p,encoding='utf-8').read() for p in sys.argv[1:3])
can=gon(re.search(r'```text doan-tai-lieu\n(.*?)\n```',dt,re.S)[1])
doan=[gon(x) for x in re.split(r'\n(?=- |#|[ \t]*\n)',tl)]
n=doan.count(can); print('DOAN_TAI_LIEU',n); sys.exit(n!=1)
