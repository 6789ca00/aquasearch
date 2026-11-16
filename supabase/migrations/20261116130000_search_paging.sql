-- ============================================
-- AquaSearch
-- 검색 결과 필터 · 정렬 · 페이지 나누기
-- ============================================


-- 인자가 바뀌므로 지우고 다시 만든다
DROP FUNCTION IF EXISTS public.search_products(jsonb);


-- ============================================
-- 1. 검색 조건
-- ============================================

-- term_groups 를 WHERE 절 조건으로 바꾼다. 검색할 단어가 없으면 NULL
-- 예: [["카디널","카디날"],["알비노"]]
--     → sp.name_norm LIKE ANY ('{%카디널%,%카디날%}') AND sp.name_norm LIKE ANY ('{%알비노%}')
-- 어댑터를 거치지 않고 직접 호출해도 안전하도록 여기서도 정규화하고 개수를 제한한다
-- 조건을 문자열로 만드는 이유: 배열을 상수로 넣어야 trgm 인덱스를 쓴다
CREATE FUNCTION public.search_condition(term_groups jsonb)
RETURNS text
LANGUAGE plpgsql
IMMUTABLE
AS $function$
DECLARE
    conditions text[] := '{}';
    term_group jsonb;
    patterns text[];
BEGIN
    IF jsonb_typeof(term_groups) <> 'array' THEN
        RETURN NULL;
    END IF;

    FOR term_group IN
        SELECT value FROM jsonb_array_elements(term_groups) LIMIT 5
    LOOP
        CONTINUE WHEN jsonb_typeof(term_group) <> 'array';

        SELECT array_agg('%' || term || '%')
        INTO patterns
        FROM (
            SELECT regexp_replace(lower(value), '[^0-9a-z가-힣]', '', 'g') AS term
            FROM jsonb_array_elements_text(term_group)
            LIMIT 200
        ) AS terms
        WHERE term <> '';

        IF patterns IS NOT NULL THEN
            conditions := conditions
                || format('sp.name_norm LIKE ANY (%L::text[])', patterns);
        END IF;
    END LOOP;

    IF cardinality(conditions) = 0 THEN
        RETURN NULL;
    END IF;

    RETURN array_to_string(conditions, ' AND ');
END;
$function$;


-- ============================================
-- 2. 상품 검색 (한 페이지)
-- ============================================

-- 묶음 안의 단어는 하나만 들어 있으면 되고 (OR), 묶음은 모두 만족해야 한다 (AND)
-- 필터는 NULL 이면 적용하지 않는다
-- sort: default (판매중 먼저, 가격 낮은순) / price_asc / price_desc
-- total_count: 페이지를 나누기 전 전체 건수 (모든 행에 같은 값)
CREATE FUNCTION public.search_products(
    term_groups jsonb,
    filter_status text DEFAULT NULL,
    filter_shop_ids bigint[] DEFAULT NULL,
    filter_category_ids bigint[] DEFAULT NULL,
    sort text DEFAULT 'default',
    page_size integer DEFAULT 40,
    page_offset integer DEFAULT 0
)
RETURNS TABLE(
    id bigint,
    name text,
    shop_id bigint,
    price bigint,
    status text,
    product_url text,
    image_url text,
    shop_name text,
    category_ids bigint[],
    total_count bigint
)
LANGUAGE plpgsql
STABLE
AS $function$
DECLARE
    condition text := public.search_condition(term_groups);
    ordering text;
BEGIN
    -- 검색할 단어가 하나도 없으면 전체가 나오지 않게 빈 결과
    IF condition IS NULL THEN
        RETURN;
    END IF;

    -- 같은 값끼리는 id 순서로 고정해야 페이지가 겹치지 않는다
    ordering := CASE sort
        WHEN 'price_asc' THEN 'sp.price ASC NULLS LAST, sp.id'
        WHEN 'price_desc' THEN 'sp.price DESC NULLS LAST, sp.id'
        ELSE '(sp.status = ''on_sale'') DESC, sp.price ASC NULLS LAST, sp.id'
    END;

    RETURN QUERY EXECUTE
        'SELECT
            sp.id,
            sp.name,
            sp.shop_id,
            sp.price,
            sp.status,
            sp.product_url,
            sp.image_url,
            s.name AS shop_name,
            sp.category_ids,
            count(*) OVER () AS total_count
        FROM public.shop_products sp
        LEFT JOIN public.shops s
            ON s.id = sp.shop_id
        WHERE ' || condition || '
            AND ($1 IS NULL OR sp.status = $1)
            AND ($2 IS NULL OR sp.shop_id = ANY ($2))
            AND ($3 IS NULL OR sp.category_ids && $3)
        ORDER BY ' || ordering || '
        LIMIT $4 OFFSET $5'
    USING
        filter_status,
        filter_shop_ids,
        filter_category_ids,
        least(greatest(page_size, 1), 100),
        greatest(page_offset, 0);
END;
$function$;

GRANT EXECUTE ON FUNCTION public.search_products(
    jsonb, text, bigint[], bigint[], text, integer, integer
) TO anon, authenticated, service_role;


-- ============================================
-- 3. 검색 결과의 쇼핑몰 목록 (쇼핑몰 필터용)
-- ============================================

-- 필터와 상관없이 검색어에 걸리는 전체 상품 기준
CREATE FUNCTION public.search_product_shops(term_groups jsonb)
RETURNS TABLE(
    shop_id bigint,
    shop_name text,
    product_count bigint
)
LANGUAGE plpgsql
STABLE
AS $function$
DECLARE
    condition text := public.search_condition(term_groups);
BEGIN
    IF condition IS NULL THEN
        RETURN;
    END IF;

    RETURN QUERY EXECUTE
        'SELECT
            s.id,
            s.name,
            count(*)
        FROM public.shop_products sp
        JOIN public.shops s
            ON s.id = sp.shop_id
        WHERE ' || condition || '
        GROUP BY s.id, s.name
        ORDER BY s.name';
END;
$function$;

GRANT EXECUTE ON FUNCTION public.search_product_shops(jsonb)
    TO anon, authenticated, service_role;
