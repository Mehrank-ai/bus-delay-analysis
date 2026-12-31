#!/usr/bin/env bash
# Step 1.5. Run line by line so each command and its output fit in a screenshot.
# If you already ran it once, add -f after -put to replace the files.
set -x
whoami; date
hdfs dfs -mkdir -p /user/$USER/busdelay/raw /user/$USER/busdelay/lookup
hdfs dfs -put data/processed/bus_main.csv /user/$USER/busdelay/raw/
hdfs dfs -put data/processed/weather.csv /user/$USER/busdelay/lookup/
hdfs dfs -ls -h /user/$USER/busdelay/raw
hdfs dfs -cat /user/$USER/busdelay/raw/bus_main.csv | head -n 3
mkdir -p /tmp/busget && hdfs dfs -get -f /user/$USER/busdelay/raw/bus_main.csv /tmp/busget/
ls -lh /tmp/busget
hdfs dfs -du -h /user/$USER/busdelay
hdfs fsck /user/$USER/busdelay -files -blocks
