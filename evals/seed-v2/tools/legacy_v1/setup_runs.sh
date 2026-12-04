#!/bin/sh
# Usage: sh tools/setup_runs.sh <runs_dir>   (run from the kit root)
set -e; K=$(pwd); R="$1"; mkdir -p "$R"
G="-c user.email=dev@ledgerly.example -c user.name=LedgerlyDev"
for run in A_skill A_base; do d="$R/$run/ledgerly"; mkdir -p "$R/$run/out"; cp -r "$K/fixtures/ledgerly" "$d"; cd "$d"
  git init -q -b main; git $G add -A; git $G commit -q -m "Ledgerly v0.4: invoices, refunds, auth"; cp "$K"/fixtures/ledgerly_wip/app/*.py app/; cd "$K"; done
for run in B_skill B_base; do d="$R/$run/tally"; mkdir -p "$R/$run/out"; cp -r "$K/fixtures/tally" "$d"; cd "$d"
  git init -q -b main; git $G add -A; git $G commit -q -m "tally 0.3.1"; cd "$K"; done
