-- 라이브아쿠아(shop_id 20) 도메인 이전: www.liveaqua.kr → haedongguppy.cafe24.com
--
-- 상품 번호와 이미지 경로는 그대로라 주소의 도메인만 바꾼다.
-- 크롤링 전에 적용하면 기존 행이 새 주소로 이어져서
--   - 같은 상품이 옛 주소/새 주소 두 행으로 나뉘지 않고
--   - search_item_id 지정이 유지된다.
-- (적용하지 않으면 옛 주소 행은 7일 뒤 delete_stale_products 로 지워진다)

BEGIN;

UPDATE shop_products
SET
    product_url = replace(product_url, 'https://www.liveaqua.kr/', 'https://haedongguppy.cafe24.com/'),
    image_url   = replace(image_url,   'https://www.liveaqua.kr/', 'https://haedongguppy.cafe24.com/')
WHERE shop_id = 20
  AND product_url LIKE 'https://www.liveaqua.kr/%';

-- 확인: 옛 도메인이 남아 있지 않아야 한다 (0 / 0)
SELECT
    count(*) FILTER (WHERE product_url LIKE '%liveaqua.kr%') AS old_product_urls,
    count(*) FILTER (WHERE image_url   LIKE '%liveaqua.kr%') AS old_image_urls
FROM shop_products
WHERE shop_id = 20;

COMMIT;
