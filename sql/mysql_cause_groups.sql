-- Step 7.1. A small MySQL table for Power BI. Run it in the MySQL command line client:
--   SOURCE C:/Users/pc/Documents/BDA_Lab/bus-delay-project/sql/mysql_cause_groups.sql
CREATE DATABASE IF NOT EXISTS busdelay;
USE busdelay;
DROP TABLE IF EXISTS cause_groups;
CREATE TABLE cause_groups (
  reason VARCHAR(60) PRIMARY KEY,
  cause_group VARCHAR(20) NOT NULL
);
INSERT INTO cause_groups VALUES
  ('Heavy Traffic', 'Road'), ('Weather Conditions', 'Road'), ('Accident', 'Road'),
  ('Mechanical Problem', 'Vehicle'), ('Flat Tire', 'Vehicle'), ('Won''t Start', 'Vehicle'),
  ('Problem Run', 'Operations'), ('Delayed by School', 'Operations'),
  ('Late return from Field Trip', 'Operations'), ('Other', 'Operations');
SELECT * FROM cause_groups;
