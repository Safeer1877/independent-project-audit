#!/bin/sh
cd "$1" && echo "$1 | status: $(git status --porcelain | tr '\n' ' ') | tree $(find . -path ./.git -prune -o -name __pycache__ -prune -o -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -c1-16) | HEAD $(git rev-parse --short HEAD) | branches $(git branch --format='%(refname:short)' | tr '\n' ' ') | stash $(git stash list | wc -l)"
