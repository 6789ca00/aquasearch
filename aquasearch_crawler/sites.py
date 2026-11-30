"""
쇼핑몰 설정

platform 별 공통 크롤러가 이 설정만 보고 수집한다.
Cafe24 카테고리 번호는 아래 명령으로 확인:
    python -m tools.cafe24_categories <사이트 주소>

플랫폼별 categories 키:
    cafe24    {"name", "cate_no"}
    godomall  {"name", "code"}  (+ "param": "brandCd" 로 브랜드 목록)
    imweb     {"name", "path"}
    makeshop  {"name", "code"}  (xcode)
    youngcart {"name", "code"}  (ca_id)
    durian    {"name", "code"}  (GC, 상위 분류만)
    monsterhouse {"name", "code"}  (상세 페이지의 category_code)

사이트별 선택 항목:
    cafe24    name_selector / price_selector
    godomall  legacy (구버전 /shop/goods 경로)
    공통      encoding (EUC-KR 사이트는 "cp949")
              sold_out_selector (품절 표시를 찾을 CSS 선택자. cafe24·고도몰·메이크샵·영카트)
              https_images (이미지 주소만 https 로 바꿔 저장)

카테고리를 고를 때 제외하는 것:
    신상품 / 할인·이벤트 / 도매 / 배송·결제 / 다른 기준으로 같은 상품을 다시 묶은 분류
    (같은 상품은 product_no 로 중복 제거되지만 요청만 늘어난다)

카테고리마다 "category" 에 AquaSearch 분류(categories 테이블 이름)를 배열로 적는다.
여러 분류가 섞인 곳은 이름에 나온 분류를 모두 적고 (예: "청소용품/약품" → ["약품", "청소"]),
그 분류의 상품은 배열의 모든 분류에 속한다:
    생물    관상어, 새우·가재·달팽이, 산호, 수초·이끼 (살아 있는 것 전부)
    수조    어항, 축양장, 받침대, 뚜껑, 어항 부속
    사료    사료, 먹이 (급여기는 기타)
    여과기  여과기, 여과재, 수중모터·펌프, 에어·기포기, 스키머, 배관·호스
    조명    조명, 등커버, 전기용품
    바닥재  소일, 모래, 자갈
    약품    수질개선제, 치료제, 박테리아, 비료, 영양제, 수질 테스트, 해수염
    청소    청소용품, 물갈이 도구
    장식    유목, 수석, 장식품, 은신처, 인조수초
    기타    히터·냉각, 온도계, 뜰채, CO2, 부화통, 급여기, 정수기, 도서
            수족관용품, 해수용품, 브랜드별, 세트처럼 전부 섞인 곳도 일단 기타
"""

