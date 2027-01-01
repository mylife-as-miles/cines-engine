#!/bin/bash
# The recorded instruments of the score: only the folders that audio/score/engine.py plays, at the state they were used in.
#     audio/tools/fetch_samples.sh [folder]        default: $NF_SAMPLES or /home/user/samples; about 0.9 GB, needs git
# All three libraries are in the public domain (CC0), so nothing has to be named in the film. Who made them, all the same:
#     VSCO 2 Community Edition, Versilian Studios (strings) · Versilian Community Sample Library (bowed vibraphone, an upright
#     piano made by Knight) · the solo cello of Karoryfer Samples and bigcat Instruments, played by Kamila Borowiak
# Not here: accordion and cimbalom, MuseScore_General.sf3 (MIT), Debian/Ubuntu package musescore-general-soundfont.
set -euo pipefail
to=${1:-${NF_SAMPLES:-/home/user/samples}}
mkdir -p "$to"

get() {                                             # name, address, commit, folders ...
  local d="$to/$1" url=$2 at=$3; shift 3
  if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null)" = "$at" ] && [ -d "$d/$1" ]; then echo "$d: there"; return; fi
  [ -e "$d" ] && { echo "$d exists but is not at $at: move it away first" >&2; exit 1; }
  git clone --quiet --filter=blob:none --no-checkout "$url" "$d"
  git -C "$d" sparse-checkout set --no-cone "${@/#//}"
  git -C "$d" -c advice.detachedHead=false checkout --quiet "$at"
  echo "$d: $(du -sh --exclude=.git "$d" | cut -f1)"
}

get vsco2 https://github.com/sgossner/VSCO-2-CE 52ceb8232052f43e60090dbdccc6eff7d0252ac2 \
  "Strings/Solo Violin/Arco Vib" "Strings/Cello Section/susvib" "Strings/Viola Section/susvib" \
  "Strings/Violin Section/susVib" "Strings/Solo Contrabass/SusVib"
get vcsl https://github.com/sgossner/VCSL 7f9e4b50cf48d03092cbcb8091c77bc67cd81409 \
  "Idiophones/Struck Idiophones/Vibraphone/Bowed" "Chordophones/Zithers/Upright Piano, Knight/Sustains"
get kbcello https://github.com/sfzinstruments/karoryfer-bigcat.cello 6fd75fbfc1dbb3109bf26220ba1adea46188a18b "Samples/sus"
