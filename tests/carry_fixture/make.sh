#!/usr/bin/env bash
# Makes a repo with a plan that real pipelines carry through and no model is asked for
# (slice 325, the Verification Walkthrough).
#
#   bash tests/carry_fixture/make.sh DIR NAME
#
# DIR is made: a git repo with initiative 100 and its slices 100, 101 and 102, and with
# its own P4, P5 and P6, each one `checks` step that runs `advance.py`. NAME is its
# project in Context Forge. What it leaves outside DIR is that project
# (`cf project rm NAME --yes`) and the runs that are started in it.
set -euo pipefail

if [ $# -ne 2 ]; then
  echo "usage: make.sh DIR NAME" >&2
  exit 2
fi
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
guide=$(cd "$here/../../project-documents/ai-project-guide" && pwd)
name=$2
mkdir -p "$(dirname "$1")"
mkdir "$1"
cd "$1"

documents=project-documents/user
mkdir -p "$documents"/{architecture,slices,tasks,reviews,pipelines}
# Without the guide Context Forge answers no review gate.
ln -s "$guide" project-documents/ai-project-guide
cp "$here/advance.py" advance.py

# Not in git: what is changed there while a run goes on does not fail its checks.
cat > .gitignore <<'END'
.no-move
.stand-in-turn/
END

cat > "$documents/architecture/100-arch.counter.md" <<END
---
docType: architecture
layer: project
project: $name
status: in_progress
---

# Architecture: Counter

A counter that goes up, goes down and starts again.
END

cat > "$documents/architecture/100-slices.counter.md" <<END
---
docType: slice-plan
layer: project
project: $name
parent: user/architecture/100-arch.counter.md
archIndex: 100
component: counter
status: in_progress
---

# Slice Plan: Counter

## Parent Document

\`100-arch.counter.md\`

## Feature Slices

1. [ ] **(100) Count Up** — The counter goes up.
2. [ ] **(101) Count Down** — The counter goes down.
3. [ ] **(102) Start Again** — The counter goes back to zero.
END

for pipeline in P4 P5 P6; do
  cat > "$documents/pipelines/$pipeline.yaml" <<END
name: $pipeline
description: Writes this phase of a slice without a model

params:
  slice: required

steps:
  - checks:
END
done

ln -s "$documents/checks.toml" .squadron.toml
python3 advance.py --set-up

commit() {
  git add -A
  git -c user.name="Carry Fixture" -c user.email=carry@example.invalid commit -q -m "$1"
}
git init -q -b main
commit "docs: plan the counter"
cf init --lite --name "$name" > /dev/null
cf config set workflow.review_enabled true > /dev/null
if [ -n "$(git status --porcelain)" ]; then
  commit "chore: make it a Context Forge project"
fi
echo "made $PWD"
