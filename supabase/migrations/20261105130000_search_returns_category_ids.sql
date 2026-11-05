-- ============================================
-- AquaSearch
-- 검색 결과에 category_ids 포함
-- ============================================


-- 반환 열이 바뀌면 CREATE OR REPLACE 가 안 되므로 지우고 다시 만든다
-- (본문은 대시보드에서 만든 기존 함수와 같고 category_ids 만 추가)
DROP FUNCTION IF EXISTS public.search_products_normalized(text);

CREATE FUNCTION public.search_products_normalized(search_query text)
RETURNS TABLE(
    id bigint,
    name text,
    shop_id bigint,
    price bigint,
    status text,
    product_url text,
    image_url text,
    shop_name text,
    category_ids bigint[]
)
LANGUAGE sql
STABLE
AS $function$
  SELECT
    sp.id,
    sp.name,
    sp.shop_id,
    sp.price,
    sp.status,
    sp.product_url,
    sp.image_url,
    s.name AS shop_name,
    sp.category_ids
  FROM shop_products sp
  LEFT JOIN shops s
    ON s.id = sp.shop_id
  WHERE
    replace(sp.name, ' ', '')
    ILIKE
    '%' || replace(search_query, ' ', '') || '%';
$function$;

GRANT EXECUTE ON FUNCTION public.search_products_normalized(text)
    TO anon, authenticated, service_role;
