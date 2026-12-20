#!/bin/bash
set -eu
source tools/env.sh
mkdir -p refs/score work/score
for repo in VCSL VSCO-2-CE;do
    fn=refs/score/VCSL.json
    if [[ $repo == VSCO* ]];then fn=refs/score/vsco.json;fi
    if [[ ! -f $fn ]];then ref-web auto "https://api.github.com/repos/sgossner/$repo/git/trees/master?recursive=1" "$fn";fi
done
py312 film/score/samples.py >work/score/needed
wc -l work/score/needed
xargs -r -n3 -P4 bash -c 'if curl -q --proto =https --proto-redir =https --connect-timeout 7 --max-time 35 -sSfL -o "$1.part" "$0" && [[ $(stat -c%s "$1.part") == "$2" ]]; then mv "$1.part" "$1";echo "ok $1";else echo "error $0";fi' <work/score/needed
