from probe import *
probes.update({
'Qhead':(3301,'{h}..','HEAD..'),
'firstLine':(3272,'dung[0].decode','dong[0][0].decode'),
'lastLine':(3272,'dung[0].decode','dong[-1][0].decode'),
'mislabel':(3304,'{base_sha[:12]}','{m_tip[:12]}'),
'noRc':(3269,'if xa[0] == 0 else [[]]',''),
'noAll':(3272,' and all(len(t) == 2 for t in dong)',''),
'noSha':(3273,'not SHA_RE.fullmatch(m_tip)','not m_tip'),
'fixedWf':(3281,'x, "--", wf','x, "--", ".github/workflows/ci.yml"'),
'noCap':(2680,'min(300,deadline-time.time())','deadline-time.time()'),
'fixedTimeout':(2685,'timeout=remaining','timeout=300'),
'noTimeoutFlag':(2682,'deadline is not None','deadline is None'),
'badPrefix':(2673,'k.upper().startswith("GIT_")','k.startswith("GIT_")'),
'noPeel':(3274,'f"{m_tip}^{{commit}}"','m_tip'),
'noMerge':(3300,'"--ancestry-path",','"--ancestry-path", "--no-merges",'),
'fixedBranchMsg':(3304,'{target_branch}','master'),
'noMsgH':(3304,'{h[:12]}','{m_tip[:12]}'),
'noMsgTip':(3304,'({m_tip[:12]})','({c[:12]})'),
'noMsgWf':(3304,'{wf}: ',''),
'moveCheck':(3285,'ban(m_tip)','ban(h)'),
'unsorted':(3302,'sorted(p_sau_b & q_ngoai_h)','p_sau_b & q_ngoai_h'),
'noCaseWin':(2673,'fullmatch(k.upper())','fullmatch(k)'),
'skipGitDashes':(3276,'base_sha, m_tip','base_sha, target_branch'),
'noPrB':(3338,'run["pull_requests"]','runs[0]["pull_requests"]'),
})
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(probe,sys.argv[1:]))
