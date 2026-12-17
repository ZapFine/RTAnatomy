#!/bin/bash
cd /root/w
for t in total headneck_bones_vessels headneck_muscles head_glands_cavities head_muscles craniofacial_structures; do
  if [ ! -f seg/$t.nii.gz ]; then
    echo "== $t $(date +%T)"
    TotalSegmentator -i nii/hn_ct.nii.gz -o seg/$t.nii.gz -ta $t -ml -d cpu -nr 1 -ns 1 2>&1 | grep -v -i "warn\|%|" | tail -8
    echo "== done $t $(date +%T) rc=$?"
  fi
done
echo ALLDONE
