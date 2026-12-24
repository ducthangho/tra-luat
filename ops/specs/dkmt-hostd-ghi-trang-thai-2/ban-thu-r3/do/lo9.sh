exec unshare -n python3 -c "
import sys,runpy
exec(open('/tmp/claude-0/s/652141465725/scratchpad/dcreal/lo.py').read())
sys.argv=['thu-tach-roi.py','--hostd',sys.argv[1],'--dc-entry','/tmp/claude-0/s/652141465725/scratchpad/dcreal/node_modules/@wonderwhy-er/desktop-commander/dist/index.js']+sys.argv[2:]
runpy.run_path('/tmp/claude-0/s/652141465725/scratchpad/win-test9/thu-tach-roi.py',run_name='__main__')
" "$@"
