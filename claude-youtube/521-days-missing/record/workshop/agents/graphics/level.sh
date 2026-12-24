# level.sh PID: keeps my render queue (its own session) at the weight written in the file ag, as long as the queue lives
G=$(dirname $0); while [ -d /proc/$1 ]; do cat $G/ag > /proc/$1/autogroup 2>/dev/null; sleep 3; done
