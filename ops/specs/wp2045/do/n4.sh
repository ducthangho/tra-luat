cd "$1" || exit 9
grep -cF 'shutil.copyfile(nguon_b1, goc / "ops" / "cloud_agent_creds.py")' .claude/dev/agy_route_test.py
sed -i 's|shutil.copyfile(nguon_b1, goc / "ops" / "cloud_agent_creds.py")|shutil.copy2(nguon_b1, goc / "ops" / "cloud_agent_creds.py")|' .claude/dev/agy_route_test.py
git diff --numstat
git diff -U0 | grep '^@@'
