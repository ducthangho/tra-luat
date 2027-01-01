from more_probes import *
prev={p.parent.name for p in Path('/tmp/wp2250-m2/probes').glob('*/result.json')}
assert len(prev)==55 and not (prev-set(probes)-{'posMb','ifEnv'})
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool: list(pool.map(probe, sorted(prev-{'posMb','ifEnv'})))
