import json,copy,sys
sys.path.insert(0,'../r3'); from mk_event import c
p=json.load(open('event162.json')); s=copy.deepcopy(p['post_state']); d=int(open('dec1777r3.id').read()); w_=int(open('win1777r3.id').read())
s['state_revision']=163; s['last_consumed_inbox_id']=d
s['pause_reason']="wp1777/dac_ta/3 (Antigravity, lượt review đặc tả cuối 19/19) đang chạy trên r3 a918a1a8."
w=s['packet_states']['wp1777']
w.update(state='awaiting_spec_review', spec_reservation='wp1777/dac_ta/3', draft_approval=f'https://github.com/ducthangho/tra-luat/issues/1745#issuecomment-{d}',
 e3_duyet=['E3-5','E3-8 (mở rộng)'], nang_tran=850, windows_v2=f'https://github.com/ducthangho/tra-luat/issues/1777#issuecomment-{w_}')
b=s['budget']
for k in ('invocation','antigravity_reviewer','antigravity_spec_review'): b[k]['reserved']+=1
e={"schema_version":1,"event_type":"spec_review_reserved","mission_issue":1745,"mission_revision":20,"packet_id":"wp1777","expected_state_revision":162,"expected_generation":None,"expected_spec_hash":None,"prev_event_hash":p['event_hash'],"inbox_ids":[d]}
e['post_state']=s; e['state_hash']=c(s); e['event_hash']=c(e)
json.dump(e,open('event163.json','w'),ensure_ascii=False,indent=2)
open('event163.md','w').write("**Dispatcher · đặt chỗ wp1777/dac_ta/3 (Antigravity) trên r3 a918a1a8**\n\n```json\n"+json.dumps(e,ensure_ascii=False,indent=2)+"\n```\n")
print({k:b[k] for k in ('invocation','antigravity_spec_review')})
