-- Menu maintenance queries for AWS RDS PostgreSQL (database used by Django).
-- Run with:  psql "host=$DB_HOST dbname=$DB_NAME user=$DB_USER sslmode=require" -f file.sql
-- WARNING: run one block at a time and edit the example values first.
-- Running the whole file applies every example change.

-- 1. View the menu
SELECT c.name AS category, m.name, m.price, m.is_available
FROM restaurant_menuitem m
JOIN restaurant_category c ON c.id = m.category_id
ORDER BY c.sort_order, m.name;

-- 2. Change one price
UPDATE restaurant_menuitem SET price = 19.49, updated_at = NOW()
WHERE name = 'Butter Chicken';

-- 3. Mark a dish sold out / back in stock
UPDATE restaurant_menuitem SET is_available = FALSE, updated_at = NOW()
WHERE name = 'Lamb Rogan Josh';
UPDATE restaurant_menuitem SET is_available = TRUE, updated_at = NOW()
WHERE name = 'Lamb Rogan Josh';

-- 4. Add a new dish (does nothing if the name already exists)
INSERT INTO restaurant_menuitem
  (category_id, name, description, price, is_vegetarian, is_alcoholic,
   spice_level, is_available, is_featured, image_url, updated_at)
SELECT id, 'Paneer Lababdar', 'Paneer in rich onion-tomato gravy', 17.49,
       TRUE, FALSE, 1, TRUE, FALSE, '', NOW()
FROM restaurant_category WHERE name = 'Vegetarian Curries'
ON CONFLICT (name) DO NOTHING;

-- 5. Raise all bread prices by 5% (preview with ROLLBACK, apply with COMMIT)
BEGIN;
UPDATE restaurant_menuitem SET price = ROUND(price * 1.05, 2), updated_at = NOW()
WHERE category_id = (SELECT id FROM restaurant_category WHERE name = 'Indian Breads');
SELECT name, price FROM restaurant_menuitem
WHERE category_id = (SELECT id FROM restaurant_category WHERE name = 'Indian Breads');
ROLLBACK;

-- 6. Hide a dish permanently (safer than DELETE; keeps history)
UPDATE restaurant_menuitem SET is_available = FALSE, is_featured = FALSE, updated_at = NOW()
WHERE name = 'Mixed Pickle';

-- 7. Best sellers, last 30 days
SELECT i.name, SUM(i.quantity) AS sold, SUM(i.quantity * i.price) AS sales
FROM restaurant_orderitem i
JOIN restaurant_order o ON o.id = i.order_id
WHERE o.status <> 'cancelled' AND o.created_at >= NOW() - INTERVAL '30 days'
GROUP BY i.name ORDER BY sold DESC LIMIT 10;
