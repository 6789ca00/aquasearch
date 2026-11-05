-- ============================================
-- AquaSearch
-- 상품 카테고리
-- ============================================


-- 탐색용 카테고리 10개는 대시보드에서 넣어 두었고, 8번만 이름이 잘못 들어갔다
-- (1 생물 / 2 수조 / 3 사료 / 4 여과기 / 5 조명 / 6 바닥재 / 7 약품 / 8 청소 / 9 장식 / 10 기타)
UPDATE public.categories
SET name = '청소'
WHERE id = 8;


-- 상품 하나가 여러 카테고리에 속하므로 단일 category_id 대신 배열을 쓴다
-- (category_id 는 대시보드에서 추가했고 값이 들어간 적 없음)
ALTER TABLE public.shop_products
DROP COLUMN category_id;

-- 쇼핑몰 분류가 여러 카테고리에 걸치면 모두 들어간다 (예: 청소용품/약품 → {7,8})
ALTER TABLE public.shop_products
ADD COLUMN category_ids bigint[] NOT NULL DEFAULT '{}';

-- category_ids && '{1,3}' 같은 겹침 검색용
CREATE INDEX idx_shop_products_category_ids
    ON public.shop_products USING gin (category_ids);
