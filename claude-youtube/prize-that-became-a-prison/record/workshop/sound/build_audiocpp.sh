#!/bin/bash
set -e
cd /home/user/0xshug0/audio.cpp
nice -n 15 scripts/build_linux.sh --backend cpu --target audiocpp_cli --jobs 2
echo BUILD_DONE
