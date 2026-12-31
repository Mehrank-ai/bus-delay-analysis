#!/usr/bin/env bash
# Step 6.5. Restrict a folder, then try to read it as another user.
D=/user/$USER/busdelay/private
hdfs dfs -mkdir -p $D && echo "private test" | hdfs dfs -put -f - $D/note.txt
hdfs dfs -chmod 700 $D
hdfs dfs -ls -d $D
echo "As $USER:"; hdfs dfs -cat $D/note.txt
echo "As guest (should be refused):"; HADOOP_USER_NAME=guest hdfs dfs -cat $D/note.txt
