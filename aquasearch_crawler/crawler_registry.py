from functools import partial

from crawlers.jdaqua import crawl_jdaqua
from crawlers.medifish import crawl_medifish

from platforms.cafe24 import crawl_cafe24
from platforms.durian import crawl_durian
from platforms.godomall import crawl_godomall
from platforms.imweb import crawl_imweb
from platforms.makeshop import crawl_makeshop
from platforms.monsterhouse import crawl_monsterhouse
from platforms.youngcart import crawl_youngcart
from sites import SITES


PLATFORM_CRAWLERS = {
    "cafe24": crawl_cafe24,
    "durian": crawl_durian,
    "godomall": crawl_godomall,
    "imweb": crawl_imweb,
    "makeshop": crawl_makeshop,
    "monsterhouse": crawl_monsterhouse,
    "youngcart": crawl_youngcart,
}


# 아직 공통 크롤러로 옮기지 않은 사이트별 크롤러
LEGACY_CRAWLERS = {

    "medifish": {
        "name": "MediFish",
        "crawler": crawl_medifish,
        "shop_id": 5,
        # 사이트별 크롤러는 분류를 모르므로 상품 전체에 붙일 카테고리
        "categories": ["생물"],
    },

    "jdaqua": {
        "name": "JD Aqua",
        "crawler": crawl_jdaqua,
        "shop_id": 3,
        "categories": ["생물"],
    },
}


def build_crawlers():
    crawlers = dict(LEGACY_CRAWLERS)

    for key, site in SITES.items():
        crawlers[key] = {
            "name": site["name"],
            "crawler": partial(PLATFORM_CRAWLERS[site["platform"]], site),
            "shop_id": site["shop_id"],
        }

    return dict(sorted(crawlers.items(), key=lambda item: -item[1]["shop_id"]))


CRAWLERS = build_crawlers()
