-- Question: When multi-item orders get a bad review, do customers say something is missing?
-- Scope: delivered orders with a 1 or 2 star review that has a comment.
-- This is a rough keyword check on Portuguese comments, not a proper text model:
--   "apenas/somente/so um" (only one), "falta/faltou/faltando" (missing), "nao recebi" (did not receive).
-- Accents are removed first with strip_accents so "só" and "não" match too.
with bad as (
    select
        o.order_id,
        case
            when o.seller_count > 1 then '3. two or more sellers'
            when o.item_count > 1   then '2. one seller with two or more items'
            else                         '1. one item'
        end as basket_type,
        strip_accents(lower(r.review_comment_message)) as msg
    from marts.fct_orders o
    join staging.stg_order_reviews r using (order_id)
    where o.is_delivered and r.review_score <= 2 and r.has_comment
)
select
    basket_type,
    count(*) as bad_reviews_with_comment,
    sum(regexp_matches(msg, '(apenas|somente|so) (um|uma|1)\b|falt(a|ou|ando)|nao recebi')::int) as mention_missing,
    round(100.0 * avg(regexp_matches(msg, '(apenas|somente|so) (um|uma|1)\b|falt(a|ou|ando)|nao recebi')::int), 1)
        as mention_missing_pct
from bad
group by 1
order by 1
