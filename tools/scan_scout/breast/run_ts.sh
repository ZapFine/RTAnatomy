#!/bin/bash
cd /root/w
for t in total breasts abdominal_muscles thigh_shoulder_muscles trunk_cavities; do
  if [ ! -f seg/$t.nii.gz ]; then
    echo "== $t $(date +%T)"
    TotalSegmentator -i nii/br_ts.nii.gz -o seg/$t.nii.gz -ta $t -ml -d cpu -nr 1 -ns 1 2>&1 | grep -v -i "warn\|%|" | tail -8
    echo "== done $t $(date +%T)"
  fi
done
echo ALLDONE
