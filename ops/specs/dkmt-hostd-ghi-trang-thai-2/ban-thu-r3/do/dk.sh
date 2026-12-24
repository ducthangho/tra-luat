S=/tmp/claude-0/s/652141465725/scratchpad; K=.agents/skills/dieu-khien-may-tinh
export DKMT_DOCKER_ARGS="--network host -e HTTPS_PROXY -e CARGO_HTTP_CAINFO=/ca.crt -v /root/.ccr/ca-bundle.crt:/ca.crt:ro"
date -u; bash $S/proto1874-m/$K/scripts/build-release.sh; echo rc-dung=$?; date -u
bash $S/proto1874-m/$K/scripts/build-release.sh --check; echo rc-check=$?; date -u
bash $S/master-r3/$K/scripts/build-release.sh --check; echo rc-nen=$?; date -u
