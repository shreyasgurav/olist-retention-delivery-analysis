-- One row per product, with the English category name.
-- 610 products have no category, and 2 Portuguese categories have no translation, so we fill them by hand.
select
    p.product_id,
    coalesce(p.product_category_name, 'unknown') as category_pt,
    coalesce(
        t.product_category_name_english,
        case p.product_category_name
            when 'pc_gamer' then 'pc_gamer'
            when 'portateis_cozinha_e_preparadores_de_alimentos' then 'portable_kitchen_food_preparers'
        end,
        'unknown'
    ) as category,
    cast(p.product_photos_qty as integer)          as photos_qty,
    cast(p.product_description_lenght as integer)  as description_length,
    cast(p.product_weight_g as double)             as weight_g,
    cast(p.product_length_cm as double)            as length_cm,
    cast(p.product_height_cm as double)            as height_cm,
    cast(p.product_width_cm as double)             as width_cm
from {{ source('raw', 'products') }} p
left join {{ source('raw', 'category_translation') }} t
    on p.product_category_name = t.product_category_name
