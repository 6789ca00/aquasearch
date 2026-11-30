-- ============================================
-- AquaSearch: 새 쇼핑몰 60곳 추가 (shop_id 14 ~ 73)
-- id 는 aquasearch_crawler/sites.py 의 shop_id 와 같아야 한다.
-- Supabase SQL Editor 에서 1 → 4 순서로 실행.
-- ============================================


-- 1. 사전 확인: 아래 결과가 0행이어야 한다
--    (같은 id 나 같은 url 이 이미 있으면 그 행은 2번에서 건너뛰어지니 먼저 확인)
select id, name, url
from shops
where id between 14 and 73
   or url in (
    'https://goldmoonaqua.com',
    'https://www.cjfishtv.co.kr',
    'https://www.sideman111.com',
    'https://dpaqua.com',
    'https://www.blueaqua.co.kr',
    'https://dreamaqua.kr',
    'https://www.liveaqua.kr',
    'https://reefgarden.kr',
    'https://www.rooaqua.com',
    'https://magicaqua.kr',
    'https://mimineaqua.co.kr',
    'https://www.mulgil.co.kr',
    'https://mulrom.com',
    'https://walllake.net',
    'https://bizidduk.com',
    'https://samaqua.com',
    'https://snoopyaqua.co.kr',
    'https://amazonfish-plants.com',
    'https://www.ampet.co.kr',
    'https://aquagardenshop.com',
    'https://www.designaqua.co.kr',
    'https://riaqua.com',
    'https://aquarismo.co.kr',
    'https://aquauju.com',
    'https://www.wpet.co.kr',
    'https://animallo.kr',
    'https://www.gaonaqua.com',
    'https://oqua.co.kr',
    'https://www.yeoulmok2021.com',
    'https://waveaqua.co.kr',
    'https://www.showguppyworld.com',
    'https://zoonimal.co.kr',
    'https://jincheonaqua.co.kr',
    'https://www.kimsaqua.co.kr',
    'https://www.toriaqua.com',
    'https://fishgallery.kr',
    'https://www.hanaaqua.com',
    'https://haeriaqua.com',
    'https://whitecrane.co.kr',
    'http://www.namgoog.co.kr',
    'https://www.natureaquasystem.com',
    'https://www.aquaself.net',
    'http://jspet.com',
    'https://www.seijin.co.kr',
    'https://www.suaqua.co.kr',
    'https://www.aquamarket.co.kr',
    'https://www.themarium.co.kr',
    'https://floraland.kr',
    'https://www.prfish.com',
    'https://fish.appsweb.kr',
    'https://www.guppyfarm.co.kr',
    'https://dingdongaqua.co.kr',
    'https://www.subae.co.kr',
    'https://sutoryaqua.com',
    'http://www.gaseongaqua.co.kr',
    'http://www.greenfish.co.kr',
    'http://www.animalls.co.kr',
    'http://www.aquapet.co.kr',
    'https://www.sinbiaqua.co.kr',
    'https://www.saqua.kr'
   );


