#!/bin/bash
set -eu
source tools/env.sh
v=$1; card=$2
tools/foss-take.sh "$v" work/master/west2 1 174 12 "$card"
tools/foss-take.sh "$v" work/master/west2 175 528 11 "$card"
