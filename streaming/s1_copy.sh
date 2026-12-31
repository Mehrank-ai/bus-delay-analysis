#!/usr/bin/env bash
# Step 5.1b. Copies the files one at a time into the HDFS stream folder.
# Usage: bash streaming/s1_copy.sh FIRST LAST SECONDS     example: bash streaming/s1_copy.sh 1 12 5
IN=/user/$USER/busdelay/stream_in
hdfs dfs -mkdir -p $IN /user/$USER/busdelay/stream_tmp
for i in $(seq -f "%02g" ${1:-1} ${2:-24}); do
  # copy under another folder first, then move, so Spark never reads half a file
  hdfs dfs -put -f data/processed/stream_parts/part_$i.csv /user/$USER/busdelay/stream_tmp/
  hdfs dfs -mv /user/$USER/busdelay/stream_tmp/part_$i.csv $IN/
  echo "$(date '+%F %T') part_$i.csv"
  sleep ${3:-5}
done
hdfs dfs -ls $IN
