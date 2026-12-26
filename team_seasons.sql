-- Every team season in the year range with its franchise name
SELECT
    t.yearID,
    t.lgID,
    t.teamID,
    t.franchID,
    t.name,
    t.G,
    t.W,
    t.L,
    t.R,
    t.RA,
    f.franchName
FROM teams t
JOIN franchises f ON f.franchID = t.franchID
WHERE t.yearID BETWEEN :first_year AND :last_year
  AND t.G > 0
  AND t.W + t.L > 0
  AND t.R IS NOT NULL
  AND t.RA IS NOT NULL
ORDER BY t.yearID, f.franchName;
