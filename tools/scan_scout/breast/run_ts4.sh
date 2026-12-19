#!/bin/bash
cd /root/w
while ! grep -q ALLDONE3 ts3.log; do sleep 10; done
for h in Rc Lc; do
    echo "== abdominal_muscles $h $(date +%T)"
    TotalSegmentator -i nii/br_q$h.nii.gz -o seg/abm_$h.nii.gz -ta abdominal_muscles -ml -d cpu -nr 1 -ns 1 2>&1 | grep -v -i "warn\|%|" | tail -3
done
echo ALLDONE4
