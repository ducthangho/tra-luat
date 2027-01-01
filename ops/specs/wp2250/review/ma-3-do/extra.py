from diagnose import *
extra={
    'lastRun':(3338,'run["pull_requests"]','runs[-1]["pull_requests"]'),
    'lastSelected':(3328,'max(ung, key=lambda r: r["id"])','ung[-1]'),
    'shallowRc':(3266,'(0, b"false\\n") != g("rev-parse", "--is-shallow-repository")','b"false\\n" != g("rev-parse", "--is-shallow-repository")[1]'),
    'catNeg':(3274,'!= 0:', '> 0:'),
    'remotePos':(3269,'if xa[0] == 0','if xa[0] >= 0'),
    'treeCount':(3286,'len(muc) == 1','muc'),
    'hdrCount':(3288,'len(toks) == 3','len(toks) >= 2'),
    'timeStart':(2681,'remaining<=0','remaining<0'),
    'timeEnd':(2686,'time()>=deadline','time()>deadline'),
    'capUnder':(2680,'min(300,','min(30,'),
    'withoutLimit':(2680,'remaining=300 if','remaining=30 if'),
    'noSubErr':(2688,'subprocess.SubprocessError, ',''),
    'noOSError':(2688,'OSError, ',''),
    'noValueError':(2688,', ValueError',''),
    'envSuffix':(2667,'[0-9]+','[0-9]*'),
    'extraGit':(2673,'startswith("GIT_")','startswith("GIT_") or k == "GIT_PREFIX"'),
    'modeKind':(3303,'ban(c) != goc','ban(c)[3:] != goc[3:]'),
    'branchMessage':(3275,'{target_branch}', 'master'),
    'mbMsg':(3277,'{base_sha}', '{h}'),
    'mbRcMsg':(3278,'{mb}', '{xa[0]}'),
    'absentMsg':(3291,'{base_sha[:12]}','{m_tip[:12]}'),
    'tipBadMsg':(3289,'{m_tip}', '{h}'),
    'remoteMsg':(3273,'{ref_dich}', 'refs/heads/master'),
    'pathMsg':(3265,'{wf!r}','"?"'),
    'advice':(3304,' — cần cập nhật nhánh và chạy lại CI',''),
}
probes.update(extra)
if __name__=='__main__':
    chosen=sys.argv[1:] or list(extra)
    for name in chosen:probe(name)
