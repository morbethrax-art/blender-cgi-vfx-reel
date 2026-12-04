#!/bin/bash
# Renders all scenes in sequence and encodes MP4s.
cd "$(dirname "$0")"
encode() { ffmpeg -y -loglevel error -framerate 24 -i out/$1/f_%04d.png -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p videos/$2.mp4; }
mkdir -p videos
for job in "01_product_turntable 96" "02_lowpoly_flythrough 96" "03_procedural_wave 96" "04_rigidbody_destruction 96" "05_logo_reveal 96" "06_particle_vortex 96"; do
  set -- $job
  n=${1:0:2}
  [ -f videos/$1.mp4 ] && continue
  : # frames already rendered are skipped (use_overwrite=False)
  python3 $1.py $2
  encode $n $1
done
echo "All shots rendered to videos/"