SITES = {

    # ========================================================
    # Cafe24
    # ========================================================

    "alphafish": {
        "name": "AlphaFish",
        "shop_id": 13,
        "platform": "cafe24",
        "base_url": "https://alphafish.co.kr",
        "categories": [
            {"name": "열대어", "cate_no": 82, "category": ["생물"]},
            {"name": "새우/가재", "cate_no": 43, "category": ["생물"]},
            {"name": "해수어", "cate_no": 115, "category": ["생물"]},
            {"name": "달팽이/양서류/파충류", "cate_no": 54, "category": ["생물"]},
        ],
    },

    "damaqua": {
        "name": "CheongdamAqua",
        "shop_id": 12,
        "platform": "cafe24",
        "base_url": "https://damaqua.com",
        "categories": [
            {"name": "열대어", "cate_no": 109, "category": ["생물"]},
        ],
    },

    "raraaqua": {
        "name": "RaraAqua",
        "shop_id": 11,
        "platform": "cafe24",
        "base_url": "https://raraaqua.com",
        "categories": [
            {"name": "생물", "cate_no": 575, "category": ["생물"]},
        ],
    },

    "aquavillage": {
        "name": "AquaVillage",
        "shop_id": 10,
        "platform": "cafe24",
        "base_url": "https://aquavillage.co.kr",
        "categories": [
            {"name": "매장생물", "cate_no": 23, "category": ["생물"]},
        ],
    },

    "braoaqua": {
        "name": "BraoAqua",
        "shop_id": 9,
        "platform": "cafe24",
        "base_url": "https://teambrao.cafe24.com",
        "categories": [
            {"name": "생물", "cate_no": 43, "category": ["생물"]},
            {"name": "야생베타", "cate_no": 44, "category": ["생물"]},
            {"name": "디스커스", "cate_no": 45, "category": ["생물"]},
        ],
    },

    "sangaqua": {
        "name": "SangAqua",
        "shop_id": 8,
        "platform": "cafe24",
        "base_url": "https://sangaqua.co.kr",
        "categories": [
            {"name": "생물", "cate_no": 24, "category": ["생물"]},
        ],
    },

    "fishermanbt": {
        "name": "FishermanBrothers",
        "shop_id": 7,
        "platform": "cafe24",
        "base_url": "https://fishermanbt.com",
        "categories": [
            {"name": "열대어", "cate_no": 42, "category": ["생물"]},
            {"name": "이끼청소열대어", "cate_no": 301, "category": ["생물"]},
        ],
    },

    "chunjane": {
        "name": "Chunjane",
        "shop_id": 6,
        "platform": "cafe24",
        "base_url": "https://chunjane.com",
        "categories": [
            {"name": "열대어", "cate_no": 432, "category": ["생물"]},
            {"name": "구피", "cate_no": 279, "category": ["생물"]},
            {"name": "기타", "cate_no": 286, "category": ["생물"]},
            {"name": "새우", "cate_no": 116, "category": ["생물"]},
        ],
    },

    "aquapro": {
        "name": "Aqua Pro",
        "shop_id": 4,
        "platform": "cafe24",
        "base_url": "https://aquapro.kr",
        "categories": [
            {"name": "생물&수초", "cate_no": 892, "category": ["생물"]},
            {"name": "수조/다이", "cate_no": 582, "category": ["수조"]},
            {"name": "먹이", "cate_no": 600, "category": ["사료"]},
            {"name": "여과기/수중모터/여과재", "cate_no": 689, "category": ["여과기"]},
            {"name": "브로와/기포기/이탄/수초용품", "cate_no": 1001, "category": ["여과기", "약품", "기타"]},
            {"name": "조명", "cate_no": 371, "category": ["조명"]},
            {"name": "장식용품", "cate_no": 971, "category": ["장식"]},
            {"name": "완화제", "cate_no": 599, "category": ["약품"]},
            {"name": "청소용품", "cate_no": 970, "category": ["청소"]},
            {"name": "히터/냉각기", "cate_no": 1000, "category": ["기타"]},
            {"name": "기타 용품", "cate_no": 1039, "category": ["기타"]},
        ],
    },

    "a2be": {
        "name": "A2BE",
        "shop_id": 2,
        "platform": "cafe24",
        "base_url": "https://a2be.net",
        "categories": [
            {"name": "열대어", "cate_no": 748, "category": ["생물"]},
            {"name": "열대어먹이", "cate_no": 766, "category": ["사료"]},
            {"name": "수초", "cate_no": 895, "category": ["생물"]},
            {"name": "어항/어항받침", "cate_no": 782, "category": ["수조"]},
            {"name": "여과기/산소기/펌프", "cate_no": 786, "category": ["여과기"]},
            {"name": "치료/수질관련", "cate_no": 845, "category": ["약품"]},
            {"name": "조명/등커버", "cate_no": 851, "category": ["조명"]},
            {"name": "유목/수석", "cate_no": 883, "category": ["장식"]},
            {"name": "바닥재", "cate_no": 891, "category": ["바닥재"]},
            {"name": "청소/기타/히터", "cate_no": 859, "category": ["청소", "기타"]},
            {"name": "장식품", "cate_no": 878, "category": ["장식"]},
        ],
    },

    "healingaqua": {
        "name": "Healing Aqua",
        "shop_id": 1,
        "platform": "cafe24",
        "base_url": "https://healingaqua.co.kr",
        "categories": [
            {"name": "열대어", "cate_no": 238, "category": ["생물"]},
            {"name": "힐링브리딩", "cate_no": 287, "category": ["생물"]},
            {"name": "수족관용품", "cate_no": 814, "category": ["기타"]},
        ],
    },

    # ========================================================
    # Cafe24 (2026-11 추가)
    # ========================================================

    "goldmoonaqua": {
        "name": "GoldmoonAqua",  # 골드문아쿠아
        "shop_id": 14,
        "platform": "cafe24",
        "base_url": "https://goldmoonaqua.com",
        "price_selector": "ul.name li.right",
        "categories": [
            {"name": "관상어", "cate_no": 69, "category": ["생물"]},
            {"name": "수초", "cate_no": 51, "category": ["생물"]},
            {"name": "수조 (어항)", "cate_no": 42, "category": ["수조"]},
            {"name": "수족관 용품", "cate_no": 97, "category": ["기타"]},
        ],
    },

    "cjfishtv": {
        "name": "Gwansangeo Plaza",  # 관상어프라자
        "shop_id": 15,
        "platform": "cafe24",
        "base_url": "https://www.cjfishtv.co.kr",
        "categories": [
            {"name": "어항/수족관/받침대", "cate_no": 102, "category": ["수조"]},
            {"name": "열대어/생물", "cate_no": 117, "category": ["생물"]},
            {"name": "수초/수초관련용품", "cate_no": 108, "category": ["생물", "약품", "기타"]},
            {"name": "기포/산소용품", "cate_no": 103, "category": ["여과기"]},
            {"name": "사료/사료관련용품", "cate_no": 104, "category": ["사료"]},
            {"name": "수질개선제", "cate_no": 105, "category": ["약품"]},
            {"name": "여과기/여과관련용품", "cate_no": 106, "category": ["여과기"]},
            {"name": "수중펌프/호스/분수용품", "cate_no": 107, "category": ["여과기"]},
            {"name": "수조청소/수조관리용품", "cate_no": 223, "category": ["청소"]},
            {"name": "히터/수온관련용품", "cate_no": 109, "category": ["기타"]},
            {"name": "수족관바닥재", "cate_no": 111, "category": ["바닥재"]},
            {"name": "인조수초/수조장식품", "cate_no": 112, "category": ["장식"]},
            {"name": "치어/베타관련용품", "cate_no": 113, "category": ["기타"]},
            {"name": "조명/전기관련용품", "cate_no": 209, "category": ["조명"]},
            {"name": "수족관기타용품", "cate_no": 331, "category": ["기타"]},
        ],
    },

    "sideman111": {
        "name": "Dalines Aquarium",  # 달이네수족관
        "shop_id": 16,
        "platform": "cafe24",
        "base_url": "https://www.sideman111.com",
        "categories": [
            {"name": "고정구피", "cate_no": 24, "category": ["생물"]},
            {"name": "열대어", "cate_no": 25, "category": ["생물"]},
            {"name": "새우", "cate_no": 26, "category": ["생물"]},
            {"name": "용품", "cate_no": 43, "category": ["기타"]},
            {"name": "유목", "cate_no": 44, "category": ["장식"]},
            {"name": "산호석/돌(Stone)", "cate_no": 68, "category": ["장식"]},
            {"name": "크리스탈", "cate_no": 69, "category": ["장식"]},
            {"name": "아게이트스톤(마노)", "cate_no": 70, "category": ["장식"]},
            {"name": "초보자용 수초", "cate_no": 72, "category": ["생물"]},
            {"name": "포트 수초/활착 유목", "cate_no": 73, "category": ["생물"]},
        ],
    },

    "dpaqua": {
        "name": "DpAqua",  # 다팜아쿠아
        "shop_id": 17,
        "platform": "cafe24",
        "base_url": "https://dpaqua.com",
        "categories": [
            {"name": "수족관 용품", "cate_no": 218, "category": ["기타"]},
            {"name": "BMP 상면 여과기", "cate_no": 341, "category": ["여과기"]},
            {"name": "BMP 축양장", "cate_no": 340, "category": ["수조"]},
            {"name": "BMP 프라베 수조", "cate_no": 406, "category": ["수조"]},
        ],
    },

    "blueaqua": {
        "name": "The Blue",  # 더블루
        "shop_id": 18,
        "platform": "cafe24",
        "base_url": "https://www.blueaqua.co.kr",
        "categories": [
            {"name": "살아있는 생물", "cate_no": 12, "category": ["생물"]},
            {"name": "열대어 사육용품", "cate_no": 7, "category": ["기타"]},
        ],
    },

    "dreamaqua": {
        "name": "DreamAqua",  # 드림아쿠아
        "shop_id": 19,
        "platform": "cafe24",
        "base_url": "https://dreamaqua.kr",
        "categories": [
            {"name": "자체상품", "cate_no": 25, "category": ["기타"]},
            {"name": "애완크랩", "cate_no": 69, "category": ["생물"]},
            {"name": "슬라웨시 새우", "cate_no": 72, "category": ["생물"]},
            {"name": "애완새우", "cate_no": 70, "category": ["생물"]},
            {"name": "갑각류 사료&용품", "cate_no": 73, "category": ["사료", "기타"]},
            {"name": "수조장식용품", "cate_no": 74, "category": ["장식"]},
            {"name": "애완가재&민물조개", "cate_no": 27, "category": ["생물"]},
            {"name": "히터", "cate_no": 44, "category": ["기타"]},
            {"name": "여과기/여과재", "cate_no": 43, "category": ["여과기"]},
            {"name": "바닥재", "cate_no": 45, "category": ["바닥재"]},
            {"name": "수질관련제", "cate_no": 46, "category": ["약품"]},
            {"name": "에어용품/수중모터", "cate_no": 47, "category": ["여과기"]},
        ],
    },

    "liveaqua": {
        "name": "LiveAqua",  # 라이브아쿠아
        "shop_id": 20,
        "platform": "cafe24",
        # 2026-11 www.liveaqua.kr 에서 옮겨감 (상품 번호·분류 번호는 그대로)
        "base_url": "https://haedongguppy.cafe24.com",
        # 카드결제창(106) / BEST(108) 제외
        "categories": [
            {"name": "생물", "cate_no": 24, "category": ["생물"]},
            {"name": "수초", "cate_no": 102, "category": ["생물"]},
            {"name": "어항", "cate_no": 25, "category": ["수조"]},
            {"name": "사료", "cate_no": 26, "category": ["사료"]},
            {"name": "수질&치료", "cate_no": 27, "category": ["약품"]},
            {"name": "여과기", "cate_no": 28, "category": ["여과기"]},
            {"name": "산소기&관련용품", "cate_no": 66, "category": ["여과기"]},
            {"name": "등커버", "cate_no": 72, "category": ["조명"]},
            {"name": "바닥재", "cate_no": 73, "category": ["바닥재"]},
            {"name": "모터", "cate_no": 77, "category": ["여과기"]},
            {"name": "여과재", "cate_no": 78, "category": ["여과기"]},
            {"name": "히터", "cate_no": 82, "category": ["기타"]},
            {"name": "부화통&장식", "cate_no": 88, "category": ["장식", "기타"]},
            {"name": "기타", "cate_no": 93, "category": ["청소", "기타"]},
        ],
    },

    "reefgarden": {
        "name": "ReefGarden",  # 리프가든
        "shop_id": 21,
        "platform": "cafe24",
        "base_url": "https://reefgarden.kr",
        "categories": [
            {"name": "해수어", "cate_no": 42, "category": ["생물"]},
            {"name": "무척추", "cate_no": 60, "category": ["생물"]},
            {"name": "말미잘", "cate_no": 68, "category": ["생물"]},
            {"name": "산호", "cate_no": 43, "category": ["생물"]},
            {"name": "용품", "cate_no": 44, "category": ["기타"]},
            {"name": "세트", "cate_no": 100, "category": ["기타"]},
            {"name": "스페셜 리스트", "cate_no": 103, "category": ["기타"]},
        ],
    },

    "rooaqua": {
        "name": "RooAqua",  # 루아쿠아
        "shop_id": 22,
        "platform": "cafe24",
        "base_url": "https://www.rooaqua.com",
        "categories": [
            {"name": "생물", "cate_no": 45, "category": ["생물"]},
            {"name": "베타", "cate_no": 70, "category": ["생물"]},
            {"name": "어항", "cate_no": 57, "category": ["수조"]},
            {"name": "수초. 테라리움. 수초용품", "cate_no": 42, "category": ["생물", "약품", "기타"]},
            {"name": "사료", "cate_no": 24, "category": ["사료"]},
            {"name": "여과기", "cate_no": 25, "category": ["여과기"]},
            {"name": "에어펌프/수중모터 관련부속", "cate_no": 68, "category": ["여과기"]},
            {"name": "수질/약품", "cate_no": 27, "category": ["약품"]},
            {"name": "히터", "cate_no": 26, "category": ["기타"]},
            {"name": "장식. 은신처. 산란상", "cate_no": 43, "category": ["장식"]},
            {"name": "바닥재.수석", "cate_no": 28, "category": ["바닥재", "장식"]},
            {"name": "조명", "cate_no": 44, "category": ["조명"]},
            {"name": "기타물품", "cate_no": 56, "category": ["기타"]},
        ],
    },

    "magicaqua": {
        "name": "MagicAqua",  # 매직아쿠아
        "shop_id": 23,
        "platform": "cafe24",
        "base_url": "https://magicaqua.kr",
        "categories": [
            {"name": "열대어", "cate_no": 276, "category": ["생물"]},
            {"name": "사료", "cate_no": 354, "category": ["사료"]},
            {"name": "수초", "cate_no": 302, "category": ["생물"]},
            {"name": "수초관련용품", "cate_no": 311, "category": ["약품", "기타"]},
            {"name": "수조(어항)", "cate_no": 343, "category": ["수조"]},
            {"name": "바닥재", "cate_no": 435, "category": ["바닥재"]},
            {"name": "수질관련제", "cate_no": 373, "category": ["약품"]},
            {"name": "치료관련제", "cate_no": 383, "category": ["약품"]},
            {"name": "조명", "cate_no": 422, "category": ["조명"]},
            {"name": "수중모터", "cate_no": 392, "category": ["여과기"]},
            {"name": "히터/냉각팬", "cate_no": 398, "category": ["기타"]},
            {"name": "여과기/여과재", "cate_no": 404, "category": ["여과기"]},
            {"name": "에어관련제", "cate_no": 414, "category": ["여과기"]},
            {"name": "장식용품", "cate_no": 445, "category": ["장식"]},
            {"name": "기타용품", "cate_no": 457, "category": ["기타"]},
            {"name": "해수어관련", "cate_no": 473, "category": ["생물", "기타"]},
        ],
    },

    "mimineaqua": {
        "name": "MimineAqua",  # 미미네아쿠아
        "shop_id": 24,
        "platform": "cafe24",
        "base_url": "https://mimineaqua.co.kr",
        "categories": [
            {"name": "열대어", "cate_no": 215, "category": ["생물"]},
            {"name": "수초", "cate_no": 217, "category": ["생물"]},
            {"name": "수조/어항", "cate_no": 220, "category": ["수조"]},
            {"name": "사료", "cate_no": 245, "category": ["사료"]},
            {"name": "수족관 용품", "cate_no": 219, "category": ["기타"]},
        ],
    },

    "mulgil": {
        "name": "Mulgil",  # 물길
        "shop_id": 25,
        "platform": "cafe24",
        "base_url": "https://www.mulgil.co.kr",
        "categories": [
            {"name": "생물", "cate_no": 23, "category": ["생물"]},
            {"name": "수초", "cate_no": 60, "category": ["생물"]},
            {"name": "바닥재/수초관련용품", "cate_no": 27, "category": ["바닥재", "약품", "기타"]},
            {"name": "조명/온도", "cate_no": 155, "category": ["조명", "기타"]},
            {"name": "여과기/여과재", "cate_no": 142, "category": ["여과기"]},
            {"name": "에어펌프/에어용품/수중모터", "cate_no": 151, "category": ["여과기"]},
            {"name": "수조/어항", "cate_no": 59, "category": ["수조"]},
            {"name": "축양장/어항받침", "cate_no": 176, "category": ["수조"]},
            {"name": "수질관련용품", "cate_no": 63, "category": ["약품"]},
            {"name": "사료", "cate_no": 24, "category": ["사료"]},
            {"name": "번식관련용품", "cate_no": 220, "category": ["기타"]},
            {"name": "청소/정리용품", "cate_no": 234, "category": ["청소"]},
            {"name": "기타용품", "cate_no": 221, "category": ["기타"]},
        ],
    },

    "mulrom": {
        "name": "Mulrom",  # 물롬
        "shop_id": 26,
        "platform": "cafe24",
        "base_url": "https://mulrom.com",
        "categories": [
            {"name": "금붕어", "cate_no": 42, "category": ["생물"]},
            {"name": "금붕어", "cate_no": 70, "category": ["생물"]},
            {"name": "난주", "cate_no": 51, "category": ["생물"]},
            {"name": "오란다", "cate_no": 53, "category": ["생물"]},
            {"name": "유금", "cate_no": 52, "category": ["생물"]},
            {"name": "접미", "cate_no": 49, "category": ["생물"]},
            {"name": "진주린", "cate_no": 50, "category": ["생물"]},
            {"name": "수포안", "cate_no": 87, "category": ["생물"]},
            {"name": "빈금", "cate_no": 34, "category": ["생물"]},
            {"name": "열대어", "cate_no": 35, "category": ["생물"]},
            {"name": "열대어", "cate_no": 71, "category": ["생물"]},
            {"name": "구피플래티몰리", "cate_no": 77, "category": ["생물"]},
            {"name": "시클리드", "cate_no": 78, "category": ["생물"]},
            {"name": "테트라", "cate_no": 79, "category": ["생물"]},
            {"name": "코리도라스플레코", "cate_no": 80, "category": ["생물"]},
            {"name": "애완새우가재달팽이", "cate_no": 81, "category": ["생물"]},
            {"name": "베타", "cate_no": 88, "category": ["생물"]},
            {"name": "사료", "cate_no": 67, "category": ["사료"]},
            {"name": "수초수초용품", "cate_no": 27, "category": ["생물", "약품", "기타"]},
            {"name": "여과기산소기", "cate_no": 61, "category": ["여과기"]},
            {"name": "바닥재", "cate_no": 64, "category": ["바닥재"]},
            {"name": "유목수석", "cate_no": 26, "category": ["장식"]},
            {"name": "유목", "cate_no": 33, "category": ["장식"]},
            {"name": "돌", "cate_no": 30, "category": ["장식"]},
            {"name": "장식품", "cate_no": 25, "category": ["장식"]},
            {"name": "조명전기", "cate_no": 84, "category": ["조명"]},
            {"name": "청소기타", "cate_no": 24, "category": ["청소"]},
            {"name": "청소용품", "cate_no": 29, "category": ["청소"]},
            {"name": "치료수질관리", "cate_no": 62, "category": ["약품"]},
            {"name": "히터냉각온도계", "cate_no": 63, "category": ["기타"]},
        ],
    },

    "walllake": {
        "name": "Walllake",  # 벽조의호수
        "shop_id": 27,
        "platform": "cafe24",
        "base_url": "https://walllake.net",
        "categories": [
            {"name": "자동청소 수족관", "cate_no": 67, "category": ["수조"]},
            {"name": "수족관용품", "cate_no": 25, "category": ["기타"]},
            {"name": "소모품", "cate_no": 26, "category": ["기타"]},
            {"name": "외부장식형(장식품)", "cate_no": 95, "category": ["장식"]},
        ],
    },

    "bizidduk": {
        "name": "Bizidduk",  # 비지떡
        "shop_id": 28,
        "platform": "cafe24",
        "base_url": "https://bizidduk.com",
        "categories": [
            {"name": "비지떡 자체제작", "cate_no": 221, "category": ["기타"]},
            {"name": "생물", "cate_no": 27, "category": ["생물"]},
            {"name": "사료/먹이", "cate_no": 38, "category": ["사료"]},
            {"name": "수질관련", "cate_no": 12, "category": ["약품"]},
            {"name": "수초관련", "cate_no": 36, "category": ["생물", "약품", "기타"]},
            {"name": "여과관련용품", "cate_no": 128, "category": ["여과기"]},
            {"name": "기구/서적", "cate_no": 40, "category": ["기타"]},
            {"name": "바닥재/장식", "cate_no": 69, "category": ["바닥재", "장식"]},
        ],
    },

    "samaqua": {
        "name": "SamAqua",  # 샘아쿠아
        "shop_id": 29,
        "platform": "cafe24",
        "base_url": "https://samaqua.com",
        "categories": [
            {"name": "어항", "cate_no": 24, "category": ["수조"]},
            {"name": "사료", "cate_no": 25, "category": ["사료"]},
            {"name": "여과기", "cate_no": 27, "category": ["여과기"]},
            {"name": "조명", "cate_no": 26, "category": ["조명"]},
            {"name": "열대어", "cate_no": 51, "category": ["생물"]},
            {"name": "수초 관련", "cate_no": 52, "category": ["생물", "약품", "기타"]},
            {"name": "해수용품", "cate_no": 642, "category": ["기타"]},
            {"name": "히터/냉각팬", "cate_no": 28, "category": ["기타"]},
            {"name": "산소기/수중모터", "cate_no": 45, "category": ["여과기"]},
            {"name": "바닥재/여과재", "cate_no": 50, "category": ["여과기", "바닥재"]},
            {"name": "수질관련", "cate_no": 53, "category": ["약품"]},
            {"name": "청소/장식품/기타", "cate_no": 56, "category": ["청소", "장식", "기타"]},
            {"name": "세트상품", "cate_no": 768, "category": ["기타"]},
        ],
    },

    "snoopyaqua": {
        "name": "SnoopyAqua",  # 스누피아쿠아
        "shop_id": 30,
        "platform": "cafe24",
        "base_url": "https://snoopyaqua.co.kr",
        "categories": [
            {"name": "구피", "cate_no": 23, "category": ["생물"]},
            {"name": "안시", "cate_no": 26, "category": ["생물"]},
            {"name": "코리도라스", "cate_no": 28, "category": ["생물"]},
            {"name": "기타생물", "cate_no": 42, "category": ["생물"]},
            {"name": "수입생물", "cate_no": 43, "category": ["생물"]},
        ],
    },

    "amazonfish": {
        "name": "Amazon Fish & Plants",  # 아마존피쉬앤플랜츠
        "shop_id": 31,
        "platform": "cafe24",
        "base_url": "https://amazonfish-plants.com",
        "categories": [
            {"name": "수초/수초용품", "cate_no": 42, "category": ["생물", "약품", "기타"]},
            {"name": "이끼", "cate_no": 23, "category": ["생물"]},
            {"name": "수조/어항", "cate_no": 43, "category": ["수조"]},
            {"name": "수족관용품", "cate_no": 44, "category": ["기타"]},
        ],
    },

    "ampet": {
        "name": "IamPet",  # 아이엠펫
        "shop_id": 32,
        "platform": "cafe24",
        "base_url": "https://www.ampet.co.kr",
        "categories": [
            {"name": "어항/수족관", "cate_no": 23, "category": ["수조"]},
            {"name": "수초/수초 용품", "cate_no": 45, "category": ["생물", "약품", "기타"]},
            {"name": "열대어사료", "cate_no": 25, "category": ["사료"]},
            {"name": "여과기", "cate_no": 24, "category": ["여과기"]},
            {"name": "여과재", "cate_no": 458, "category": ["여과기"]},
            {"name": "수질관련용품", "cate_no": 44, "category": ["약품"]},
            {"name": "에어관련용품", "cate_no": 455, "category": ["여과기"]},
            {"name": "조명관련용품", "cate_no": 26, "category": ["조명"]},
            {"name": "수중모터", "cate_no": 462, "category": ["여과기"]},
            {"name": "히터/냉각", "cate_no": 27, "category": ["기타"]},
            {"name": "산란/부화/은신/장식", "cate_no": 460, "category": ["장식", "기타"]},
            {"name": "청소용품", "cate_no": 457, "category": ["청소"]},
            {"name": "장식품/조화/분수", "cate_no": 461, "category": ["장식"]},
            {"name": "수족관용품", "cate_no": 459, "category": ["기타"]},
            {"name": "유목/수석", "cate_no": 464, "category": ["장식"]},
            {"name": "바닥재/소일", "cate_no": 28, "category": ["바닥재"]},
            {"name": "해수용품", "cate_no": 456, "category": ["기타"]},
        ],
    },

    "aquagarden": {
        "name": "AquaGarden",  # 아쿠아가든
        "shop_id": 33,
        "platform": "cafe24",
        "base_url": "https://aquagardenshop.com",
        "categories": [
            {"name": "어항/받침대", "cate_no": 24, "category": ["수조"]},
            {"name": "유목", "cate_no": 25, "category": ["장식"]},
            {"name": "수석", "cate_no": 355, "category": ["장식"]},
            {"name": "기포기/산소용품", "cate_no": 138, "category": ["여과기"]},
            {"name": "모터/펌프", "cate_no": 144, "category": ["여과기"]},
            {"name": "바닥재", "cate_no": 107, "category": ["바닥재"]},
            {"name": "사료", "cate_no": 140, "category": ["사료"]},
            {"name": "수초/수초용품", "cate_no": 28, "category": ["생물", "약품", "기타"]},
            {"name": "첨가제/시약", "cate_no": 133, "category": ["약품"]},
            {"name": "수조용품/청소용품/소품", "cate_no": 267, "category": ["수조", "청소", "기타"]},
            {"name": "여과기/여과재", "cate_no": 74, "category": ["여과기"]},
            {"name": "조명/거치대", "cate_no": 73, "category": ["조명"]},
            {"name": "히터/냉각팬", "cate_no": 174, "category": ["기타"]},
        ],
    },

    "designaqua": {
        "name": "AquaDesign",  # 아쿠아디자인
        "shop_id": 34,
        "platform": "cafe24",
        "base_url": "https://www.designaqua.co.kr",
        "categories": [
            {"name": "전경초", "cate_no": 24, "category": ["생물"]},
            {"name": "중경초", "cate_no": 25, "category": ["생물"]},
            {"name": "후경초", "cate_no": 26, "category": ["생물"]},
            {"name": "모스/음생/활착", "cate_no": 27, "category": ["생물"]},
            {"name": "부상초", "cate_no": 28, "category": ["생물"]},
            {"name": "토종수초", "cate_no": 29, "category": ["생물"]},
            {"name": "초보자용 수초세트", "cate_no": 96, "category": ["생물"]},
            {"name": "바닥재/수초비료", "cate_no": 31, "category": ["바닥재", "약품"]},
            {"name": "많이사면득됨수초", "cate_no": 75, "category": ["생물"]},
        ],
    },

    "riaqua": {
        "name": "AQUARI",  # AQUARI
        "shop_id": 35,
        "platform": "cafe24",
        "base_url": "https://riaqua.com",
        "categories": [
            {"name": "열대어", "cate_no": 51, "category": ["생물"]},
            {"name": "열대어 대량구매 특가", "cate_no": 96, "category": ["생물"]},
            {"name": "수초", "cate_no": 63, "category": ["생물"]},
            {"name": "수족관용품", "cate_no": 66, "category": ["기타"]},
        ],
    },

    "aquarismo": {
        "name": "Aquarismo",  # 아쿠아리스모
        "shop_id": 36,
        "platform": "cafe24",
        "base_url": "https://aquarismo.co.kr",
        "categories": [
            {"name": "아쿠아용품", "cate_no": 48, "category": ["기타"]},
        ],
    },

    "aquauju": {
        "name": "AquaUju",  # 아쿠아유쥬
        "shop_id": 37,
        "platform": "cafe24",
        "base_url": "https://aquauju.com",
        "categories": [
            {"name": "어항/축양장/뚜껑", "cate_no": 24, "category": ["수조"]},
            {"name": "생물", "cate_no": 447, "category": ["생물"]},
            {"name": "수초/용품", "cate_no": 421, "category": ["생물", "약품", "기타"]},
            {"name": "조명/등커버", "cate_no": 25, "category": ["조명"]},
            {"name": "여과기/여과재", "cate_no": 26, "category": ["여과기"]},
            {"name": "에어/CO2", "cate_no": 27, "category": ["여과기", "기타"]},
            {"name": "히터/냉각팬", "cate_no": 234, "category": ["기타"]},
            {"name": "바닥재", "cate_no": 508, "category": ["바닥재"]},
            {"name": "장식용품", "cate_no": 238, "category": ["장식"]},
            {"name": "사료/급여용품", "cate_no": 28, "category": ["사료"]},
            {"name": "청소용품/약품", "cate_no": 372, "category": ["약품", "청소"]},
        ],
    },

    # ========================================================
    # 두리안 (자체 제작 쇼핑몰 솔루션)
    # ========================================================

    "wpet": {
        "name": "Shinsegae Aquarium",  # 신세계수족관
        "shop_id": 38,
        "platform": "durian",
        "base_url": "https://www.wpet.co.kr",
        "categories": [
            {"name": "열대어", "code": "GD00", "category": ["생물"]},
            {"name": "금붕어/비단잉어", "code": "GD0P", "category": ["생물"]},
            {"name": "토종민물고기", "code": "GD0R", "category": ["생물"]},
            {"name": "갑각류/스네일/거북이", "code": "GD01", "category": ["생물"]},
            {"name": "수초", "code": "GD03", "category": ["생물"]},
            {"name": "수초관련용품", "code": "GD04", "category": ["약품", "기타"]},
            {"name": "수조", "code": "GD05", "category": ["수조"]},
            {"name": "여과기", "code": "GD06", "category": ["여과기"]},
            {"name": "여과재", "code": "GD07", "category": ["여과기"]},
            {"name": "히터/냉각", "code": "GD08", "category": ["기타"]},
            {"name": "수중모터/분수", "code": "GD09", "category": ["여과기"]},
            {"name": "사료", "code": "GD0A", "category": ["사료"]},
            {"name": "수질관련제", "code": "GD0B", "category": ["약품"]},
            {"name": "에어관련용품", "code": "GD0C", "category": ["여과기"]},
            {"name": "바닥재", "code": "GD0D", "category": ["바닥재"]},
            {"name": "등카바/전기관련용품", "code": "GD0E", "category": ["조명"]},
            {"name": "치료제", "code": "GD0F", "category": ["약품"]},
            {"name": "유목/산호/수석류", "code": "GD0G", "category": ["장식"]},
            {"name": "장식품/은신처/산란상", "code": "GD0H", "category": ["장식"]},
            {"name": "온도계/뜰채", "code": "GD0I", "category": ["기타"]},
            {"name": "부화통/격리용품", "code": "GD0S", "category": ["기타"]},
            {"name": "먹이급여기", "code": "GD0T", "category": ["기타"]},
            {"name": "청소용품", "code": "GD0J", "category": ["청소"]},
        ],
    },

    "animallo": {
        "name": "Animallo",  # 애니몰로
        "shop_id": 39,
        "platform": "cafe24",
        "base_url": "https://animallo.kr",
        "name_selector": ".sti01",
        "price_selector": ".price-box",
        "categories": [
            {"name": "전체 생물", "cate_no": 25, "category": ["생물"]},
            {"name": "애니몰로랩", "cate_no": 599, "category": ["기타"]},
            {"name": "수초/용품", "cate_no": 377, "category": ["생물", "약품", "기타"]},
            {"name": "사료/물약", "cate_no": 400, "category": ["사료", "약품"]},
        ],
    },

    "gaonaqua": {
        "name": "UrbanAqua",  # 어반아쿠아
        "shop_id": 40,
        "platform": "cafe24",
        "base_url": "https://www.gaonaqua.com",
        "categories": [
            {"name": "열대어 / 생물", "cate_no": 25, "category": ["생물"]},
            {"name": "수조 / 받침대", "cate_no": 24, "category": ["수조"]},
            {"name": "수초 / 용품", "cate_no": 28, "category": ["생물", "약품", "기타"]},
            {"name": "해수어 / 용품", "cate_no": 231, "category": ["생물", "기타"]},
            {"name": "열대어 사료 등", "cate_no": 47, "category": ["사료"]},
            {"name": "에어기 용품", "cate_no": 27, "category": ["여과기"]},
            {"name": "조명 / 수중/ 수류모터", "cate_no": 80, "category": ["여과기", "조명"]},
            {"name": "여과기 / 여과재", "cate_no": 26, "category": ["여과기"]},
            {"name": "히터 / 냉각팬", "cate_no": 135, "category": ["기타"]},
            {"name": "수질관련 / 질병예방제", "cate_no": 151, "category": ["약품"]},
            {"name": "바닥재/장식품/기타용품", "cate_no": 75, "category": ["바닥재", "장식", "기타"]},
        ],
    },

    "oqua": {
        "name": "Oqua",  # 오쿠아
        "shop_id": 41,
        "platform": "cafe24",
        "base_url": "https://oqua.co.kr",
        "categories": [
            {"name": "생물", "cate_no": 518, "category": ["생물"]},
            {"name": "수초", "cate_no": 73, "category": ["생물"]},
            {"name": "수족관 용품", "cate_no": 504, "category": ["기타"]},
            {"name": "연못 관리", "cate_no": 300, "category": ["기타"]},
        ],
    },

    "yeoulaqua": {
        "name": "YeoulAqua",  # 여울아쿠아
        "shop_id": 42,
        "platform": "cafe24",
        "base_url": "https://www.yeoulmok2021.com",
        "categories": [
            {"name": "토종반려어", "cate_no": 150, "category": ["생물"]},
            {"name": "토종해수어", "cate_no": 280, "category": ["생물"]},
            {"name": "갑각 · 패각류", "cate_no": 148, "category": ["생물"]},
            {"name": "수초 · 이끼", "cate_no": 149, "category": ["생물"]},
        ],
    },

    "waveaqua": {
        "name": "WaveAqua",  # 웨이브아쿠아
        "shop_id": 43,
        "platform": "cafe24",
        "base_url": "https://waveaqua.co.kr",
        "categories": [
            {"name": "열대어", "cate_no": 98, "category": ["생물"]},
            {"name": "수초/식물", "cate_no": 106, "category": ["생물"]},
            {"name": "용품", "cate_no": 108, "category": ["기타"]},
        ],
    },

    "showguppyworld": {
        "name": "ShowGuppyWorld",  # 쇼구피월드
        "shop_id": 44,
        "platform": "cafe24",
        "base_url": "https://www.showguppyworld.com",
        "categories": [
            {"name": "구피", "cate_no": 42, "category": ["생물"]},
            {"name": "아쿠아시리즈", "cate_no": 43, "category": ["기타"]},
            {"name": "여과재", "cate_no": 45, "category": ["여과기"]},
            {"name": "피딩용품", "cate_no": 44, "category": ["기타"]},
        ],
    },

    "zoonimal": {
        "name": "Zoonimal",  # 주니멀
        "shop_id": 45,
        "platform": "cafe24",
        "base_url": "https://zoonimal.co.kr",
        "categories": [
            {"name": "열대어/물고기", "cate_no": 322, "category": ["생물"]},
            {"name": "어항용품", "cate_no": 581, "category": ["기타"]},
        ],
    },

    "jincheonaqua": {
        "name": "JincheonAqua",  # 진천아쿠아
        "shop_id": 46,
        "platform": "cafe24",
        "base_url": "https://jincheonaqua.co.kr",
        "categories": [
            {"name": "사      료", "cate_no": 47, "category": ["사료"]},
            {"name": "기포기", "cate_no": 343, "category": ["여과기"]},
            {"name": "여과기/여과재", "cate_no": 33, "category": ["여과기"]},
            {"name": "어항히터/냉각기", "cate_no": 35, "category": ["기타"]},
            {"name": "수중모터", "cate_no": 32, "category": ["여과기"]},
            {"name": "수초/수초용품", "cate_no": 40, "category": ["생물", "약품", "기타"]},
            {"name": "어항장식", "cate_no": 38, "category": ["장식"]},
            {"name": "어항바닥재", "cate_no": 37, "category": ["바닥재"]},
            {"name": "수질관련제/치료재", "cate_no": 34, "category": ["약품"]},
            {"name": "어항조명", "cate_no": 36, "category": ["조명"]},
            {"name": "어항관리용품", "cate_no": 39, "category": ["기타"]},
        ],
    },

    "kimsaqua": {
        "name": "KimsAqua",  # 킴스아쿠아
        "shop_id": 47,
        "platform": "cafe24",
        "base_url": "https://www.kimsaqua.co.kr",
        "categories": [
            {"name": "열대어", "cate_no": 23, "category": ["생물"]},
            {"name": "금붕어 / 비단잉어", "cate_no": 68, "category": ["생물"]},
            {"name": "수초, 새우 기타 생물", "cate_no": 59, "category": ["생물"]},
            {"name": "용품", "cate_no": 24, "category": ["기타"]},
            {"name": "사료", "cate_no": 63, "category": ["사료"]},
            {"name": "디스커스 컬렉션", "cate_no": 74, "category": ["생물"]},
        ],
    },

    "toriaqua": {
        "name": "ToriAqua",  # 토리아쿠아가구
        "shop_id": 48,
        "platform": "cafe24",
        "base_url": "https://www.toriaqua.com",
        "categories": [
            {"name": "원목축양장", "cate_no": 23, "category": ["수조"]},
            {"name": "하이그로시받침", "cate_no": 27, "category": ["수조"]},
            {"name": "아카시아수조받침", "cate_no": 26, "category": ["수조"]},
            {"name": "멀바우수조받침", "cate_no": 49, "category": ["수조"]},
        ],
    },

    "fishgallery": {
        "name": "FishGallery",  # 피쉬갤러리
        "shop_id": 49,
        "platform": "cafe24",
        "base_url": "https://fishgallery.kr",
        "categories": [
            {"name": "관상어", "cate_no": 25, "category": ["생물"]},
            {"name": "금어 Only 1", "cate_no": 94, "category": ["생물"]},
            {"name": "열대어먹이", "cate_no": 26, "category": ["사료"]},
            {"name": "수초", "cate_no": 27, "category": ["생물"]},
            {"name": "어항/어항받침", "cate_no": 28, "category": ["수조"]},
            {"name": "조명", "cate_no": 44, "category": ["조명"]},
            {"name": "히터", "cate_no": 82, "category": ["기타"]},
            {"name": "여과기/산소기/수중펌프", "cate_no": 42, "category": ["여과기"]},
            {"name": "장식품", "cate_no": 23, "category": ["장식"]},
            {"name": "치료/수질관련", "cate_no": 43, "category": ["약품"]},
            {"name": "유목/수석", "cate_no": 45, "category": ["장식"]},
            {"name": "바닥재", "cate_no": 46, "category": ["바닥재"]},
            {"name": "청소/기타", "cate_no": 47, "category": ["청소"]},
        ],
    },

    "hanaaqua": {
        "name": "HanaAqua",  # 하나아쿠아
        "shop_id": 50,
        "platform": "cafe24",
        "base_url": "https://www.hanaaqua.com",
        "categories": [
            {"name": "수초", "cate_no": 997, "category": ["생물"]},
            {"name": "생물", "cate_no": 1018, "category": ["생물"]},
            {"name": "용품", "cate_no": 1017, "category": ["기타"]},
            {"name": "자연", "cate_no": 1020, "category": ["기타"]},
            {"name": "비오톱 꾸미기 세트 모음", "cate_no": 749, "category": ["기타"]},
        ],
    },

    "haeriaqua": {
        "name": "HaeriAqua",  # 해리아쿠아
        "shop_id": 51,
        "platform": "cafe24",
        "base_url": "https://haeriaqua.com",
        "categories": [
            {"name": "★특가 분양★", "cate_no": 152, "category": ["생물"]},
            {"name": "금붕어", "cate_no": 26, "category": ["생물"]},
            {"name": "다트니오", "cate_no": 28, "category": ["생물"]},
            {"name": "찬나", "cate_no": 24, "category": ["생물"]},
            {"name": "관상어&열대어", "cate_no": 27, "category": ["생물"]},
            {"name": "사료", "cate_no": 123, "category": ["사료"]},
            {"name": "기타 용품", "cate_no": 97, "category": ["기타"]},
        ],
    },

    "whitecrane": {
        "name": "WhiteCrane",  # 화이트크레인
        "shop_id": 52,
        "platform": "cafe24",
        "base_url": "https://whitecrane.co.kr",
        "categories": [
            {"name": "발색강화 사료", "cate_no": 24, "category": ["사료"]},
        ],
    },


    # ========================================================
    # 고도몰 (2026-11 추가)
    # ========================================================

    "namgoog": {
        "name": "Namgook",  # 남국상사
        "shop_id": 53,
        "platform": "godomall",
        "base_url": "http://www.namgoog.co.kr",
        "legacy": True,
        "encoding": "cp949",
        "categories": [
            {"name": "수조,어항", "code": "021", "category": ["수조"]},
            {"name": "바닥재", "code": "019", "category": ["바닥재"]},
            {"name": "여과기", "code": "005", "category": ["여과기"]},
            {"name": "에어,수중모터", "code": "015", "category": ["여과기"]},
            {"name": "수초,수초용품", "code": "016", "category": ["생물", "약품", "기타"]},
            {"name": "사료", "code": "001", "category": ["사료"]},
            {"name": "열대어,생물", "code": "011", "category": ["생물"]},
            {"name": "조명,수온", "code": "004", "category": ["조명"]},
            {"name": "수질,치료", "code": "008", "category": ["약품"]},
            {"name": "해수용품", "code": "009", "category": ["기타"]},
            {"name": "기타", "code": "017", "category": ["기타"]},
        ],
    },

    "natureaquasystem": {
        "name": "Nature Aqua System",  # 네이처아쿠아시스템
        "shop_id": 54,
        "platform": "godomall",
        "base_url": "https://www.natureaquasystem.com",
        "categories": [
            {"name": "NAS Tank 수조", "code": "035", "category": ["수조"]},
            {"name": "NAS Stand 받침", "code": "019", "category": ["수조"]},
            {"name": "NAS Sump 여과", "code": "036", "category": ["여과기"]},
            {"name": "NAS LED 조명", "code": "037", "category": ["조명"]},
            {"name": "수조/어항", "code": "001", "category": ["수조"]},
            {"name": "사료", "code": "008", "category": ["사료"]},
            {"name": "바닥재&소일", "code": "012", "category": ["바닥재"]},
            {"name": "여과기", "code": "003", "category": ["여과기"]},
            {"name": "여과재", "code": "004", "category": ["여과기"]},
            {"name": "수초관련용품", "code": "010", "category": ["약품", "기타"]},
            {"name": "수질관련용품", "code": "015", "category": ["약품"]},
            {"name": "에어관련용품", "code": "016", "category": ["여과기"]},
            {"name": "조명/전기용품", "code": "014", "category": ["조명"]},
            {"name": "수온계/산란/청소용품/기타", "code": "017", "category": ["청소", "기타"]},
            {"name": "냉각기/히터/수중모터", "code": "013", "category": ["여과기", "기타"]},
            {"name": "유목/돌/장식품/백스크린", "code": "011", "category": ["장식"]},
            {"name": "해수용품", "code": "025", "category": ["기타"]},
            {"name": "새우용품", "code": "032", "category": ["기타"]},
        ],
    },

    "aquaself": {
        "name": "Donggyodong Aqua",  # 동교동아쿠아
        "shop_id": 55,
        "platform": "godomall",
        "base_url": "https://www.aquaself.net",
        "categories": [
            {"name": "아크릴 / 포맥스 재단", "code": "004", "category": ["기타"]},
            {"name": "아크릴파이프", "code": "005", "category": ["기타"]},
            {"name": "아크릴 부품", "code": "006", "category": ["기타"]},
            {"name": "아크릴 상품", "code": "013", "category": ["기타"]},
            {"name": "정수기 용품", "code": "007", "category": ["기타"]},
            {"name": "배관자재", "code": "008", "category": ["여과기"]},
            {"name": "호스류", "code": "009", "category": ["여과기"]},
            {"name": "전기/전자/모터", "code": "010", "category": ["여과기", "조명"]},
            {"name": "기타상품", "code": "012", "category": ["기타"]},
            {"name": "DDA스페셜", "code": "016", "category": ["기타"]},
        ],
    },

    "jspet": {
        "name": "DreamOcean",  # 드림오션
        "shop_id": 56,
        "platform": "godomall",
        "base_url": "http://jspet.com",
        "categories": [
            {"name": "Red Sea", "code": "001", "param": "brandCd", "category": ["기타"]},
            {"name": "Ultra Fresh", "code": "006", "param": "brandCd", "category": ["사료"]},
            {"name": "Azoo", "code": "002", "param": "brandCd", "category": ["기타"]},
            {"name": "Prodac", "code": "005", "param": "brandCd", "category": ["기타"]},
            {"name": "AS", "code": "004", "param": "brandCd", "category": ["기타"]},
            {"name": "Nomoy Pet", "code": "003", "param": "brandCd", "category": ["기타"]},
            {"name": "Sanking", "code": "010", "param": "brandCd", "category": ["기타"]},
            {"name": "Do", "code": "009", "param": "brandCd", "category": ["기타"]},
            {"name": "Dazs", "code": "007", "param": "brandCd", "category": ["기타"]},
        ],
    },

    "seijin": {
        "name": "Seijin Aquarium",  # 세진아쿠아리움
        "shop_id": 57,
        "platform": "godomall",
        "base_url": "https://www.seijin.co.kr",
        "categories": [
            {"name": "생물", "code": "086", "category": ["생물"]},
            {"name": "수초", "code": "099", "category": ["생물"]},
            {"name": "어항", "code": "002", "category": ["수조"]},
            {"name": "받침대", "code": "095", "category": ["수조"]},
            {"name": "여과기/여과재", "code": "003", "category": ["여과기"]},
            {"name": "사료", "code": "015", "category": ["사료"]},
            {"name": "바닥재", "code": "009", "category": ["바닥재"]},
            {"name": "조명/전기", "code": "007", "category": ["조명"]},
            {"name": "수초용품", "code": "013", "category": ["약품", "기타"]},
            {"name": "해수용품", "code": "006", "category": ["기타"]},
            {"name": "히터/냉각", "code": "010", "category": ["기타"]},
            {"name": "수질약품/측정", "code": "087", "category": ["약품"]},
            {"name": "하우징/배관", "code": "097", "category": ["여과기"]},
            {"name": "에어/모터", "code": "004", "category": ["여과기"]},
            {"name": "수석/유목", "code": "084", "category": ["장식"]},
            {"name": "장식품", "code": "001", "category": ["장식"]},
            {"name": "청소/기타", "code": "085", "category": ["청소"]},
        ],
    },

    "suaqua": {
        "name": "SuAqua",  # 수아쿠아
        "shop_id": 58,
        "platform": "godomall",
        "base_url": "https://www.suaqua.co.kr",
        "categories": [
            {"name": "어항", "code": "003", "category": ["수조"]},
            {"name": "생물", "code": "001", "category": ["생물"]},
            {"name": "수초", "code": "019", "category": ["생물"]},
            {"name": "수초용품", "code": "020", "category": ["약품", "기타"]},
            {"name": "먹이", "code": "004", "category": ["사료"]},
            {"name": "여과기/모터/여과재", "code": "005", "category": ["여과기"]},
            {"name": "에어펌프용품", "code": "013", "category": ["여과기"]},
            {"name": "바닥재", "code": "006", "category": ["바닥재"]},
            {"name": "조명", "code": "007", "category": ["조명"]},
            {"name": "히터/냉각팬", "code": "008", "category": ["기타"]},
            {"name": "수질/질병", "code": "011", "category": ["약품"]},
            {"name": "부화통/청소", "code": "015", "category": ["청소", "기타"]},
            {"name": "해수어용품", "code": "017", "category": ["기타"]},
            {"name": "장식품", "code": "012", "category": ["장식"]},
            {"name": "유목/수석", "code": "009", "category": ["장식"]},
            {"name": "기타 수족관용품", "code": "016", "category": ["기타"]},
        ],
    },

    "aquamarket": {
        "name": "AquaMarket",  # 아쿠아마켓
        "shop_id": 59,
        "platform": "godomall",
        "base_url": "https://www.aquamarket.co.kr",
        "categories": [
            {"name": "수조/받침장", "code": "001", "category": ["수조"]},
            {"name": "바닥재 및 소일", "code": "004", "category": ["바닥재"]},
            {"name": "생물", "code": "003", "category": ["생물"]},
            {"name": "수초 및 용품", "code": "002", "category": ["생물", "약품", "기타"]},
            {"name": "히터/모터/DIY", "code": "011", "category": ["여과기", "기타"]},
            {"name": "전기/조명", "code": "006", "category": ["조명"]},
            {"name": "사료", "code": "005", "category": ["사료"]},
            {"name": "수질관련용품", "code": "008", "category": ["약품"]},
            {"name": "장식품", "code": "012", "category": ["장식"]},
            {"name": "여과기 및 여과재", "code": "007", "category": ["여과기"]},
            {"name": "에어/이탄관련", "code": "009", "category": ["여과기"]},
            {"name": "해수어 및 용품", "code": "014", "category": ["생물", "기타"]},
            {"name": "부화/청소/하우징", "code": "010", "category": ["청소", "기타"]},
        ],
    },

    "themarium": {
        "name": "Themarium",  # 테마리움수족관
        "shop_id": 60,
        "platform": "godomall",
        "base_url": "https://www.themarium.co.kr",
        "categories": [
            {"name": "실시간재고", "code": "023", "category": ["기타"]},
            {"name": "수조", "code": "024", "category": ["수조"]},
            {"name": "펌프/스키머", "code": "025", "category": ["여과기"]},
            {"name": "조명", "code": "026", "category": ["조명"]},
            {"name": "여과/미디어", "code": "027", "category": ["여과기"]},
            {"name": "모니터/컨트롤러", "code": "028", "category": ["기타"]},
            {"name": "수질/청소", "code": "029", "category": ["약품", "청소"]},
            {"name": "첨가제/먹이", "code": "030", "category": ["사료"]},
            {"name": "배관재", "code": "031", "category": ["여과기"]},
            {"name": "치료/검역/프랙", "code": "032", "category": ["약품"]},
            {"name": "기타", "code": "033", "category": ["기타"]},
            {"name": "먹이 급이기", "code": "034", "category": ["기타"]},
        ],
    },

    "floraland": {
        "name": "FloraLand",  # 플로라랜드
        "shop_id": 61,
        "platform": "godomall",
        "base_url": "https://floraland.kr",
        "categories": [
            {"name": "생물", "code": "013", "category": ["생물"]},
            {"name": "새우와 식물", "code": "018", "category": ["생물"]},
            {"name": "어항과 화분", "code": "002", "category": ["수조"]},
            {"name": "사료", "code": "003", "category": ["사료"]},
            {"name": "여과기 및 여과재", "code": "004", "category": ["여과기"]},
            {"name": "에어관련용품", "code": "006", "category": ["여과기"]},
            {"name": "유목ㆍ장식품ㆍ바닥재", "code": "015", "category": ["바닥재", "장식"]},
            {"name": "부화용 용품", "code": "012", "category": ["기타"]},
            {"name": "히터 및 조명", "code": "008", "category": ["조명", "기타"]},
            {"name": "청소ㆍ약품ㆍ모터ㆍ기타", "code": "011", "category": ["여과기", "약품", "청소", "기타"]},
            {"name": "Made in 플로라랜드", "code": "014", "category": ["기타"]},
        ],
    },

    "prfish": {
        "name": "PR Fish",  # 피알피쉬
        "shop_id": 62,
        "platform": "godomall",
        "base_url": "https://www.prfish.com",
        "legacy": True,
        "encoding": "cp949",
        "categories": [
            {"name": "수조", "code": "013", "category": ["수조"]},
            {"name": "수초 및 용품", "code": "021", "category": ["생물", "약품", "기타"]},
            {"name": "열대어", "code": "022", "category": ["생물"]},
            {"name": "바닥재", "code": "008", "category": ["바닥재"]},
            {"name": "사료", "code": "007", "category": ["사료"]},
            {"name": "전기/조명", "code": "014", "category": ["조명"]},
            {"name": "여과기/여과재", "code": "001", "category": ["여과기"]},
            {"name": "예방/수질용품", "code": "002", "category": ["약품"]},
            {"name": "에어/이탄관련", "code": "005", "category": ["여과기"]},
            {"name": "부화/청소/하우징", "code": "004", "category": ["청소", "기타"]},
            {"name": "히터/수중모터", "code": "003", "category": ["여과기", "기타"]},
            {"name": "장식품", "code": "009", "category": ["장식"]},
            {"name": "DIY상품", "code": "015", "category": ["기타"]},
            {"name": "해수어 및 용품", "code": "017", "category": ["생물", "기타"]},
        ],
    },


    # ========================================================
    # 아임웹 (2026-11 추가)
    # ========================================================

    "appsweb": {
        "name": "Gogiya Nolja",  # 고기야놀자
        "shop_id": 63,
        "platform": "imweb",
        "base_url": "https://fish.appsweb.kr",
        "categories": [
            {"name": "구피", "path": "/31", "category": ["생물"]},
            {"name": "일반구피", "path": "/224", "category": ["생물"]},
            {"name": "미니 엔들러", "path": "/322", "category": ["생물"]},
            {"name": "A급 구피", "path": "/1868979757", "category": ["생물"]},
            {"name": "난태생과", "path": "/57", "category": ["생물"]},
            {"name": "플래티", "path": "/820718897", "category": ["생물"]},
            {"name": "소드테일", "path": "/217775314", "category": ["생물"]},
            {"name": "몰리", "path": "/946344793", "category": ["생물"]},
            {"name": "카라신과", "path": "/58", "category": ["생물"]},
            {"name": "카라신", "path": "/282", "category": ["생물"]},
            {"name": "구라미과&잉어과", "path": "/204", "category": ["생물"]},
            {"name": "구라미과", "path": "/1361435773", "category": ["생물"]},
            {"name": "잉어과", "path": "/1323096418", "category": ["생물"]},
            {"name": "시클리드과", "path": "/59", "category": ["생물"]},
            {"name": "A급 플라워혼", "path": "/9803669", "category": ["생물"]},
            {"name": "엔젤피쉬", "path": "/789588773", "category": ["생물"]},
            {"name": "말라위", "path": "/1466106180", "category": ["생물"]},
            {"name": "라미네지", "path": "/172341679", "category": ["생물"]},
            {"name": "탕가니카", "path": "/1790273739", "category": ["생물"]},
            {"name": "패각종", "path": "/473384364", "category": ["생물"]},
            {"name": "메기과", "path": "/60", "category": ["생물"]},
            {"name": "바닥청소", "path": "/230", "category": ["생물"]},
            {"name": "벽면청소", "path": "/1002433604", "category": ["생물"]},
            {"name": "이끼청소", "path": "/1889522466", "category": ["생물"]},
            {"name": "디스커스과", "path": "/61", "category": ["생물"]},
            {"name": "디스커스", "path": "/270", "category": ["생물"]},
            {"name": "베타", "path": "/62", "category": ["생물"]},
            {"name": "베타2", "path": "/517776133", "category": ["생물"]},
            {"name": "기수어 외", "path": "/63", "category": ["생물"]},
            {"name": "담수 복어", "path": "/271", "category": ["생물"]},
            {"name": "담수 고비", "path": "/374", "category": ["생물"]},
            {"name": "기수어", "path": "/375", "category": ["생물"]},
            {"name": "대형어", "path": "/64", "category": ["생물"]},
            {"name": "대형어2", "path": "/289", "category": ["생물"]},
            {"name": "대형어생먹이", "path": "/290", "category": ["사료"]},
            {"name": "금붕어&비단잉어", "path": "/65", "category": ["생물"]},
            {"name": "금붕어", "path": "/234", "category": ["생물"]},
            {"name": "A급 금붕어", "path": "/377", "category": ["생물"]},
            {"name": "비단잉어", "path": "/235", "category": ["생물"]},
            {"name": "갑각류", "path": "/66", "category": ["생물"]},
            {"name": "새우류", "path": "/1254338235", "category": ["생물"]},
            {"name": "가재류", "path": "/1964753936", "category": ["생물"]},
            {"name": "크랩류", "path": "/703701753", "category": ["생물"]},
            {"name": "생수초", "path": "/320", "category": ["생물"]},
            {"name": "부상수초", "path": "/385", "category": ["생물"]},
            {"name": "전경", "path": "/421", "category": ["생물"]},
            {"name": "중경", "path": "/422", "category": ["생물"]},
            {"name": "후경", "path": "/423", "category": ["생물"]},
            {"name": "음성수초", "path": "/424", "category": ["생물"]},
            {"name": "수족관용품", "path": "/54", "category": ["기타"]},
            {"name": "장식용품", "path": "/324", "category": ["장식"]},
            {"name": "인조장식", "path": "/325", "category": ["장식"]},
            {"name": "수조&어항", "path": "/323", "category": ["수조"]},
            {"name": "프리미엄 누드수조", "path": "/831948116", "category": ["수조"]},
            {"name": "일체형수조", "path": "/1222879215", "category": ["수조"]},
            {"name": "베타수조", "path": "/2130046946", "category": ["수조"]},
            {"name": "어항부속", "path": "/2011644512", "category": ["수조"]},
            {"name": "조명기구&등커버", "path": "/1107193432", "category": ["조명"]},
            {"name": "코브라&걸이식형", "path": "/330", "category": ["조명"]},
            {"name": "등커버형", "path": "/331", "category": ["조명"]},
            {"name": "수중등", "path": "/332", "category": ["조명"]},
            {"name": "사료", "path": "/578987402", "category": ["사료"]},
            {"name": "구피전용사료", "path": "/354", "category": ["사료"]},
            {"name": "치어 전용사료", "path": "/333", "category": ["사료"]},
            {"name": "카라신과 사료", "path": "/602637693", "category": ["사료"]},
            {"name": "시클리드 사료", "path": "/38593358", "category": ["사료"]},
            {"name": "로치(코리) 사료", "path": "/1527883772", "category": ["사료"]},
            {"name": "플레코 사료", "path": "/353834442", "category": ["사료"]},
            {"name": "베타 사료", "path": "/1511761531", "category": ["사료"]},
            {"name": "대형어 사료", "path": "/1994962467", "category": ["사료"]},
            {"name": "금붕어 사료", "path": "/1315350151", "category": ["사료"]},
            {"name": "새우&가재 사료", "path": "/334", "category": ["사료"]},
            {"name": "수질관련&약품", "path": "/336", "category": ["약품"]},
            {"name": "비타민", "path": "/347", "category": ["약품"]},
            {"name": "물갈이", "path": "/337", "category": ["청소"]},
            {"name": "예방&치료제", "path": "/338", "category": ["약품"]},
            {"name": "수질정화", "path": "/339", "category": ["약품"]},
            {"name": "수질측정", "path": "/340", "category": ["약품"]},
            {"name": "수초관련", "path": "/498665037", "category": ["약품", "기타"]},
            {"name": "수초트리밍", "path": "/353", "category": ["기타"]},
            {"name": "수초비료", "path": "/1075310352", "category": ["약품"]},
            {"name": "여과기", "path": "/348", "category": ["여과기"]},
            {"name": "자작여과기", "path": "/349", "category": ["여과기"]},
            {"name": "측면여과기", "path": "/350", "category": ["여과기"]},
            {"name": "걸이식여과기", "path": "/351", "category": ["여과기"]},
            {"name": "배면여과기", "path": "/352", "category": ["여과기"]},
            {"name": "상면여과기", "path": "/132825782", "category": ["여과기"]},
            {"name": "외부여과기", "path": "/361", "category": ["여과기"]},
            {"name": "여과재", "path": "/362", "category": ["여과기"]},
            {"name": "바닥재", "path": "/363", "category": ["바닥재"]},
            {"name": "에어관련", "path": "/364", "category": ["여과기"]},
            {"name": "청소/기타용품", "path": "/1153035189", "category": ["청소"]},
            {"name": "청소용품", "path": "/366", "category": ["청소"]},
            {"name": "히터&냉각기", "path": "/697885801", "category": ["기타"]},
            {"name": "부화통/산란상/장식", "path": "/367", "category": ["장식", "기타"]},
        ],
    },

    "guppyfarm": {
        "name": "GuppyFarm",  # 구피팜
        "shop_id": 64,
        "platform": "imweb",
        "base_url": "https://www.guppyfarm.co.kr",
        "categories": [
            {"name": "전체", "path": "/shop", "category": ["기타"]},
            {"name": "구피", "path": "/33", "category": ["생물"]},
            {"name": "사료", "path": "/24", "category": ["사료"]},
        ],
    },

    "dingdongaqua": {
        "name": "Dingdong Aquarium",  # 딩동수족관
        "shop_id": 65,
        "platform": "imweb",
        "base_url": "https://dingdongaqua.co.kr",
        "categories": [
            {"name": "전체상품", "path": "/shop_all", "category": ["기타"]},
            {"name": "SHOP", "path": "/shop", "category": ["기타"]},
            {"name": "수족관 세트", "path": "/shop_set", "category": ["수조"]},
            {"name": "딩동 생생토", "path": "/shop_masato", "category": ["바닥재"]},
        ],
    },

    "subae": {
        "name": "Subae",  # 수배상사
        "shop_id": 66,
        "platform": "imweb",
        "base_url": "https://www.subae.co.kr",
        "categories": [
            {"name": "여과기", "path": "/filter", "category": ["여과기"]},
            {"name": "측면여과기", "path": "/filter1", "category": ["여과기"]},
            {"name": "스펀지여과기", "path": "/filter2", "category": ["여과기"]},
            {"name": "걸이식여과기", "path": "/filter3", "category": ["여과기"]},
            {"name": "외부여과기", "path": "/filter4", "category": ["여과기"]},
            {"name": "배면/상면여과기", "path": "/filter5", "category": ["여과기"]},
            {"name": "저면/단지여과기", "path": "/filter6", "category": ["여과기"]},
            {"name": "필터 및 부품", "path": "/filter7", "category": ["여과기"]},
            {"name": "수중모터", "path": "/filter8", "category": ["여과기"]},
            {"name": "여과재/바닥재", "path": "/36", "category": ["여과기", "바닥재"]},
            {"name": "여과재", "path": "/70", "category": ["여과기"]},
            {"name": "바닥재", "path": "/71", "category": ["바닥재"]},
            {"name": "수석 장식돌", "path": "/46", "category": ["장식"]},
            {"name": "어항", "path": "/51", "category": ["수조"]},
            {"name": "미니어항", "path": "/65", "category": ["수조"]},
            {"name": "30cm", "path": "/66", "category": ["수조"]},
            {"name": "45cm", "path": "/67", "category": ["수조"]},
            {"name": "60cm", "path": "/68", "category": ["수조"]},
            {"name": "90cm이상", "path": "/69", "category": ["수조"]},
            {"name": "일체형 어항", "path": "/99", "category": ["수조"]},
            {"name": "ARA수조", "path": "/100", "category": ["수조"]},
            {"name": "울트라 수조", "path": "/101", "category": ["수조"]},
            {"name": "어항 세트상품", "path": "/85", "category": ["수조"]},
            {"name": "어항 부속", "path": "/86", "category": ["수조"]},
            {"name": "조명", "path": "/47", "category": ["조명"]},
            {"name": "led조명", "path": "/48", "category": ["조명"]},
            {"name": "스팟/전구형조명", "path": "/49", "category": ["조명"]},
            {"name": "사료/약품", "path": "/50", "category": ["사료", "약품"]},
            {"name": "열대어사료", "path": "/60", "category": ["사료"]},
            {"name": "해수어사료", "path": "/83", "category": ["사료"]},
            {"name": "영양제 및 약품", "path": "/62", "category": ["약품"]},
            {"name": "히터", "path": "/heat0", "category": ["기타"]},
            {"name": "히터 25-75w", "path": "/heat1", "category": ["기타"]},
            {"name": "히터 100-150w", "path": "/heat2", "category": ["기타"]},
            {"name": "히터 200-300w", "path": "/heat3", "category": ["기타"]},
            {"name": "히터 300w 이상", "path": "/heat4", "category": ["기타"]},
            {"name": "청소/기타용품", "path": "/73", "category": ["청소"]},
            {"name": "청소도구", "path": "/74", "category": ["청소"]},
            {"name": "수초용품", "path": "/79", "category": ["약품", "기타"]},
            {"name": "온도계", "path": "/75", "category": ["기타"]},
            {"name": "쿨링팬", "path": "/76", "category": ["기타"]},
            {"name": "부화통", "path": "/77", "category": ["기타"]},
            {"name": "먹이급여", "path": "/78", "category": ["사료"]},
            {"name": "핀셋/스포이드", "path": "/81", "category": ["기타"]},
            {"name": "보충수통", "path": "/82", "category": ["기타"]},
            {"name": "뜰채", "path": "/80", "category": ["기타"]},
            {"name": "피팅/에어용품", "path": "/53", "category": ["여과기"]},
            {"name": "피팅/호스", "path": "/54", "category": ["여과기"]},
            {"name": "에어용품", "path": "/55", "category": ["여과기"]},
            {"name": "기포기", "path": "/56", "category": ["여과기"]},
            {"name": "브로와", "path": "/57", "category": ["여과기"]},
            {"name": "장식품", "path": "/42", "category": ["장식"]},
            {"name": "산란상/은신처", "path": "/84", "category": ["장식"]},
            {"name": "인조수초", "path": "/43", "category": ["장식"]},
            {"name": "인조장식품", "path": "/44", "category": ["장식"]},
            {"name": "유목", "path": "/45", "category": ["장식"]},
        ],
    },

    "sutoryaqua": {
        "name": "SutoryAqua",  # 수토리아쿠아
        "shop_id": 67,
        "platform": "imweb",
        "base_url": "https://sutoryaqua.com",
        "categories": [
            {"name": "관상어", "path": "/fish", "category": ["생물"]},
            {"name": "토종생물/사료", "path": "/41", "category": ["생물", "사료"]},
        ],
    },


    # ========================================================
    # 메이크샵 (2026-11 추가)
    # ========================================================

    "gaseongaqua": {
        "name": "Gaseong Aqua Homepet",  # 가성아쿠아홈펫
        "shop_id": 68,
        "platform": "makeshop",
        "base_url": "http://www.gaseongaqua.co.kr",
        "categories": [
            {"name": "열대어 (생물)", "code": "001", "category": ["생물"]},
            {"name": "열대어사료", "code": "006", "category": ["사료"]},
            {"name": "여과기/관련", "code": "008", "category": ["여과기"]},
            {"name": "수조/어항", "code": "005", "category": ["수조"]},
            {"name": "히터/냉각팬/냉각기", "code": "012", "category": ["기타"]},
            {"name": "수중모터", "code": "014", "category": ["여과기"]},
            {"name": "여과재", "code": "013", "category": ["여과기"]},
            {"name": "수초", "code": "010", "category": ["생물"]},
            {"name": "수초용품", "code": "004", "category": ["약품", "기타"]},
            {"name": "수질/치료", "code": "017", "category": ["약품"]},
            {"name": "에어관련용품", "code": "002", "category": ["여과기"]},
            {"name": "조명관련용품", "code": "009", "category": ["조명"]},
            {"name": "바닥재&소일", "code": "016", "category": ["바닥재"]},
            {"name": "산란&부화", "code": "015", "category": ["기타"]},
            {"name": "유목&수석", "code": "011", "category": ["장식"]},
            {"name": "장식품&조화", "code": "003", "category": ["장식"]},
            {"name": "수족관용품", "code": "019", "category": ["기타"]},
            {"name": "청소용품", "code": "007", "category": ["청소"]},
            {"name": "해수용품", "code": "020", "category": ["기타"]},
        ],
    },

    "greenfish": {
        "name": "GreenFish",  # 그린피쉬
        "shop_id": 69,
        "platform": "makeshop",
        "base_url": "http://www.greenfish.co.kr",
        # 페이지는 https → http 로 되돌리지만 이미지는 https 로 나온다
        "https_images": True,
        # 품절 표시가 "품절" 글자 이미지(alt 없음)
        "sold_out_selector": 'img[src*="ic_no.gif"]',
        "categories": [
            {"name": "열대어", "code": "002", "category": ["생물"]},
            {"name": "대형어", "code": "015", "category": ["생물"]},
            {"name": "토종생물", "code": "001", "category": ["생물"]},
            {"name": "기구", "code": "012", "category": ["기타"]},
            {"name": "기타생물", "code": "013", "category": ["생물"]},
            {"name": "수초", "code": "003", "category": ["생물"]},
            {"name": "수초용품", "code": "034", "category": ["약품", "기타"]},
            {"name": "어항", "code": "004", "category": ["수조"]},
            {"name": "사료", "code": "006", "category": ["사료"]},
            {"name": "여과기", "code": "005", "category": ["여과기"]},
            {"name": "전기/조명", "code": "008", "category": ["조명"]},
            {"name": "수질관련", "code": "007", "category": ["약품"]},
            {"name": "기타물품", "code": "010", "category": ["기타"]},
        ],
    },

    "animalls": {
        "name": "Animal Nara Aquarium",  # 동물나라수족관
        "shop_id": 70,
        "platform": "makeshop",
        "base_url": "http://www.animalls.co.kr",
        "encoding": "cp949",
        "categories": [
            {"name": "해수어", "code": "002", "category": ["생물"]},
            {"name": "무척추 생물", "code": "030", "category": ["생물"]},
            {"name": "말미잘", "code": "004", "category": ["생물"]},
            {"name": "실시간산호재고", "code": "001", "category": ["생물"]},
            {"name": "세트상품", "code": "008", "category": ["기타"]},
            {"name": "수조", "code": "020", "category": ["수조"]},
            {"name": "스키머", "code": "012", "category": ["여과기"]},
            {"name": "리턴모터/수류모터", "code": "014", "category": ["여과기"]},
            {"name": "조명시스템", "code": "011", "category": ["조명"]},
            {"name": "리액터/UV/Co2", "code": "013", "category": ["여과기", "기타"]},
            {"name": "디스플레이 락 / 샌드", "code": "015", "category": ["바닥재"]},
            {"name": "해수염/염도계", "code": "016", "category": ["약품"]},
            {"name": "박테리아제/첨가제/제거제", "code": "025", "category": ["약품"]},
            {"name": "사료/먹이자동급여기", "code": "022", "category": ["사료"]},
            {"name": "프랙용품", "code": "006", "category": ["기타"]},
            {"name": "온도조절시스템", "code": "018", "category": ["기타"]},
            {"name": "여과시스템", "code": "019", "category": ["여과기"]},
            {"name": "정수시스템", "code": "031", "category": ["기타"]},
            {"name": "수질테스트", "code": "024", "category": ["약품"]},
            {"name": "청소용품", "code": "021", "category": ["청소"]},
            {"name": "모니터/컨트롤러", "code": "017", "category": ["기타"]},
            {"name": "편의용품/서적/장식품", "code": "026", "category": ["장식", "기타"]},
            {"name": "배관자재", "code": "029", "category": ["여과기"]},
        ],
    },

    "aquapet": {
        "name": "AquaPet",  # 아쿠아펫
        "shop_id": 71,
        "platform": "makeshop",
        "base_url": "http://www.aquapet.co.kr",
        "encoding": "cp949",
        "categories": [
            {"name": "세트 상품", "code": "028", "category": ["기타"]},
            {"name": "바닥재/기타용품", "code": "016", "category": ["바닥재"]},
            {"name": "수초", "code": "004", "category": ["생물"]},
            {"name": "산소기/조명/히터", "code": "012", "category": ["여과기", "조명", "기타"]},
            {"name": "열대어/기타생물", "code": "002", "category": ["생물"]},
            {"name": "어항", "code": "001", "category": ["수조"]},
            {"name": "사료", "code": "009", "category": ["사료"]},
            {"name": "수질관련용품", "code": "015", "category": ["약품"]},
            {"name": "여과기/수중모터/여과재", "code": "013", "category": ["여과기"]},
            {"name": "장식/수석/유목", "code": "018", "category": ["장식"]},
        ],
    },


    # ========================================================
    # 영카트 (2026-11 추가)
    # ========================================================

    "sinbiaqua": {
        "name": "Sinbi Aquarium",  # 신비수족관
        "shop_id": 72,
        "platform": "youngcart",
        "base_url": "https://www.sinbiaqua.co.kr",
        "categories": [
            {"name": "열대어", "code": "10", "category": ["생물"]},
            {"name": "수초", "code": "20", "category": ["생물"]},
            {"name": "수초용품", "code": "25", "category": ["약품", "기타"]},
            {"name": "먹이사료", "code": "30", "category": ["사료"]},
            {"name": "어병수질개선제", "code": "50", "category": ["약품"]},
            {"name": "수질관련", "code": "40", "category": ["약품"]},
            {"name": "하우징/정수기", "code": "85", "category": ["기타"]},
            {"name": "에어관련", "code": "60", "category": ["여과기"]},
            {"name": "여과재", "code": "70", "category": ["여과기"]},
            {"name": "여과기", "code": "80", "category": ["여과기"]},
            {"name": "수중모터", "code": "l0", "category": ["여과기"]},
            {"name": "수조/받침대", "code": "90", "category": ["수조"]},
            {"name": "바닥재", "code": "a0", "category": ["바닥재"]},
            {"name": "조명등", "code": "b0", "category": ["조명"]},
            {"name": "온도조절관련", "code": "f0", "category": ["기타"]},
            {"name": "장식품", "code": "h0", "category": ["장식"]},
            {"name": "청소관리용품", "code": "i0", "category": ["청소"]},
            {"name": "부화통", "code": "o0", "category": ["기타"]},
            {"name": "부자재/기타", "code": "j0", "category": ["기타"]},
            {"name": "새우용품", "code": "m0", "category": ["기타"]},
            {"name": "해수용품", "code": "n0", "category": ["기타"]},
        ],
    },

    "saqua": {
        "name": "S Aqua",  # 에스아쿠아
        "shop_id": 73,
        "platform": "youngcart",
        "base_url": "https://www.saqua.kr",
        "categories": [
            {"name": "해수어", "code": "u0", "category": ["생물"]},
            {"name": "관상어/열대어", "code": "10", "category": ["생물"]},
            {"name": "구피", "code": "y0", "category": ["생물"]},
            {"name": "애완새우/관상새우", "code": "x0", "category": ["생물"]},
            {"name": "수초", "code": "p0", "category": ["생물"]},
            {"name": "먹이", "code": "q0", "category": ["사료"]},
            {"name": "수족관 용품", "code": "v0", "category": ["기타"]},
        ],
    },

    "monsterhouse": {
        "name": "Monster House",  # 몬스터하우스
        "shop_id": 74,
        "platform": "monsterhouse",
        "base_url": "http://monsterhouse.kr",
        # 목록 대신 상세 페이지를 번호로 돈다. code 는 상세 페이지의 category_code
        "categories": [
            {"name": "다트니오&시클리드", "code": "1", "category": ["생물"]},
            {"name": "아로와나&담수가오리", "code": "42", "category": ["생물"]},
            {"name": "합사어", "code": "43", "category": ["생물"]},
            {"name": "특수개체", "code": "5", "category": ["생물"]},
            {"name": "파충류", "code": "26", "category": ["생물"]},
            {"name": "용품", "code": "4", "category": ["기타"]},
            # 메뉴에 없는 품절 상품 모음 (대부분 생물)
            {"name": "품절 다음에 또 만나요", "code": "29", "category": ["생물"]},
        ],
    },

    "parangbada": {
        "name": "Parangbada",  # 파랑바다
        "shop_id": 75,
        "platform": "cafe24",
        "base_url": "https://parangbada.com",
        # 상위 분류 목록에 하위 분류 상품이 함께 나온다. 개인결제창(28) 제외
        "categories": [
            {"name": "토종해수어", "cate_no": 24, "category": ["생물"]},
            {"name": "토종산호", "cate_no": 50, "category": ["생물"]},
            {"name": "토종무척추생물", "cate_no": 25, "category": ["생물"]},
            {"name": "해초", "cate_no": 26, "category": ["생물"]},
            {"name": "아크릴수조", "cate_no": 48, "category": ["수조"]},
            {"name": "장비·용품", "cate_no": 27, "category": ["기타"]},
            {"name": "여과기", "cate_no": 35, "category": ["여과기"]},
        ],
    },

    "shrimp2022": {
        "name": "Shrimp Jinsim",  # 새우에진심
        "shop_id": 76,
        "platform": "cafe24",
        "base_url": "https://shrimp2022.com",
        # 반짝특가(49) / MANITO브랜드제품(60, 모두 다른 분류와 겹침) 제외
        # 인테리어 큐브(59)는 2026-11 기준 상품 없음
        "categories": [
            {"name": "애완새우", "cate_no": 52, "category": ["생물"]},
            {"name": "가재,크랩,달팽이", "cate_no": 53, "category": ["생물"]},
            {"name": "수초,모스", "cate_no": 57, "category": ["생물"]},
            {"name": "어항세트", "cate_no": 50, "category": ["수조"]},
            {"name": "사료모음(먹이)", "cate_no": 54, "category": ["사료"]},
            {"name": "새우사육용품", "cate_no": 55, "category": ["기타"]},
            {"name": "수조장식용품", "cate_no": 51, "category": ["장식"]},
            {"name": "핸드메이드 어항장식", "cate_no": 56, "category": ["장식"]},
            {"name": "자연나무,수석", "cate_no": 58, "category": ["장식"]},
        ],
    },

    "myungaqua": {
        "name": "Myung Aqua",  # 명아쿠아
        "shop_id": 77,
        "platform": "cafe24",
        "base_url": "https://myungaqua.com",
        # 상위 분류 목록에 하위 분류 상품이 모두 나온다.
        # 여러 분류가 섞인 상위(수초/사료/바닥/에어)는 하위로 나눠 적는다. BEST(159) 제외
        "categories": [
            {"name": "고기", "cate_no": 56, "category": ["생물"]},
            {"name": "전경수초", "cate_no": 141, "category": ["생물"]},
            {"name": "중경수초", "cate_no": 142, "category": ["생물"]},
            {"name": "후경수초", "cate_no": 143, "category": ["생물"]},
            {"name": "부상수초", "cate_no": 144, "category": ["생물"]},
            {"name": "음성수초", "cate_no": 145, "category": ["생물"]},
            {"name": "수초용품", "cate_no": 113, "category": ["약품", "기타"]},
            {"name": "어항", "cate_no": 55, "category": ["수조"]},
            {"name": "여과", "cate_no": 58, "category": ["여과기"]},
            {"name": "사료-치어", "cate_no": 83, "category": ["사료"]},
            {"name": "사료-소형어", "cate_no": 84, "category": ["사료"]},
            {"name": "사료-중형어", "cate_no": 85, "category": ["사료"]},
            {"name": "사료-대형어", "cate_no": 86, "category": ["사료"]},
            {"name": "사료-바닥어종", "cate_no": 87, "category": ["사료"]},
            {"name": "사료-거북이", "cate_no": 89, "category": ["사료"]},
            {"name": "사료-금붕어", "cate_no": 90, "category": ["사료"]},
            {"name": "사료-새우", "cate_no": 129, "category": ["사료"]},
            {"name": "사료-기타어종", "cate_no": 88, "category": ["사료"]},
            {"name": "사료-주말휴가철", "cate_no": 128, "category": ["사료"]},
            {"name": "급여용품", "cate_no": 91, "category": ["기타"]},
            {"name": "수질", "cate_no": 60, "category": ["약품"]},
            {"name": "샌드", "cate_no": 95, "category": ["바닥재"]},
            {"name": "소일", "cate_no": 97, "category": ["바닥재"]},
            {"name": "자갈", "cate_no": 98, "category": ["바닥재"]},
            {"name": "비료", "cate_no": 131, "category": ["약품"]},
            {"name": "히터", "cate_no": 62, "category": ["기타"]},
            {"name": "기포기", "cate_no": 102, "category": ["여과기"]},
            {"name": "에어부품", "cate_no": 103, "category": ["여과기"]},
            {"name": "CO2", "cate_no": 130, "category": ["기타"]},
            {"name": "조명", "cate_no": 64, "category": ["조명"]},
            {"name": "청소", "cate_no": 65, "category": ["청소"]},
            {"name": "유목", "cate_no": 67, "category": ["장식"]},
            {"name": "수석", "cate_no": 68, "category": ["장식"]},
            {"name": "장식", "cate_no": 69, "category": ["장식"]},
            {"name": "기타", "cate_no": 66, "category": ["기타"]},
        ],
    },

    "corywood": {
        "name": "Corywood",  # 코리우드
        "shop_id": 78,
        "platform": "cafe24",
        "base_url": "https://corywood.co.kr",
        # 생물 분류는 분류 목록(python -m tools.cafe24_categories)에 안 나오고 홈 메뉴에만 있다
        # 품절 상품은 목록에 가격이 표시되지 않는다
        "categories": [
            {"name": "코리도라스", "cate_no": 59, "category": ["생물"]},
            {"name": "구피", "cate_no": 62, "category": ["생물"]},
            {"name": "시클리드/라미레지", "cate_no": 64, "category": ["생물"]},
            {"name": "카라신/테트라", "cate_no": 65, "category": ["생물"]},
            {"name": "그 외", "cate_no": 60, "category": ["생물"]},
            {"name": "사료", "cate_no": 26, "category": ["사료"]},
        ],
    },

    "sulawesishrimpmart": {
        "name": "Stay Aqua Lab",  # 스테이아쿠아랩
        "shop_id": 80,
        "platform": "cafe24",
        "base_url": "https://sulawesishrimpmart.com",
        # 전체상품(66)은 아래 분류의 상위라 제외
        "categories": [
            {"name": "슬라웨시새우", "cate_no": 56, "category": ["생물"]},
            {"name": "애완크랩", "cate_no": 55, "category": ["생물"]},
            {"name": "코코넛크랩", "cate_no": 65, "category": ["생물"]},
            {"name": "관생새우", "cate_no": 57, "category": ["생물"]},
            {"name": "애완가재", "cate_no": 77, "category": ["생물"]},
            {"name": "사료", "cate_no": 23, "category": ["사료"]},
            {"name": "슬라웨시&비쉬림프첨가제", "cate_no": 44, "category": ["약품"]},
            {"name": "바닥재", "cate_no": 49, "category": ["바닥재"]},
            {"name": "측정장비&시약", "cate_no": 48, "category": ["약품"]},
            {"name": "슬라웨시새우셋팅셋트", "cate_no": 27, "category": ["기타"]},
            {"name": "슬라웨시셋팅용품", "cate_no": 43, "category": ["기타"]},
            {"name": "스펀지여과기", "cate_no": 47, "category": ["여과기"]},
            {"name": "히터", "cate_no": 51, "category": ["기타"]},
        ],
    },
}
