import json,hashlib,re,sys,copy
def c(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def build(prev_event, state, event_type, packet_changes, inbox_ids, extra=None, budget_fn=None, mission_changes=None):
    s=copy.deepcopy(state)
    s['state_revision']+=1
    w=s['packet_states']['wp1751']
    for k,v in packet_changes.items():
        if '.' in k:
            a,b=k.split('.',1); w[a][b]=v
        else: w[k]=v
    if budget_fn: budget_fn(s['budget'])
    for k,v in (mission_changes or {}).items(): s[k]=v
    s['last_consumed_inbox_id']=max(inbox_ids)
    e={"schema_version":1,"event_type":event_type,"mission_issue":1745,"mission_revision":s['mission_revision'],
       "packet_id":"wp1751","expected_state_revision":state['state_revision'],"expected_generation":w['generation'],
       "expected_spec_hash":w['spec_hash'],"prev_event_hash":prev_event['event_hash'],"inbox_ids":inbox_ids}
    if extra: e.update(extra)
    e['post_state']=s; e['state_hash']=c(s); e['event_hash']=c(e)
    return e
