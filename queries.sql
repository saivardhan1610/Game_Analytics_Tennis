-- Assignment query library for Game Analytics: Tennis Data.
-- Run after database/schema.sql and database/insert_data.py complete successfully.

USE `{DB_NAME}`;

-- Competitions 1: List competitions with categories.
SELECT
  c.competition_id,
  c.competition_name,
  cat.category_name,
  c.type,
  c.gender,
  c.parent_id
FROM competitions AS c
INNER JOIN categories AS cat
  ON c.category_id = cat.category_id
ORDER BY cat.category_name, c.competition_name;

-- Competitions 2: Count competitions per category.
SELECT
  cat.category_name,
  COUNT(c.competition_id) AS competition_count
FROM categories AS cat
LEFT JOIN competitions AS c
  ON cat.category_id = c.category_id
GROUP BY cat.category_id, cat.category_name
ORDER BY competition_count DESC, cat.category_name;

-- Competitions 3: Find doubles competitions.
SELECT
  competition_id,
  competition_name,
  gender,
  parent_id
FROM competitions
WHERE LOWER(type) = 'doubles'
ORDER BY competition_name;

-- Competitions 4: Competitions in ITF Men.
SELECT
  c.competition_id,
  c.competition_name,
  c.type,
  c.gender
FROM competitions AS c
INNER JOIN categories AS cat
  ON c.category_id = cat.category_id
WHERE LOWER(cat.category_name) = 'itf men'
ORDER BY c.competition_name;

-- Competitions 5: Parent and sub competitions.
SELECT
  parent.competition_id AS parent_competition_id,
  parent.competition_name AS parent_competition_name,
  child.competition_id AS child_competition_id,
  child.competition_name AS child_competition_name,
  child.type,
  child.gender
FROM competitions AS parent
INNER JOIN competitions AS child
  ON child.parent_id = parent.competition_id
ORDER BY parent.competition_name, child.competition_name;

-- Competitions 6: Distribution of competition types by category.
SELECT
  cat.category_name,
  COALESCE(c.type, 'unknown') AS competition_type,
  COUNT(*) AS competition_count
FROM competitions AS c
INNER JOIN categories AS cat
  ON c.category_id = cat.category_id
GROUP BY cat.category_name, COALESCE(c.type, 'unknown')
ORDER BY cat.category_name, competition_count DESC;

-- Competitions 7: Top-level competitions.
SELECT
  competition_id,
  competition_name,
  type,
  gender
FROM competitions
WHERE parent_id IS NULL
ORDER BY competition_name;

-- Venues 1: List venues with complexes.
SELECT
  v.venue_id,
  v.venue_name,
  v.city_name,
  v.country_name,
  v.timezone,
  cx.complex_name
FROM venues AS v
INNER JOIN complexes AS cx
  ON v.complex_id = cx.complex_id
ORDER BY cx.complex_name, v.venue_name;

-- Venues 2: Count venues in each complex.
SELECT
  cx.complex_id,
  cx.complex_name,
  COUNT(v.venue_id) AS venue_count
FROM complexes AS cx
LEFT JOIN venues AS v
  ON cx.complex_id = v.complex_id
GROUP BY cx.complex_id, cx.complex_name
ORDER BY venue_count DESC, cx.complex_name;

-- Venues 3: Venues by country, example Chile.
SELECT
  venue_id,
  venue_name,
  city_name,
  country_name,
  timezone
FROM venues
WHERE country_name = 'Chile'
ORDER BY city_name, venue_name;

-- Venues 4: Venue timezones.
SELECT
  venue_id,
  venue_name,
  country_name,
  timezone
FROM venues
ORDER BY timezone, country_name, venue_name;

-- Venues 5: Complexes having multiple venues.
SELECT
  cx.complex_id,
  cx.complex_name,
  COUNT(v.venue_id) AS venue_count
FROM complexes AS cx
INNER JOIN venues AS v
  ON cx.complex_id = v.complex_id
GROUP BY cx.complex_id, cx.complex_name
HAVING COUNT(v.venue_id) > 1
ORDER BY venue_count DESC, cx.complex_name;

-- Venues 6: Country-wise venues.
SELECT
  country_name,
  COUNT(*) AS venue_count,
  COUNT(DISTINCT city_name) AS city_count
FROM venues
GROUP BY country_name
ORDER BY venue_count DESC, country_name;

-- Venues 7: Venues of a specific complex, example Nacional.
SELECT
  v.venue_id,
  v.venue_name,
  v.city_name,
  v.country_name,
  v.timezone,
  cx.complex_name
FROM venues AS v
INNER JOIN complexes AS cx
  ON v.complex_id = cx.complex_id
WHERE cx.complex_name LIKE '%Nacional%'
ORDER BY v.venue_name;

-- Rankings 1: Competitors with rank.
SELECT
  cr.`rank`,
  c.name,
  c.country,
  c.country_code,
  cr.movement,
  cr.points
FROM competitor_rankings AS cr
INNER JOIN competitors AS c
  ON cr.competitor_id = c.competitor_id
ORDER BY cr.`rank` ASC;

-- Rankings 2: Top 5 competitors.
SELECT
  cr.`rank`,
  c.name,
  c.country,
  cr.points
FROM competitor_rankings AS cr
INNER JOIN competitors AS c
  ON cr.competitor_id = c.competitor_id
ORDER BY cr.`rank` ASC
LIMIT 5;

-- Rankings 3: Stable rankings.
SELECT
  cr.`rank`,
  c.name,
  c.country,
  cr.points
FROM competitor_rankings AS cr
INNER JOIN competitors AS c
  ON cr.competitor_id = c.competitor_id
WHERE cr.movement = 0
ORDER BY cr.`rank` ASC;

-- Rankings 4: Total points country-wise.
SELECT
  c.country,
  c.country_code,
  SUM(cr.points) AS total_points,
  AVG(cr.points) AS average_points,
  COUNT(*) AS ranked_competitors
FROM competitors AS c
INNER JOIN competitor_rankings AS cr
  ON c.competitor_id = cr.competitor_id
GROUP BY c.country, c.country_code
ORDER BY total_points DESC;

-- Rankings 5: Competitors per country.
SELECT
  country,
  country_code,
  COUNT(*) AS competitor_count
FROM competitors
GROUP BY country, country_code
ORDER BY competitor_count DESC, country;

-- Rankings 6: Highest scoring competitors.
SELECT
  c.name,
  c.country,
  cr.`rank`,
  cr.points,
  cr.movement
FROM competitor_rankings AS cr
INNER JOIN competitors AS c
  ON cr.competitor_id = c.competitor_id
ORDER BY cr.points DESC, cr.`rank` ASC
LIMIT 20;
