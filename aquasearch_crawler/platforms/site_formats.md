# 수족관 쇼핑몰 크롤러 형식 정리

2026-11-02 기준. 모음표 88곳의 크롤러 형식과 설정을 정리했습니다.

## 요약

| 구분 | 사이트 수 |
|---|---|
| Cafe24 공통 크롤러 | 49 |
| 고도몰 공통 크롤러 | 10 |
| 아임웹 공통 크롤러 | 5 |
| 메이크샵 공통 크롤러 | 4 |
| 영카트 공통 크롤러 | 2 |
| 두리안 크롤러 | 1 |
| 사이트 전용 크롤러 (기존) | 2 |
| 수집 안 함 | 18 |

## 플랫폼별 형식

| 플랫폼 | 크롤러 파일 | 목록 URL | 상품 URL (정규화) | 분류 키 |
|---|---|---|---|---|
| Cafe24 | `platforms/cafe24.py` | `/product/list.html?cate_no={cate_no}&page={n}` | `/product/detail.html?product_no={번호}` | `cate_no` |
| 고도몰5 | `platforms/godomall.py` | `/goods/goods_list.php?cateCd={code}&page={n}` | `/goods/goods_view.php?goodsNo={번호}` | `code` |
| 고도몰 구버전 | `platforms/godomall.py` (`legacy: True`) | `/shop/goods/goods_list.php?category={code}&page={n}` | `/shop/goods/goods_view.php?goodsno={번호}` | `code` |
| 아임웹 | `platforms/imweb.py` | `{path}/?page={n}` | `/shop_view/?idx={번호}` | `path` |
| 메이크샵 | `platforms/makeshop.py` | `/shop/shopbrand.html?type=X&xcode={code}&page={n}` | `/shop/shopdetail.html?branduid={번호}` | `code` |
| 영카트 | `platforms/youngcart.py` | `/shop/list.php?ca_id={code}&page={n}` | `/shop/item.php?it_id={번호}` | `code` |
| 두리안 | `platforms/durian.py` | `/?act=shop.goods_list&GC={code}&list_num=100&page={n}` | `/?act=shop.goods_view&CM={번호}` | `code` |

공통 동작 (`platforms/base.py`):
- 페이지를 1부터 넘기다가 새 상품이 나오지 않으면 멈춘다.
- 같은 상품이 여러 분류에 있어도 상품 번호로 한 번만 저장한다.
- 취소선 가격(정가)은 건너뛰고 판매가를 쓴다.
- 1억 원 이상 가격(가격문의 자리값)과 "전화문의"는 가격 없음(`None`)으로 둔다.
- 요청 간 0.5초 대기, 실패 시 3번 재시도.

사이트별 선택 설정:
- `encoding`: EUC-KR 사이트는 `"cp949"`
- `legacy`: 고도몰 구버전
- `name_selector` / `price_selector` / `sold_out_selector`: Cafe24 스킨이 특이할 때
- 분류에 `"param": "brandCd"`: 고도몰에서 브랜드 메뉴로 수집할 때

## 사이트별 형식

상품 수는 2026-11-02 테스트 크롤링(DB 저장 없음) 결과입니다. 기존 13곳은 이번에 다시 돌리지 않아 비워 두었습니다.

