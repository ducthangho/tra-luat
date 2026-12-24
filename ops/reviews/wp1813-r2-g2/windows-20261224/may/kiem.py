from finalsetup import *
checkh(); verify('B'); verify('T')
sys.path.insert(0, str(H / 'harness')); import runner
runner.SCR = r'F:\tl-win\w13h'
e = runner.build_env(json.loads((H / 'harness/config.json').read_bytes()), str(O), 'windows', py=str(V))
print(sp.run([str(V), '-c', 'import yaml,jsonschema,sys;print(sys.version)'], env=e, capture_output=True, text=True))
print('HET gio VN', time.strftime('%d/%m %H:%M', time.gmtime(1798167600 + 7 * 3600)))
