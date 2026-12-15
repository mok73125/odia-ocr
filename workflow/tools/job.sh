#!/bin/bash 
# WARNING (2026-10-27): in the cloud workspace, detached jobs started here are STOPPED a few minutes after the assistant's
# reply ends (restarts confirmed by uptime at 12:11 and 12:22, each right after a user message; the comparison was cut twice). For runs longer than one
# reply, start them with the assistant's tracked background-task tool instead (Bash run_in_background); tools/compare.sh
# is resumable, so a rerun only does the missing runs.
# Safe job control by name (no pgrep/pkill -f, which matched its own command line twice tonight and
# (1) left a wait loop hanging, (2) killed the shell that was rewriting a script).
#   tools/job.sh start NAME CMD...   run CMD in the background; PID in run/NAME.pid, output in run/NAME.log
#   tools/job.sh stop NAME           kill that job's whole process group
#   tools/job.sh status [NAME]       running / finished (exit code) / INTERRUPTED (gone without exit code) for one or all jobs
#   tools/job.sh wait NAME           block until it finishes
cd "$(dirname "$0")/.."; mkdir -p run; act=$1; name=$2
alive() { [ -e /proc/$1 ] && ! grep -q "^[0-9]* ([^)]*) Z" /proc/$1/stat; }
case $act in
  start) shift 2; rm -f run/$name.exit; setsid bash -c "( $* ); echo \$? > run/$name.exit" > run/$name.log 2>&1 & echo $! > run/$name.pid; echo "started $name pid $(cat run/$name.pid)";;
  stop)  p=$(cat run/$name.pid 2>/dev/null) && kill -- -$p 2>/dev/null && echo "stopped $name" || echo "$name not running";;
  wait)  p=$(cat run/$name.pid); while alive $p; do sleep 5; done; echo "$name exit $(cat run/$name.exit 2>/dev/null)";;
  status) for f in run/${name:-*}.pid; do n=$(basename $f .pid); p=$(cat $f)
            if alive $p; then echo "$n running (pid $p)"; elif [ -f run/$n.exit ]; then echo "$n finished, exit $(cat run/$n.exit)"; else echo "$n INTERRUPTED: process gone, no exit code (workspace restart or kill); rerun it"; fi; done;;
  *) sed -n 2,7p "$0";;
esac