| 모음표 번호 | 이름 | key | shop_id | 형식 | URL | 분류 수 | 추가 설정 | 상품 수 (품절) | 비고 |
|---|---|---|---|---|---|---|---|---|---|
| 86 | 힐링아쿠아 | `healingaqua` | 1 | Cafe24 | https://healingaqua.co.kr | 3 | - | - | 기존 |
| 63 | A2BE | `a2be` | 2 | Cafe24 | https://a2be.net | 11 | - | - | 기존 |
| - | JD아쿠아 | `jdaqua` | 3 | 자체 크롤러 (Playwright) | - | - | - | - | 기존, `crawlers/jdaqua.py` |
| 55 | 아쿠아프로 | `aquapro` | 4 | Cafe24 | https://aquapro.kr | 11 | - | - | 기존 |
| 25 | 메디피쉬 | `medifish` | 5 | imweb (Playwright 전용 크롤러) | - | - | - | - | 기존, `crawlers/medifish.py` |
| 73 | 춘자네수족관 | `chunjane` | 6 | Cafe24 | https://chunjane.com | 4 | - | - | 기존 |
| 81 | 피셔맨브라더스 | `fishermanbt` | 7 | Cafe24 | https://fishermanbt.com | 2 | - | - | 기존 |
| 36 | 상아쿠아 | `sangaqua` | 8 | Cafe24 | https://sangaqua.co.kr | 1 | - | - | 기존 |
| - | 브라오아쿠아 | `braoaqua` | 9 | Cafe24 | https://teambrao.cafe24.com | 3 | - | - | 기존 |
| - | 아쿠아빌리지 | `aquavillage` | 10 | Cafe24 | https://aquavillage.co.kr | 1 | - | - | 기존 |
| 20 | 라라아쿠아 | `raraaqua` | 11 | Cafe24 | https://raraaqua.com | 1 | - | - | 기존 |
| 72 | 청담아쿠아 | `damaqua` | 12 | Cafe24 | https://damaqua.com | 1 | - | - | 기존 |
| 56 | 알파피쉬 | `alphafish` | 13 | Cafe24 | https://alphafish.co.kr | 4 | - | - | 기존 |
| 3 | 골드문아쿠아 | `goldmoonaqua` | 14 | Cafe24 | https://goldmoonaqua.com | 4 | `price_selector` | 298 (232) | 가격 위치가 달라 `price_selector` 지정 |
| 4 | 관상어프라자 | `cjfishtv` | 15 | Cafe24 | https://www.cjfishtv.co.kr | 15 | - | 1,486 (0) | 구형 스킨 (anchorBoxId 없음) |
| 10 | 달이네수족관 | `sideman111` | 16 | Cafe24 | https://www.sideman111.com | 10 | - | 445 (144) |  |
| 11 | 다팜아쿠아 | `dpaqua` | 17 | Cafe24 | https://dpaqua.com | 4 | - | 1,188 (208) |  |
| 15 | 더블루 | `blueaqua` | 18 | Cafe24 | https://www.blueaqua.co.kr | 2 | - | 71 (0) | 생물 상당수가 '매장 판매'라 가격 없음 |
| 18 | 드림아쿠아 | `dreamaqua` | 19 | Cafe24 | https://dreamaqua.kr | 12 | - | 152 (23) |  |
| 21 | 라이브아쿠아 | `liveaqua` | 20 | Cafe24 | https://www.liveaqua.kr | 8 | - | 194 (23) |  |
| 22 | 리프가든 | `reefgarden` | 21 | Cafe24 | https://reefgarden.kr | 7 | - | 319 (70) |  |
| 23 | 루아쿠아 | `rooaqua` | 22 | Cafe24 | https://www.rooaqua.com | 13 | - | 630 (225) |  |
| 24 | 매직아쿠아 | `magicaqua` | 23 | Cafe24 | https://magicaqua.kr | 16 | - | 6,233 (2,617) |  |
| 27 | 미미네아쿠아 | `mimineaqua` | 24 | Cafe24 | https://mimineaqua.co.kr | 5 | - | 4,663 (1,403) |  |
| 28 | 물길 | `mulgil` | 25 | Cafe24 | https://www.mulgil.co.kr | 13 | - | 681 (75) |  |
| 29 | 물롬 | `mulrom` | 26 | Cafe24 | https://mulrom.com | 30 | - | 1,369 (1,259) | 분류 API가 비어 있어 메뉴에서 분류를 직접 읽음 |
| 33 | 벽조의호수 | `walllake` | 27 | Cafe24 | https://walllake.net | 4 | - | 47 (0) |  |
| 34 | 비지떡 | `bizidduk` | 28 | Cafe24 | https://bizidduk.com | 8 | - | 1,668 (274) |  |
| 37 | 샘아쿠아 | `samaqua` | 29 | Cafe24 | https://samaqua.com | 13 | - | 4,153 (1,021) |  |
| 41 | 스누피아쿠아 | `snoopyaqua` | 30 | Cafe24 | https://snoopyaqua.co.kr | 5 | - | 69 (0) |  |
| 45 | 아마존피쉬앤플랜츠 | `amazonfish` | 31 | Cafe24 | https://amazonfish-plants.com | 4 | - | 247 (111) |  |
| 46 | 아이엠펫 | `ampet` | 32 | Cafe24 | https://www.ampet.co.kr | 17 | - | 2,350 (623) |  |
| 47 | 아쿠아가든 | `aquagarden` | 33 | Cafe24 | https://aquagardenshop.com | 13 | - | 466 (157) |  |
| 48 | 아쿠아디자인 | `designaqua` | 34 | Cafe24 | https://www.designaqua.co.kr | 9 | - | 428 (269) |  |
| 50 | AQUARI | `riaqua` | 35 | Cafe24 | https://riaqua.com | 4 | - | 262 (157) |  |
| 51 | 아쿠아리스모 | `aquarismo` | 36 | Cafe24 | https://aquarismo.co.kr | 1 | - | 8 (8) | 사이트에 상품이 8개뿐 |
| 52 | 아쿠아유쥬 | `aquauju` | 37 | Cafe24 | https://aquauju.com | 11 | - | 3,438 (991) |  |
| 44 | 신세계수족관 | `wpet` | 38 | 두리안 | https://www.wpet.co.kr | 23 | - | 634 (50) | 2026-11-05 아쿠아윌 대신 shop_id 38 사용 |
| 57 | 애니몰로 | `animallo` | 39 | Cafe24 | https://animallo.kr | 4 | `name_selector`, `price_selector` | 1,065 (798) | 구형 스킨, `name_selector`/`price_selector` 지정 |
| 58 | 어반아쿠아 | `gaonaqua` | 40 | Cafe24 | https://www.gaonaqua.com | 11 | - | 2,072 (638) |  |
| 65 | 오쿠아 | `oqua` | 41 | Cafe24 | https://oqua.co.kr | 4 | - | 2,078 (399) |  |
| 66 | 여울아쿠아 | `yeoulaqua` | 42 | Cafe24 | https://www.yeoulmok2021.com | 4 | - | 41 (41) | 수집 시점 전 상품 품절 |
| 67 | 웨이브아쿠아 | `waveaqua` | 43 | Cafe24 | https://waveaqua.co.kr | 3 | - | 352 (194) |  |
| 69 | 쇼구피월드 | `showguppyworld` | 44 | Cafe24 | https://www.showguppyworld.com | 4 | - | 55 (20) | 분류 API가 비어 있어 메뉴에서 분류를 직접 읽음 |
| 70 | 주니멀 | `zoonimal` | 45 | Cafe24 | https://zoonimal.co.kr | 2 | - | 1,825 (1,069) |  |
| 71 | 진천아쿠아 | `jincheonaqua` | 46 | Cafe24 | https://jincheonaqua.co.kr | 11 | - | 328 (48) |  |
| 74 | 킴스아쿠아 | `kimsaqua` | 47 | Cafe24 | https://www.kimsaqua.co.kr | 6 | - | 417 (375) |  |
| 77 | 토리아쿠아가구 | `toriaqua` | 48 | Cafe24 | https://www.toriaqua.com | 4 | - | 47 (0) |  |
| 80 | 피쉬갤러리 | `fishgallery` | 49 | Cafe24 | https://fishgallery.kr | 13 | - | 404 (188) |  |
| 82 | 하나아쿠아 | `hanaaqua` | 50 | Cafe24 | https://www.hanaaqua.com | 5 | - | 315 (22) |  |
| 85 | 해리아쿠아 | `haeriaqua` | 51 | Cafe24 | https://haeriaqua.com | 7 | - | 331 (219) |  |
| 88 | 화이트크레인 | `whitecrane` | 52 | Cafe24 | https://whitecrane.co.kr | 1 | - | 4 (0) | 사이트에 상품이 4개뿐 |
| 8 | 남국상사 | `namgoog` | 53 | 고도몰 구버전 | http://www.namgoog.co.kr | 11 | `legacy`, `encoding` | 853 (40) | 구버전 고도몰, EUC-KR |
| 9 | 네이처아쿠아시스템 | `natureaquasystem` | 54 | 고도몰 | https://www.natureaquasystem.com | 18 | - | 2,306 (698) |  |
| 16 | 동교동아쿠아 | `aquaself` | 55 | 고도몰 | https://www.aquaself.net | 10 | - | 230 (19) | 아크릴·배관 자재 위주 |
| 19 | 드림오션 | `jspet` | 56 | 고도몰 | http://jspet.com | 9 | - | 477 (93) | 분류 메뉴가 없어 브랜드(`brandCd`)로 수집 |
| 38 | 세진아쿠아리움 | `seijin` | 57 | 고도몰 | https://www.seijin.co.kr | 17 | - | 4,896 (755) |  |
| 40 | 수아쿠아 | `suaqua` | 58 | 고도몰 | https://www.suaqua.co.kr | 16 | - | 3,396 (885) |  |
| 49 | 아쿠아마켓 | `aquamarket` | 59 | 고도몰 | https://www.aquamarket.co.kr | 13 | - | 4,038 (1,572) |  |
| 76 | 테마리움수족관 | `themarium` | 60 | 고도몰 | https://www.themarium.co.kr | 12 | - | 269 (216) |  |
| 78 | 플로라랜드 | `floraland` | 61 | 고도몰 | https://floraland.kr | 11 | - | 261 (10) |  |
| 79 | 피알피쉬 | `prfish` | 62 | 고도몰 구버전 | https://www.prfish.com | 14 | `legacy`, `encoding` | 3,964 (1,370) | 구버전 고도몰, EUC-KR |
| 2 | 고기야놀자 | `appsweb` | 63 | 아임웹 | https://fish.appsweb.kr | 95 | - | 318 (0) | 도매몰 메뉴 제외, 목록에 품절 표시 없음 |
| 6 | 구피팜 | `guppyfarm` | 64 | 아임웹 | https://www.guppyfarm.co.kr | 3 | - | 19 (0) |  |
| 14 | 딩동수족관 | `dingdongaqua` | 65 | 아임웹 | https://dingdongaqua.co.kr | 4 | - | 18 (0) |  |
| 39 | 수배상사 | `subae` | 66 | 아임웹 | https://www.subae.co.kr | 56 | - | 2,195 (0) | 거북이 용품 제외, 목록에 품절 표시 없음 |
| 42 | 수토리아쿠아 | `sutoryaqua` | 67 | 아임웹 | https://sutoryaqua.com | 2 | - | 132 (98) |  |
| 1 | 가성아쿠아홈펫 | `gaseongaqua` | 68 | 메이크샵 | http://www.gaseongaqua.co.kr | 19 | - | 2,964 (0) | 목록에 품절 표시 없음 |
| 7 | 그린피쉬 | `greenfish` | 69 | 메이크샵 | http://www.greenfish.co.kr | 13 | - | 4,802 (0) | 목록에 품절 표시 없음 |
| 17 | 동물나라수족관 | `animalls` | 70 | 메이크샵 | http://www.animalls.co.kr | 23 | `encoding` | 3,275 (0) | EUC-KR, 가격 없는 상품 622개 (확인 필요), 목록에 품절 표시 없음 |
| 54 | 아쿠아펫 | `aquapet` | 71 | 메이크샵 | http://www.aquapet.co.kr | 10 | `encoding` | 2,949 (1,229) | EUC-KR |
| 43 | 신비수족관 | `sinbiaqua` | 72 | 영카트 | https://www.sinbiaqua.co.kr | 21 | - | 3,342 (791) | '전화문의' 상품은 가격 없음 |
| 59 | 에스아쿠아 | `saqua` | 73 | 영카트 | https://www.saqua.kr | 7 | - | 373 (47) | 상세 경로 `/sub/product_detail.php`, 가격문의 자리값(1111111111)은 가격 없음 처리 |

