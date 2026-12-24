. $WORK/lt2/env.sh; cd $ROOT
TIME=night $BPY -I scenes/shoot.py -- lake_town porch,street,vigil out/stages/lake_town/p2.png --res 960x540 --spp 24 > $S/r2.log 2>&1
TIME=dawn CAR=1 $BPY -I scenes/shoot.py -- lake_town driveway,drone out/stages/lake_town/p2.png --res 960x540 --spp 24 > $S/r3.log 2>&1
