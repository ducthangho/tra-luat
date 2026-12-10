"""Externally observe real grade-function returns in one CPython 3.12 registry-suite invocation."""
import datetime
import json
import os
from pathlib import Path
import runpy
import sys
import threading
import time

class Receipts:
    def __init__(self, file):
        self.file=file
        self.lock=threading.Lock()
        self.open={}
        self.seen=set()
        self.in_case=0
        self.mapping={}
        self.m=sys.monitoring
        self.tool=3

    def emit(self, row):
        row['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
        self.file.write(json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n')
        self.file.flush()
        os.fsync(self.file.fileno())

    def install(self, native):
        self.native=native
        m=self.m
        m.use_tool_id(self.tool,'wp1657-ci-provenance-receipts')
        m.register_callback(self.tool,m.events.PY_START,self.start)
        m.register_callback(self.tool,m.events.PY_RETURN,self.end)
        m.set_events(self.tool,m.events.PY_START)

    def start(self, code, offset):
        frame=sys._getframe(1)
        if not self.mapping:
            if code.co_name!='main' or Path(code.co_filename)!=self.native:
                return
            g=frame.f_globals
            for fun, group in [('chay_ca_a3','CA'),('chay_dot_bien','DOT_BIEN'),('chay_dot_bien_test','DOT_BIEN_TEST'),('chay_dot_bien_dk','DOT_BIEN_DK')]:
                self.mapping[g[fun].__code__]=group
            self.valid={i:set(g[i]) if i=='CA' else {r[0] for r in g[i]} for i in ['CA','DOT_BIEN','DOT_BIEN_TEST','DOT_BIEN_DK','TU_KIEM']}
            self.m.set_events(self.tool,0)
            for fn in self.mapping:
                self.m.set_local_events(self.tool,fn,self.m.events.PY_START|self.m.events.PY_RETURN)
            self.emit({'event':'inventory','counts':{key:len(vals) for key,vals in self.valid.items()}})
            return
        group=self.mapping.get(code)
        if group is None:
            return
        with self.lock:
            if self.in_case:
                return
            key=frame.f_locals.get(code.co_varnames[0])
            if group=='DOT_BIEN' and key in self.valid['TU_KIEM']:
                group='TU_KIEM'
            if key not in self.valid[group] or (group,key) in self.seen:
                return
            self.seen.add((group,key))
            if group=='CA':
                self.in_case+=1
            self.open[id(frame)]=(group,key,time.monotonic())
            self.emit({'event':'START','group':group,'name':key})
    def end(self,code,offset,result):
        frame=sys._getframe(1)
        with self.lock:
            row=self.open.pop(id(frame),None)
            if row is None:
                return
            group,key,started=row
            if group=='CA':
                self.in_case-=1
            self.emit({'event':'END','group':group,'name':key,'elapsed_s':round(time.monotonic()-started,3),'native_return':result})
    def uninstall(self):
        self.m.set_events(self.tool,0)
        for code in self.mapping:
            self.m.set_local_events(self.tool,code,0)
        for event in (self.m.events.PY_START,self.m.events.PY_RETURN):
            self.m.register_callback(self.tool,event,None)
        self.m.free_tool_id(self.tool)
if __name__=='__main__':
    target,journal=map(lambda s:Path(s).resolve(),sys.argv[1:3])
    sys.path.insert(0,str(target.parent))
    sys.argv=[str(target)]
    with journal.open('x',encoding='utf8',newline='\n') as f:
        observer=Receipts(f)
        observer.install(target)
        try:
            runpy.run_path(str(target),run_name='__main__')
        finally:
            observer.uninstall()