## 수집하지 않는 사이트 (17곳)

| 모음표 번호 | 이름 | 플랫폼 | 이유 |
|---|---|---|---|
| 5 | 구미고고아쿠아 | - | 접속 불가 |
| 84 | 한국구피 | - | 접속 불가 |
| 64 | 이슬아쿠아 | 고도몰 | 고도몰 오류 페이지만 나옴 (운영 중단 추정) |
| 75 | 트로피쉬넷 | 메이크샵 | 홈페이지가 게시판으로만 이동 |
| 83 | 하비월드 | 메이크샵 | 임시휴업 안내 페이지 |
| 30 | 모비딕 | Cafe24 | 도매 회원에게만 가격 공개 |
| 35 | 삼호몰 | Cafe24 | 도매 회원에게만 가격 공개 |
| 62 | SG상사 | WordPress | 쇼핑몰이 아니라 도매 카탈로그 사이트 |
| 60 | SNR본점 | 아임웹 (신형) | 상품을 브라우저에서 그려서 Playwright 필요 |
| 12 | 대영아쿠아 | 자체 제작 (Vue) | 전용 크롤러 필요 |
| 13 | 디스커스코리아 | 자체 제작 | 전용 크롤러 필요 |
| 26 | 명성수족관 | 자체 제작 (ASP.NET 프레임셋) | 전용 크롤러 필요 |
| 31 | 몬스터하우스 | 자체 제작 (`/category/N`, `/products/N`) | 전용 크롤러 필요 |
| 32 | 바다천국수족관 | 자체 제작 (bemarket) | 전용 크롤러 필요 |
| 53 | 아쿠아윌 | Cafe24 | 2026-11-05 수집 대상에서 제외, shop_id 38 은 신세계수족관이 사용 |
| 61 | 펫피쉬 | 자체 제작 (PHP) | 전용 크롤러 필요 |
| 68 | 싸다군 | 식스샵 | 전용 크롤러 필요 |
| 87 | 헬로아쿠아 | 미확인 | 전용 크롤러 필요 |

## 모음표 분류 정정

| 모음표 번호 | 이름 | 기존 표기 | 실제 |
|---|---|---|---|
| 59 | 에스아쿠아 | Cafe24 | 영카트 |
| 62 | SG상사 | Cafe24 | WordPress 도매 카탈로그 |
| 31 | 몬스터하우스 | youngcart | 자체 제작 |
| 32 | 바다천국수족관 | youngcart계열 | 자체 제작 (bemarket) |

## 카테고리 선택 기준

- 포함: 생물, 수초, 사료, 수조, 여과기, 조명 등 수족관 상품 분류
- 제외: 신상품, 할인·이벤트, BEST, 기획전, 결제창·쿠폰, 도매, 브랜드별 분류, 중고·리퍼, 수족관과 관련 없는 분류(소동물, 파충류, 곤충, 원예, 굿즈 등)
