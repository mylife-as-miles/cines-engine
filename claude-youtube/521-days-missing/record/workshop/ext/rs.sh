S=$WORK
$S/bpyenv/bin/python -I $S/ext/run_sky.py -- "$@" 2>&1 | tail -12; $S/gfxenv/bin/python -c "
import numpy as np; from PIL import Image; Image.fromarray(np.load('$S/ext/sky.npy')).save('$S/ext/sky.png')"
