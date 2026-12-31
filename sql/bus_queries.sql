-- BigQuery SQL for the bus delay tables. Replace your-project-id with your project ID.
-- Tables: sales_dw.incidents, sales_dw.companies, sales_dw.boroughs, survey.incidents_by_school

-- 1. Incidents and average delay by borough
SELECT b.boro_clean AS borough, COUNT(*) AS incidents, ROUND(AVG(i.delay_minutes), 1) AS avg_delay
FROM `your-project-id.sales_dw.incidents` AS i
JOIN `your-project-id.sales_dw.boroughs` AS b USING (boro_id)
GROUP BY borough
ORDER BY incidents DESC;

-- 2. Student-minutes lost by company, with unusable student counts shown separately
SELECT c.company_clean AS company,
       SUM(IF(i.students >= 1, i.delay_minutes * i.students, NULL)) AS student_minutes,
       COUNTIF(i.students = 0) AS zero_student_rows,
       COUNTIF(i.students IS NULL) AS missing_student_rows
FROM `your-project-id.sales_dw.incidents` AS i
JOIN `your-project-id.sales_dw.companies` AS c USING (company_id)
GROUP BY company
ORDER BY student_minutes DESC;

-- 3. Share of long delays by reason (breakdowns have no delay time, so they are left out)
SELECT reason, COUNT(*) AS incidents, ROUND(AVG(IF(delay_minutes > 30, 1, 0)) * 100, 1) AS long_delay_percent
FROM `your-project-id.sales_dw.incidents`
WHERE delay_minutes IS NOT NULL
GROUP BY reason
HAVING COUNT(*) >= 10
ORDER BY long_delay_percent DESC;

-- 4. Simulated profit by school year
SELECT school_year, ROUND(SUM(students * sim_funding_per_student), 2) AS sim_revenue,
       ROUND(SUM(students * sim_cost_per_student), 2) AS sim_expenses,
       ROUND(SUM(students * (sim_funding_per_student - sim_cost_per_student)), 2) AS sim_profit
FROM `your-project-id.sales_dw.incidents`
GROUP BY school_year
ORDER BY school_year;

-- 5. Schools named in the most incidents
SELECT school_code, COUNT(*) AS incidents
FROM `your-project-id.survey.incidents_by_school`
WHERE school_code IS NOT NULL
GROUP BY school_code
ORDER BY incidents DESC
LIMIT 10;

-- 6. Unusual months: average delay more than 1.5 standard deviations from the normal month
WITH monthly AS (
  SELECT DATE_TRUNC(DATE(occurred_on), MONTH) AS month, COUNT(*) AS incidents, AVG(delay_minutes) AS avg_delay
  FROM `your-project-id.sales_dw.incidents`
  WHERE delay_minutes IS NOT NULL
  GROUP BY month
), scored AS (
  SELECT *, LAG(avg_delay) OVER (ORDER BY month) AS previous_month,
         (avg_delay - AVG(avg_delay) OVER ()) / NULLIF(STDDEV(avg_delay) OVER (), 0) AS z
  FROM monthly
)
SELECT month, incidents, ROUND(avg_delay, 1) AS avg_delay, ROUND(previous_month, 1) AS previous_month, ROUND(z, 2) AS z
FROM scored
WHERE ABS(z) > 1.5
ORDER BY month;
