. $WORK/lt2/env.sh; cd $ROOT
TIME=night $BPY -I scenes/shoot.py -- lake_town porch,vigil,street out/stages/lake_town/c1.png --res 960x540 --spp 24 > $S/r4.log 2>&1
TIME=dawn CAR=1 $BPY -I scenes/shoot.py -- lake_town driveway,drone out/stages/lake_town/c1.png --res 960x540 --spp 24 > $S/r5.log 2>&1
TIME=night $BPY -I scenes/shoot.py -- lake_town window out/stages/lake_town/c1_window.png --res 960x540 --spp 24 > $S/r6.log 2>&1
TIME=night $BPY -I scenes/shoot.py -- lake_town porch_night,street_night,vigil_night out/stages/lake_town/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080 > $S/r7.log 2>&1
