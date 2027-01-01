from pathlib import Path
D=Path(__file__).resolve().parent
old=Path('/tmp/wp2250-m1')
s=(old/'probe.py').read_text().replace('len(caseids)==31','len(caseids)==34')
s=s.replace('for i in [3266,3268,3273,3275,3278,3291]',"""probes={n:(i+3 if i>=3278 else i,a,b) for n,(i,a,b) in probes.items()}
probes['noRemote']=(3271,' and t[1] == ref_dich.encode()', '')
probes['noStrict']=(3272,'len(dung) == 1', 'dung')
probes['basecheck']=(3278,'!= 0:', '== 1:')
for i in [3266,3268,3274,3276,3281,3294]""")
(D/'probe.py').write_text(s)
s=(old/'pathcheck.py').read_text().replace('SimpleNamespace(script=','SimpleNamespace(tmp=D,script=').replace('assert typ==PureWindowsPath','raise').replace('assert typ==PurePosixPath','assert typ in (PurePosixPath,PureWindowsPath)')
(D/'pathcheck.py').write_text(s)
