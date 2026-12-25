cd /root/wi
r(){ t=$1; tag=$8; for k in 1 2; do [ -f seg/$t$tag.nii.gz ] || { echo "== $t$tag $(date +%T)"; flock /tmp/heavy.lock python3 py/crop_run.py "$@"; echo "done $(date +%T)"; }; done; }
[ -f seg/headneck_bones_vessels.nii.gz ] || r headneck_bones_vessels 60 330 40 330 20 330
r head_glands_cavities 70 320 0 270 130 346
r head_muscles 70 320 0 290 120 346
r headneck_muscles 40 350 20 344 120 330 _a
r headneck_muscles 0 390 20 344 0 160 _b
r total 0 390 0 344 0 346
echo ALLDONE
