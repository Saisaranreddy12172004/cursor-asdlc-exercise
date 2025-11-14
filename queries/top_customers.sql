WITH order_totals AS (
    SELECT
        o.id AS order_id,
        o.customer_id,
        o.status,
        SUM(oi.quantity * oi.unit_price) AS revenue,
        SUM(oi.quantity) AS items
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.id
    GROUP BY o.id
)
SELECT
    c.id AS customer_id,
    c.first_name || ' ' || c.last_name AS customer,
    c.city,
    COUNT(DISTINCT o.id) AS orders,
    SUM(t.items) AS items,
    ROUND(SUM(t.revenue), 2) AS revenue,
    ROUND(SUM(t.revenue) / NULLIF(COUNT(DISTINCT o.id), 0), 2) AS avg_order_value,
    (
        SELECT pc.category
        FROM (
            SELECT p.category, SUM(oi2.quantity * oi2.unit_price) AS cat_revenue
            FROM order_items oi2
            JOIN orders o2 ON o2.id = oi2.order_id
            JOIN products p ON p.id = oi2.product_id
            WHERE o2.customer_id = c.id AND o2.status NOT IN ('cancelled', 'refunded')
            GROUP BY p.category
            ORDER BY cat_revenue DESC
            LIMIT 1
        ) AS pc
    ) AS top_category
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN order_totals t ON t.order_id = o.id
WHERE o.status NOT IN ('cancelled', 'refunded')
GROUP BY c.id
ORDER BY revenue DESC
LIMIT 10;
