from pathlib import Path
import datetime,json,hashlib
r=Path.cwd();a=r.parent/'ra';phase='law9';p=Path('/tmp/quet_db_b37tcr8i');out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
if (a/'dau-head/kq.jsonl').exists():
 rows=[json.loads(x) for x in (a/'dau-head/kq.jsonl').read_text().splitlines()];out['law9_results']=len(rows)-1;phase='proof_or_timing'
elif p.exists():
 out['law9_tasks_finished_including_baseline']=len(list(p.iterdir()))-len(list(p.glob('*/gate_output_doi_chieu.py')))
 out['law9_total_including_baseline']=1063
if (a/'bo-sung.jsonl').exists():
 rows=[json.loads(x) for x in (a/'bo-sung.jsonl').read_text().splitlines()];out['last_completed_step']=rows[-1]['step'];out['last_rc']=rows[-1]['rc']
if (a/'timing-result.json').exists():out['timing']=json.loads((a/'timing-result.json').read_text());phase='report'
log=a/'bo-sung-run3.log'
if log.exists():
 starts=[s for s in log.read_text().splitlines() if s.startswith('BAT_DAU ')]
 out['current_step']=starts[-1].removeprefix('BAT_DAU ') if starts else None
if (a/'bo-sung.jsonl').exists():
 out['timing_completed']=sum(x['step'].startswith('timing-') for x in rows)
out['phase']=phase
print(json.dumps(out,ensure_ascii=False))
