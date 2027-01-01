while pgrep -f "film.py J 100" >/dev/null; do sleep 1; done; pkill -f "film.py M 100"; rm -f r/M* r/F*
v/bin/python film.py F 100 40 $PWD/r/F 0 > r/lF 2>&1; echo F $SECONDS
v/bin/python film.py W 75 20 $PWD/r/W 0 -0.1 0.14 0.29 0.43 0.57 0.71 0.86 1.1 1.2 1 > r/lW 2>&1; echo W $SECONDS
v/bin/python film.py M 100 40 $PWD/r/M 0 > r/lM 2>&1; echo M $SECONDS
v/bin/python film.py O 75 20 $PWD/r/O 0 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1 > r/lO 2>&1; echo O $SECONDS; echo DONE
