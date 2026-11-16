-- ============================================
-- AquaSearch
-- 검색 어댑터 (lib/search/adapter.ts 가 쓰는 것들)
-- ============================================


CREATE EXTENSION IF NOT EXISTS pg_trgm;


-- ============================================
-- 1. 정규화한 상품명
-- ============================================

-- 소문자로 바꾸고 한글/영문/숫자만 남긴다 (lib/search/normalize.ts 의 normalize 와 같은 규칙)
-- 생성 열이라 크롤러가 upsert 하면 자동으로 채워진다
ALTER TABLE public.shop_products
ADD COLUMN name_norm text
GENERATED ALWAYS AS (regexp_replace(lower(name), '[^0-9a-z가-힣]', '', 'g')) STORED;

-- name_norm LIKE '%카디널%' 같은 부분 일치 검색용
CREATE INDEX idx_shop_products_name_norm_trgm
    ON public.shop_products USING gin (name_norm gin_trgm_ops);


-- ============================================
-- 2. 단어 목록
-- 상품명에 실제로 나오는 단어 (사전에 없는 검색어의 오타 보정용)
-- ============================================

CREATE MATERIALIZED VIEW public.product_tokens AS
SELECT
    token,
    count(DISTINCT sp.shop_id) AS shops
FROM public.shop_products sp,
     regexp_split_to_table(lower(sp.name), '[^0-9a-z가-힣]+') AS token
WHERE length(token) >= 2
GROUP BY token;

-- 쇼핑몰 2곳 이상에서 쓰는 단어만 배열 하나로 내려준다 (행 수 제한을 피하려고)
CREATE FUNCTION public.search_vocabulary()
RETURNS text[]
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = public
AS $function$
  SELECT coalesce(array_agg(token), '{}')
  FROM product_tokens
  WHERE shops >= 2;
$function$;

GRANT EXECUTE ON FUNCTION public.search_vocabulary()
    TO anon, authenticated, service_role;


-- ============================================
-- 3. 상품 검색
-- ============================================

-- term_groups 예: [["카디널테트라","카디널","카디날"],["알비노"]]
-- 묶음 안의 단어는 하나만 들어 있으면 되고 (OR), 묶음은 모두 만족해야 한다 (AND)
-- 단어는 이미 정규화되어 있어야 한다
-- 조건을 문자열로 만들어 실행하는 이유: 배열을 상수로 넣어야 trgm 인덱스를 쓴다
CREATE FUNCTION public.search_products(term_groups jsonb)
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
LANGUAGE plpgsql
STABLE
AS $function$
DECLARE
    conditions text := '';
    term_group jsonb;
    patterns text[];
BEGIN
    FOR term_group IN SELECT jsonb_array_elements(term_groups) LOOP
        SELECT array_agg('%' || term || '%')
        INTO patterns
        FROM jsonb_array_elements_text(term_group) AS term
        WHERE term <> '';

        IF patterns IS NOT NULL THEN
            conditions := conditions
                || format(' AND sp.name_norm LIKE ANY (%L::text[])', patterns);
        END IF;
    END LOOP;

    -- 검색할 단어가 하나도 없으면 전체가 나오지 않게 빈 결과
    IF conditions = '' THEN
        RETURN;
    END IF;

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
            sp.category_ids
        FROM public.shop_products sp
        LEFT JOIN public.shops s
            ON s.id = sp.shop_id
        WHERE true' || conditions;
END;
$function$;

GRANT EXECUTE ON FUNCTION public.search_products(jsonb)
    TO anon, authenticated, service_role;


-- ============================================
-- 4. 크롤러가 끝날 때 부르는 함수 (service_role 전용)
-- ============================================

-- days 일 넘게 수집되지 않은 상품을 지운다
-- skip_shop_ids: 이번 실행에서 수집에 실패한 쇼핑몰은 지우지 않는다
CREATE FUNCTION public.delete_stale_products(
    days integer,
    skip_shop_ids bigint[] DEFAULT '{}'
)
RETURNS bigint
LANGUAGE sql
AS $function$
  WITH deleted AS (
    DELETE FROM public.shop_products
    WHERE last_crawled_at < now() - make_interval(days => days)
      AND NOT (shop_id = ANY (skip_shop_ids))
    RETURNING 1
  )
  SELECT count(*) FROM deleted;
$function$;

-- materialized view 는 소유자만 새로 고칠 수 있어서 SECURITY DEFINER
CREATE FUNCTION public.refresh_product_tokens()
RETURNS void
LANGUAGE sql
SECURITY DEFINER
SET search_path = public
AS $function$
  REFRESH MATERIALIZED VIEW product_tokens;
$function$;

-- 함수는 기본으로 누구나 실행할 수 있으므로 anon 이 호출하지 못하게 막는다
REVOKE EXECUTE ON FUNCTION public.delete_stale_products(integer, bigint[])
    FROM PUBLIC, anon, authenticated;
REVOKE EXECUTE ON FUNCTION public.refresh_product_tokens()
    FROM PUBLIC, anon, authenticated;

GRANT EXECUTE ON FUNCTION public.delete_stale_products(integer, bigint[])
    TO service_role;
GRANT EXECUTE ON FUNCTION public.refresh_product_tokens()
    TO service_role;
