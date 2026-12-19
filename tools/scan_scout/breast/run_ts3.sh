#!/bin/bash
cd /root/w
for h in Rb Lb Ra La; do
  if [ ! -f seg/abm_$h.nii.gz ]; then
    echo "== abdominal_muscles $h $(date +%T)"
    TotalSegmentator -i nii/br_q$h.nii.gz -o seg/abm_$h.nii.gz -ta abdominal_muscles -ml -d cpu -nr 1 -ns 1 2>&1 | grep -v -i "warn\|%|" | tail -8
    echo "== done $h $(date +%T)"
  fi
done
./py/run_ts2.sh
TotalSegmentator -i nii/br_ts.nii.gz -o seg/trunk_cavities.nii.gz -ta trunk_cavities -ml -d cpu -nr 1 -ns 1 2>&1 | grep -v -i "warn\|%|" | tail -4
echo ALLDONE3
