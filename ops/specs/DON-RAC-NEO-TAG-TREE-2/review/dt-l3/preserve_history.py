import json, sys
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate/ops'))
import don_rac_test as T
import don_rac as D
g=T.g
PRESERVE="m.RE_BIEN_GIT = m.re.compile(m.RE_BIEN_GIT.pattern[:-1] + '|NO_REPLACE_OBJECTS|GRAFT_FILE|REPLACE_REF_BASE)')"

rows=[]
for mode in ('baseline','candidate','preserve'):
 for selector in ('NO_REPLACE_OBJECTS','GRAFT_FILE','REPLACE_REF_BASE'):
  for command in ('nhanh','pr','may'):
    T.MA['don_rac']=R/('baseline_don_rac.py' if mode=='baseline' else 'candidate/ops/don_rac.py')
    with T.kho() as k:
      private=k.nhanh('private',tep={'PRIVATE':'DATA\n'})
      tip=k.nhanh('advance',tep={'PUBLIC':'ok\n'})
      g(k.mc,'update-ref','refs/heads/master',tip);g(k.mc,'update-ref','-d','refs/heads/advance')
      D.dung_guong(SimpleNamespace(guong=k.t/'guong',lenh='may',remote=k.mc))
      if selector=='GRAFT_FILE':
        (k.t/'guong/info/grafts').write_text(f'{tip} {private}\n')
      else:
        g(k.t/'guong','replace','--graft',tip,private)
      actual_count=g(k.mc,'rev-list','--count',f'master..{private}')
      assert actual_count=='1'
      k.env_them={'GIT_'+selector: {'NO_REPLACE_OBJECTS':'1','GRAFT_FILE':'/dev/null','REPLACE_REF_BASE':'refs/unused/'}[selector]}
      chen=PRESERVE if mode=='preserve' else None
      if command=='nhanh':
        rc,d,e=k.chay('nhanh',ap=True,rc_mong=None,chen=chen)
        state=T.tt(d,'nhanh','private');exists=k.con('private') or bool(g(k.mc,'for-each-ref','refs/tags/luu-tru/private'))
      elif command=='pr':
        k.pr(9,'private',private)
        rc,d,e=k.chay('pr',ap=True,rc_mong=None,chen=chen)
        state=k.doc()['pulls']['9']['state'];exists=state=='open'
      else:
        main,c=T.dung_may(k,'healthy','master')
        g(main,'branch','private','origin/private')
        if selector=='GRAFT_FILE':
          (main/'.git/info/grafts').write_text(f'{tip} {private}\n')
        else:
          g(main,'replace','--graft',tip,private)
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None,chen=chen)
        state=T.tt(d,'nhanh_cuc_bo','private');exists=bool(g(main,'for-each-ref','refs/heads/private'))
      detail={'remote_branch_exists':k.con('private'),'archive_sha':g(k.mc,'for-each-ref','--format=%(objectname)','refs/tags/luu-tru/private')}
      if command=='pr':detail['pr_state']=k.doc()['pulls']['9']['state']
      if command=='may':detail['local_branch_exists']=exists
      row=dict(mode=mode,selector=selector,command=command,rc=rc,private_sha=private,actual_nonancestor_count=actual_count,receipt=state,protected_item_exists=exists,details=detail,stderr=e)
      rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
      assert rc==0 and exists==(mode!='candidate')
print(json.dumps({'passed':len(rows),'total':27}),flush=True)
