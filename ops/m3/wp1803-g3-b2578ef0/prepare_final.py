from setup3 import *
group()
lock(first=True)
try:
    verify('B');verify('T')
    req(sha(P/'ma4.bundle')=='96ec36a502909e7739f7cfd573959f8bae6d796639db1524aa9ffdaed888b066','bundle')
    git('-C','B','bundle','verify',P/'ma4.bundle')
    git('-C','B','fetch','-q',P/'ma4.bundle','refs/heads/scratch-wp1803-ma4')
    req(git('-C','B','rev-parse','FETCH_HEAD')=='b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32','T')
    git('-C','T','checkout','-q','--detach','b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32')
    new=(P/'setup3.py').read_text(encoding='utf8').split('def prepare():')[0].replace(T,'b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32').replace('10381dac0aaff303b0d03aaa654c63b008b6ce89','fc2fd3bab0de79119fa42ccff9d7810acb9b552d').replace('ef610814824aa5e574755b7fe6b3eeb2964da6fb','99d94c30a0368866418bd070d96f2932018a6e1b')
    (P/'finalsetup.py').write_text(new,encoding='utf8')
    import finalsetup as f
    f.verify('T')
    req(git('-C','T','rev-parse','HEAD~4')==B,'ancestry')
    q=H/'harness'
    req(sha(q/'MANIFEST.sha256')=='ad428641867e4125a38925782348177a9687afe24f718bf110aa80b554395980','manifest')
    for l in (q/'MANIFEST.sha256').read_text().splitlines():
        a,b=l.split('  ',1);req(sha(q/b)==a,b)
    log(final_bundle=sha(P/'ma4.bundle'),reviewed=f.T,suite=sha(P/'measure.py'),harness=sha(q/'MANIFEST.sha256'))
finally:lock(release=True)

