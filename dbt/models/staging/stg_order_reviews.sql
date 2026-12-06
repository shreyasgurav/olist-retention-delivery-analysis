-- One row per order.
-- 547 orders have 2 or 3 reviews, and review_id repeats across orders.
-- We keep the most recent answer per order, because it is the customer's latest opinion.
with ranked as (
    select
        review_id,
        order_id,
        cast(review_score as integer)               as review_score,
        review_comment_title,
        review_comment_message,
        cast(review_creation_date as timestamp)     as review_created_at,
        cast(review_answer_timestamp as timestamp)  as review_answered_at,
        row_number() over (
            partition by order_id
            order by cast(review_answer_timestamp as timestamp) desc, review_id
        ) as rn,
        count(*) over (partition by order_id)       as reviews_for_order
    from {{ source('raw', 'order_reviews') }}
)
select
    order_id,
    review_id,
    review_score,
    review_comment_title,
    review_comment_message,
    review_comment_message is not null  as has_comment,
    review_created_at,
    review_answered_at,
    reviews_for_order
from ranked
where rn = 1
