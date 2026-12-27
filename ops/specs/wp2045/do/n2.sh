cd "$1" || exit 9
chmod "$2" ops/cloud_agent_creds.py && stat -c 'mode=%a' ops/cloud_agent_creds.py
if [ "$3" = capsh ]; then
  capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- -c 'if test -w ops/cloud_agent_creds.py; then echo VUOT_DAC; exit 3; fi; python3 .claude/dev/agy_route_test.py'; echo rc=$?
else
  python3 .claude/dev/agy_route_test.py; echo rc=$?
fi
chmod 0644 ops/cloud_agent_creds.py
