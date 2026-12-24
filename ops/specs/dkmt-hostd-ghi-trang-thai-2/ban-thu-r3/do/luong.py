# luong chinh thoat (pthread_exit) ma luong khac con chay: /proc/PID/stat bao Z nhung tien trinh chua het
import subprocess,time,os
p=subprocess.Popen(['python3','-c','import threading,time,ctypes;threading.Thread(target=time.sleep,args=(2,)).start();ctypes.CDLL(None).pthread_exit(None)'])
def d():
    f=open(f'/proc/{p.pid}/stat').read().rsplit(') ',1)[1].split(); return 'trang thai',f[0],'so luong',f[17]
time.sleep(1); print(d(),'con chay:',os.waitid(os.P_PID,p.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT) is None)
time.sleep(2); print(d(),'con chay:',os.waitid(os.P_PID,p.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT) is None); p.wait()