-- 2. 추가
insert into shops (id, name, url) values
    (14, '골드문아쿠아', 'https://goldmoonaqua.com'),  -- GoldmoonAqua (cafe24)
    (15, '관상어프라자', 'https://www.cjfishtv.co.kr'),  -- Gwansangeo Plaza (cafe24)
    (16, '달이네수족관', 'https://www.sideman111.com'),  -- Dalines Aquarium (cafe24)
    (17, '다팜아쿠아', 'https://dpaqua.com'),  -- DpAqua (cafe24)
    (18, '더블루', 'https://www.blueaqua.co.kr'),  -- The Blue (cafe24)
    (19, '드림아쿠아', 'https://dreamaqua.kr'),  -- DreamAqua (cafe24)
    (20, '라이브아쿠아', 'https://www.liveaqua.kr'),  -- LiveAqua (cafe24)
    (21, '리프가든', 'https://reefgarden.kr'),  -- ReefGarden (cafe24)
    (22, '루아쿠아', 'https://www.rooaqua.com'),  -- RooAqua (cafe24)
    (23, '매직아쿠아', 'https://magicaqua.kr'),  -- MagicAqua (cafe24)
    (24, '미미네아쿠아', 'https://mimineaqua.co.kr'),  -- MimineAqua (cafe24)
    (25, '물길', 'https://www.mulgil.co.kr'),  -- Mulgil (cafe24)
    (26, '물롬', 'https://mulrom.com'),  -- Mulrom (cafe24)
    (27, '벽조의호수', 'https://walllake.net'),  -- Walllake (cafe24)
    (28, '비지떡', 'https://bizidduk.com'),  -- Bizidduk (cafe24)
    (29, '샘아쿠아', 'https://samaqua.com'),  -- SamAqua (cafe24)
    (30, '스누피아쿠아', 'https://snoopyaqua.co.kr'),  -- SnoopyAqua (cafe24)
    (31, '아마존피쉬앤플랜츠', 'https://amazonfish-plants.com'),  -- Amazon Fish & Plants (cafe24)
    (32, '아이엠펫', 'https://www.ampet.co.kr'),  -- IamPet (cafe24)
    (33, '아쿠아가든', 'https://aquagardenshop.com'),  -- AquaGarden (cafe24)
    (34, '아쿠아디자인', 'https://www.designaqua.co.kr'),  -- AquaDesign (cafe24)
    (35, 'AQUARI', 'https://riaqua.com'),  -- AQUARI (cafe24)
    (36, '아쿠아리스모', 'https://aquarismo.co.kr'),  -- Aquarismo (cafe24)
    (37, '아쿠아유쥬', 'https://aquauju.com'),  -- AquaUju (cafe24)
    (38, '신세계수족관', 'https://www.wpet.co.kr'),  -- Shinsegae Aquarium (durian), 2026-11-05 아쿠아윌 대체
    (39, '애니몰로', 'https://animallo.kr'),  -- Animallo (cafe24)
    (40, '어반아쿠아', 'https://www.gaonaqua.com'),  -- UrbanAqua (cafe24)
    (41, '오쿠아', 'https://oqua.co.kr'),  -- Oqua (cafe24)
    (42, '여울아쿠아', 'https://www.yeoulmok2021.com'),  -- YeoulAqua (cafe24)
    (43, '웨이브아쿠아', 'https://waveaqua.co.kr'),  -- WaveAqua (cafe24)
    (44, '쇼구피월드', 'https://www.showguppyworld.com'),  -- ShowGuppyWorld (cafe24)
    (45, '주니멀', 'https://zoonimal.co.kr'),  -- Zoonimal (cafe24)
    (46, '진천아쿠아', 'https://jincheonaqua.co.kr'),  -- JincheonAqua (cafe24)
    (47, '킴스아쿠아', 'https://www.kimsaqua.co.kr'),  -- KimsAqua (cafe24)
    (48, '토리아쿠아가구', 'https://www.toriaqua.com'),  -- ToriAqua (cafe24)
    (49, '피쉬갤러리', 'https://fishgallery.kr'),  -- FishGallery (cafe24)
    (50, '하나아쿠아', 'https://www.hanaaqua.com'),  -- HanaAqua (cafe24)
    (51, '해리아쿠아', 'https://haeriaqua.com'),  -- HaeriAqua (cafe24)
    (52, '화이트크레인', 'https://whitecrane.co.kr'),  -- WhiteCrane (cafe24)
    (53, '남국상사', 'http://www.namgoog.co.kr'),  -- Namgook (godomall)
    (54, '네이처아쿠아시스템', 'https://www.natureaquasystem.com'),  -- Nature Aqua System (godomall)
    (55, '동교동아쿠아', 'https://www.aquaself.net'),  -- Donggyodong Aqua (godomall)
    (56, '드림오션', 'http://jspet.com'),  -- DreamOcean (godomall)
    (57, '세진아쿠아리움', 'https://www.seijin.co.kr'),  -- Seijin Aquarium (godomall)
    (58, '수아쿠아', 'https://www.suaqua.co.kr'),  -- SuAqua (godomall)
    (59, '아쿠아마켓', 'https://www.aquamarket.co.kr'),  -- AquaMarket (godomall)
    (60, '테마리움수족관', 'https://www.themarium.co.kr'),  -- Themarium (godomall)
    (61, '플로라랜드', 'https://floraland.kr'),  -- FloraLand (godomall)
    (62, '피알피쉬', 'https://www.prfish.com'),  -- PR Fish (godomall)
    (63, '고기야놀자', 'https://fish.appsweb.kr'),  -- Gogiya Nolja (imweb)
    (64, '구피팜', 'https://www.guppyfarm.co.kr'),  -- GuppyFarm (imweb)
    (65, '딩동수족관', 'https://dingdongaqua.co.kr'),  -- Dingdong Aquarium (imweb)
    (66, '수배상사', 'https://www.subae.co.kr'),  -- Subae (imweb)
    (67, '수토리아쿠아', 'https://sutoryaqua.com'),  -- SutoryAqua (imweb)
    (68, '가성아쿠아홈펫', 'http://www.gaseongaqua.co.kr'),  -- Gaseong Aqua Homepet (makeshop)
    (69, '그린피쉬', 'http://www.greenfish.co.kr'),  -- GreenFish (makeshop)
    (70, '동물나라수족관', 'http://www.animalls.co.kr'),  -- Animal Nara Aquarium (makeshop)
    (71, '아쿠아펫', 'http://www.aquapet.co.kr'),  -- AquaPet (makeshop)
    (72, '신비수족관', 'https://www.sinbiaqua.co.kr'),  -- Sinbi Aquarium (youngcart)
    (73, '에스아쿠아', 'https://www.saqua.kr')  -- S Aqua (youngcart)
on conflict do nothing;


-- 3. id 시퀀스 맞추기
--    id 를 직접 넣었기 때문에, 나중에 id 없이 insert 할 때 1번부터 다시 쓰려다
--    충돌하지 않도록 시퀀스를 현재 최댓값으로 옮긴다.
select setval(
    pg_get_serial_sequence('shops', 'id'),
    (select max(id) from shops)
);


-- 4. 결과 확인: 60 이 나와야 한다
select count(*) from shops where id between 14 and 73;
