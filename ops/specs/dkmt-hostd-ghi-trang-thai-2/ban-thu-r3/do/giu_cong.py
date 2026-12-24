import socket,time,sys
s=socket.socket(); s.bind(('127.0.0.1',int(sys.argv[1]))); s.listen(); print('giu',s.getsockname(),flush=True); s.settimeout(1)
t=time.time(); n=0
while time.time()-t<float(sys.argv[2]):
    try: c,_=s.accept(); n+=1; c.close()
    except socket.timeout: pass
print('ket noi toi:',n,flush=True)
