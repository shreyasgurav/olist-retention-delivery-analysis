-- Question: Do orders with several items or several sellers get worse reviews?
-- Scope: delivered orders with a review.
-- Found while checking the model: item_count was the second most important feature.
select
    case
        when seller_count > 1 then '3. two or more sellers'
        when item_count > 1   then '2. one seller with two or more items'
        else                       '1. one item'
    end                                          as basket_type,
    count(*)                                     as orders,
    round(100.0 * count(*) / sum(count(*)) over (), 2) as pct_of_orders,
    round(100.0 * avg(is_bad_review::int), 1)    as bad_review_pct,
    round(100.0 * avg(is_late::int), 1)          as late_pct,
    round(avg(review_score), 2)                  as avg_review
from marts.fct_orders
where is_delivered and has_review
group by 1
order by 1
