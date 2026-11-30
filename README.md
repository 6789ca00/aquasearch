# AquaSearch

여러 수족관 쇼핑몰에 흩어진 상품을 한 번에 검색하고 가격을 비교하는 서비스입니다.

관상어 쇼핑몰은 대부분 소규모이고, 같은 물고기를 쇼핑몰마다 다르게 적습니다(카디널 테트라 / 카디날테트라 / 카디날). 그래서 가격을 비교하려면 쇼핑몰을 하나씩 열어 이름을 바꿔 가며 검색해야 했습니다. AquaSearch는 쇼핑몰 73곳의 상품을 수집해 한 DB에 모으고, 별명과 오타를 흡수하는 검색으로 이 문제를 풉니다.

| | |
|---|---|
| 수집 대상 | 쇼핑몰 73곳 (쇼핑몰 플랫폼 6종 + 사이트별 크롤러 2개), 쇼핑몰 분류 756개 |
| 웹 | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS 4 |
| DB | Supabase (PostgreSQL, pg_trgm, RPC 함수) |
| 크롤러 | Python, httpx, BeautifulSoup, Playwright(일부 사이트) |

## 목차

- [주요 기능](#주요-기능)
- [전체 구조](#전체-구조)
- [크롤링](#크롤링)
- [검색](#검색)
- [데이터 모델](#데이터-모델)
- [문제와 해결](#문제와-해결)
- [개발 과정](#개발-과정)
- [실행 방법](#실행-방법)
- [폴더 구조](#폴더-구조)

## 주요 기능

- **통합 검색**: 쇼핑몰 73곳의 상품을 이름으로 한 번에 검색
- **별명 사전**: 검색어가 사전에 있으면 정식 이름, 별명, 하위 품종까지 넓혀서 검색 (예: `구피` → 구피의 모든 품종)
- **오타 보정**: 한글을 자모로 풀어 한 글자 차이까지 보정 (예: `몽크호사` → `몽크호샤`)
- **필터와 정렬**: 판매 상태, 쇼핑몰, 카테고리 10종, 가격순. 모두 DB에서 처리
- **페이지 나누기**: 80개씩 불러오는 "더 보기"
- **자동 정리**: 7일 넘게 수집되지 않은 상품은 쇼핑몰에서 내려간 것으로 보고 삭제

## 전체 구조

크롤러와 웹은 서로를 모르고, Supabase DB만 공유합니다. 크롤러는 쓰기 권한(`service_role`)으로 상품을 넣고, 웹은 읽기 권한(`anon`)으로 RPC 함수만 호출합니다.

```mermaid
flowchart LR
    subgraph shops["수족관 쇼핑몰 73곳"]
        direction TB
        S1["Cafe24 49곳"]
        S2["고도몰 10곳"]
        S3["아임웹 · 메이크샵 · 영카트 · 두리안 12곳"]
        S4["사이트별 크롤러 2곳"]
    end

    subgraph crawler["크롤러 (Python)"]
        direction TB
        C1["수집<br/>플랫폼별 파서"]
        C2["정제<br/>normalize"]
        C3["검증<br/>validate"]
        C4["저장<br/>upsert"]
        C1 --> C2 --> C3 --> C4
    end

    subgraph db["Supabase (PostgreSQL)"]
        direction TB
        D1[("shop_products<br/>name_norm + trgm 인덱스")]
        D2[("search_items<br/>search_aliases")]
        D3[("product_tokens<br/>materialized view")]
        D4["RPC 함수<br/>search_products 외"]
    end

    subgraph web["웹 (Next.js)"]
        direction TB
        W1["검색 화면<br/>app/page.tsx"]
        W2["API<br/>/api/search"]
        W3["검색 어댑터<br/>lib/search"]
        W1 --> W2 --> W3
    end

    shops -- "HTML" --> C1
    C4 -- "upsert" --> D1
    D1 -. "크롤링 후 갱신" .-> D3
    W3 -- "사전 · 단어 목록 읽기" --> D2
    W3 -- "rpc" --> D4
    D4 --> D1
```

## 크롤링

### 설계: 사이트가 아니라 플랫폼 단위로

처음에는 쇼핑몰마다 크롤러 파일을 하나씩 만들었습니다. 13곳쯤에서 같은 코드가 반복된다는 것이 분명해졌고, 대상 쇼핑몰의 홈페이지 HTML을 조사해 보니 대부분이 쇼핑몰 플랫폼 6종 위에서 돌아가고 있었습니다.

그래서 **플랫폼마다 크롤러 하나**를 만들고, 쇼핑몰은 설정(`sites.py`)으로만 추가하도록 바꿨습니다. 새 쇼핑몰을 추가할 때 코드를 쓰지 않고 주소와 분류 번호만 적으면 됩니다.

| 플랫폼 | 쇼핑몰 수 | 상품을 찾는 방법 |
|---|---|---|
| Cafe24 | 49 | `li[id^="anchorBoxId_"]` 목록 칸 (구형 스킨은 별도 선택자) |
| 고도몰 | 10 | `goods_view.php?goodsNo=` 링크 (구버전 경로와 EUC-KR 지원) |
| 아임웹 | 5 | 목록 페이지에 들어 있는 상품 데이터 |
| 메이크샵 | 4 | 상품 상세 링크 |
| 영카트 | 2 | 상품 상세 링크 |
| 두리안 | 1 | 상품 상세 링크 |
| 사이트별 크롤러 | 2 | Playwright (브라우저가 필요한 사이트) |

플랫폼 모듈이 구현할 것은 두 가지뿐입니다.

- `category_page_url(site, category, page_number)`: 분류의 n번째 페이지 주소
- `parse_list_page(html, site, page_url)`: 목록 HTML → `{상품 번호: 상품}`

페이지 넘기기, 재시도, 중복 제거, 분류 합치기는 공통 모듈(`platforms/base.py`)이 맡습니다.

### 수집 흐름

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 운영자
    participant Main as main.py
    participant Reg as crawler_registry
    participant Plat as 플랫폼 크롤러<br/>(cafe24 · godomall …)
    participant Shop as 쇼핑몰
    participant Com as common<br/>(normalize · validate · upsert)
    participant DB as Supabase

    Dev->>Main: python main.py all
    Main->>Reg: CRAWLERS 조회
    Reg-->>Main: 쇼핑몰별 크롤러 (sites.py 설정을 묶은 함수)

    loop 쇼핑몰마다 (실패해도 다음 쇼핑몰 계속)
        Main->>Plat: crawler()
        loop 쇼핑몰 분류마다
            loop 1페이지부터, 새 상품이 없을 때까지
                Plat->>Shop: GET 목록 페이지 (0.5초 간격, 3회 재시도)
                Shop-->>Plat: HTML
                Plat->>Plat: parse_list_page → 이름 · 가격 · 품절 · 이미지
                Plat->>Plat: 상품 번호로 중복 제거, 분류 합치기
            end
        end
        Plat-->>Main: 상품 목록

        Main->>Com: normalize_products (가격 문자열 → 정수)
        Main->>Com: validate_products
        Com-->>Main: 정상 / 오류 / 경고
        Main->>Com: upsert_products (정상 상품만)
        Com->>DB: categories 조회 (이름 → id)
        Com->>DB: shop_products upsert<br/>기준: (shop_id, product_url)
        Note over DB: name_norm 은 생성 열이라<br/>저장할 때 자동으로 채워진다
    end

    Main->>DB: rpc delete_stale_products(7일, 실패한 쇼핑몰 제외)
    Main->>DB: rpc refresh_product_tokens()
    Note over DB: 검색 오타 보정에 쓰는<br/>단어 목록을 새로 만든다
```

### 크롤러 구조

크롤러는 클래스 없이 함수와 설정으로 짰습니다. 아래 그림은 모듈을 클래스처럼 그린 것으로, `PlatformParser`는 실제 클래스가 아니라 각 플랫폼 모듈이 지키는 함수 규약입니다.

```mermaid
classDiagram
    direction LR

    class main {
        <<module>>
        STALE_DAYS = 7
        run_pipeline(shop_key)
        clean_up(failed)
        main()
    }

    class crawler_registry {
        <<module>>
        PLATFORM_CRAWLERS
        LEGACY_CRAWLERS
        CRAWLERS
        build_crawlers()
    }

    class SiteConfig {
        <<sites.py 항목>>
        name
        shop_id
        platform
        base_url
        categories : SiteCategory[]
        encoding
        legacy
        https_images
        name_selector
        price_selector
    }

    class SiteCategory {
        name
        cate_no 또는 code 또는 path
        category : string[]
    }

    class PlatformParser {
        <<함수 규약>>
        category_page_url(site, category, page_number) url
        parse_list_page(html, site, page_url) dict
    }

    class base {
        <<module>>
        REQUEST_DELAY = 0.5
        MAX_RETRIES = 3
        MAX_PAGES = 300
        fetch(client, url, encoding)
        parse_number(text)
        parse_linked_products(html, page_url, link_pattern, make_product_url)
        add_page_products(products, page_products, category)
        crawl_category(...)
        crawl_site(site, page_url, parse_page)
    }

    class cafe24 {
        <<module>>
        parse_name() parse_price()
        parse_sold_out() parse_image()
        crawl_cafe24(site)
        fetch_categories(base_url)
    }
    class godomall {
        <<module>>
        crawl_godomall(site)
    }
    class imweb {
        <<module>>
        crawl_imweb(site)
    }
    class makeshop {
        <<module>>
        crawl_makeshop(site)
    }
    class youngcart {
        <<module>>
        crawl_youngcart(site)
    }
    class durian {
        <<module>>
        crawl_durian(site)
    }

    class RawProduct {
        name
        status : on_sale 또는 sold_out
        price
        product_url
        image_url
        categories : string[]
    }

    class normalize {
        <<module>>
        normalize_price(price)
        normalize_products(products)
    }
    class validate {
        <<module>>
        VALID_STATUSES
        validate_products(products) valid, invalid, warnings
    }
    class upsert {
        <<module>>
        fetch_category_ids(supabase)
        upsert_products(supabase, shop_id, products)
    }

    main --> crawler_registry : CRAWLERS
    main --> normalize
    main --> validate
    main --> upsert
    crawler_registry --> SiteConfig : SITES
    SiteConfig "1" *-- "1..*" SiteCategory
    crawler_registry --> PlatformParser : platform 으로 선택

    PlatformParser <|.. cafe24
    PlatformParser <|.. godomall
    PlatformParser <|.. imweb
    PlatformParser <|.. makeshop
    PlatformParser <|.. youngcart
    PlatformParser <|.. durian

    godomall --> base : crawl_site
    imweb --> base : crawl_site
    makeshop --> base : crawl_site
    youngcart --> base : crawl_site
    durian --> base : crawl_site
    cafe24 --> base : add_page_products

    PlatformParser ..> RawProduct : 만든다
    upsert ..> RawProduct : 저장한다
```

## 검색

### 검색어가 DB 조건이 되기까지

검색의 핵심은 사용자가 입력한 문자열을 **단어 묶음(term groups)** 으로 바꾸는 것입니다. 묶음 안의 단어는 하나만 맞으면 되고(OR), 묶음은 모두 맞아야 합니다(AND).

```
"카디날 알비노"
  → [["카디널테트라", "카디널", "카디날"], ["알비노"]]
  → name_norm LIKE ANY ('{%카디널테트라%,%카디널%,%카디날%}')
    AND name_norm LIKE ANY ('{%알비노%}')
```

단어 하나는 아래 순서로 처리합니다. 앞 단계에서 찾으면 뒤 단계는 보지 않습니다.

```mermaid
flowchart TD
    A["검색어 입력"] --> B["정규화<br/>소문자 + 한글 · 영문 · 숫자만"]
    B --> C{"검색어 전체가<br/>사전에 있는가?"}
    C -- "예 (카디널 테트라)" --> X["이름 + 별명 + 하위 항목으로 확장"]
    C -- "아니오" --> D["공백으로 나눠 단어마다 처리<br/>(최대 5단어)"]
    D --> E{"1. 사전에<br/>그대로 있는가?"}
    E -- "예" --> X
    E -- "아니오" --> F{"2. 상품명에 실제로<br/>나오는 단어인가?"}
    F -- "예" --> Y["고치지 않고 그대로 검색"]
    F -- "아니오" --> G{"3. 사전 단어와<br/>자모 하나 차이인가?"}
    G -- "예" --> X
    G -- "아니오" --> H{"4. 상품명 단어와<br/>자모 하나 차이인가?"}
    H -- "예" --> Z["보정한 단어로 검색 (최대 5개)"]
    H -- "아니오" --> Y
    X --> R["단어 묶음"]
    Y --> R
    Z --> R
    R --> Q["search_products RPC"]
```

2번이 3번보다 앞에 있는 이유는, 실제로 팔리는 상품 이름을 사전의 다른 단어로 잘못 고치는 일을 막기 위해서입니다.

### 검색 요청 흐름

```mermaid
sequenceDiagram
    autonumber
    actor User as 사용자
    participant Page as 검색 화면<br/>app/page.tsx
    participant API as /api/search<br/>route.ts
    participant Ad as adapter.ts
    participant Dic as dictionary.ts<br/>(5분 캐시)
    participant Voc as vocabulary.ts<br/>(1시간 캐시)
    participant Ret as retrieve.ts
    participant DB as Supabase

    User->>Page: "카디날 알비노" 검색
    Page->>API: GET /api/search?q=…&page=1&sort=default
    API->>API: parseOptions<br/>(허용된 값이 아니면 기본값, 개수 제한)
    API->>Ad: search(query, options)

    Ad->>Dic: resolveExact(검색어 전체)
    opt 캐시가 없거나 만료
        Dic->>DB: search_items, search_aliases 전체 읽기
        DB-->>Dic: 이름 · 별명 · 상하위 관계
    end
    Dic-->>Ad: null (통째로는 사전에 없음)

    par 단어마다
        Ad->>Dic: resolveExact("카디날")
        Dic-->>Ad: [카디널테트라, 카디널, 카디날]
    and
        Ad->>Dic: resolveExact("알비노")
        Dic-->>Ad: null
        Ad->>Voc: isProductWord("알비노")
        opt 캐시가 없거나 만료
            Voc->>DB: rpc search_vocabulary()
            DB-->>Voc: 쇼핑몰 2곳 이상에서 쓰는 단어
        end
        Voc-->>Ad: true → 그대로 사용
    end

    par 상품 한 페이지
        Ad->>Ret: retrieve(termGroups, options)
        Ret->>DB: rpc search_products(term_groups, 필터, 정렬, 80, offset)
        Note over DB: trgm 인덱스로 부분 일치<br/>필터 · 정렬 · 페이지 · 전체 건수를 한 번에
        DB-->>Ret: 상품 80개 + total_count
    and 첫 페이지일 때만
        Ad->>Ret: retrieveShops(termGroups)
        Ret->>DB: rpc search_product_shops(term_groups)
        DB-->>Ret: 쇼핑몰별 상품 수
    end

    Ret-->>Ad: products, total, shops
    Ad-->>API: SearchResult
    API-->>Page: JSON
    Page-->>User: 상품 카드 + 필터 + "더 보기"

    User->>Page: 필터 변경 / 더 보기
    Page->>API: GET /api/search?q=…&status=on_sale&shops=3,5&page=2
    Note over Page: 요청마다 번호를 매겨<br/>늦게 도착한 이전 응답은 버린다
```

### 검색 코드 구조

```mermaid
classDiagram
    direction LR

    class Home {
        <<React component>>
        products : Product[]
        filters : Filters
        page : number
        latestRequest : ref
        fetchPage(query, filters, page, shopList)
        handleSearch()
        handleFiltersChange(filters)
        handleLoadMore()
    }

    class Filters {
        status : all | on_sale | sold_out
        shops : string[]
        categories : string[]
        sort : Sort
    }

    class SearchRoute {
        <<API route>>
        MAX_PAGE = 500
        MAX_FILTER_IDS = 100
        GET(request)
        parseOptions(searchParams) SearchOptions
        parseIds(value) number[]
    }

    class Adapter {
        <<lib/search/adapter.ts>>
        MAX_QUERY_LENGTH = 50
        MAX_WORDS = 5
        search(query, options) SearchResult
        toTermGroups(query) string[][]
        toSearchTerms(word) string[]
    }

    class Normalize {
        <<lib/search/normalize.ts>>
        MIN_FUZZY_JAMO = 5
        normalize(text) string
        toJamo(text) string
        isJamoTypo(jamoA, jamoB) boolean
    }

    class DictionaryModule {
        <<lib/search/dictionary.ts>>
        CACHE_MS = 5분
        loadDictionary() Dictionary
        expand(dictionary, itemIds, word) string[]
        resolveExact(word) string[] | null
        resolveTypo(word) string[] | null
    }

    class Dictionary {
        itemIdsByTerm : Map~string, number[]~
        termJamos : [string, string][]
        termsByItemId : Map~number, string[]~
        childIdsByItemId : Map~number, number[]~
    }

    class VocabularyModule {
        <<lib/search/vocabulary.ts>>
        CACHE_MS = 1시간
        MAX_CORRECTIONS = 5
        loadVocabulary() Vocabulary
        isProductWord(word) boolean
        correctTypo(word) string[]
    }

    class Vocabulary {
        tokens : Set~string~
        tokenJamos : [string, string][]
    }

    class Retrieve {
        <<lib/search/retrieve.ts>>
        retrieve(termGroups, options)
        retrieveShops(termGroups) ShopCount[]
    }

    class SearchOptions {
        page : number
        status : Status | null
        shopIds : number[]
        categoryIds : number[]
        sort : Sort
    }

    class SearchResult {
        products : Product[]
        total : number
        shops? : ShopCount[]
    }

    class Product {
        id : number
        name : string
        shop_id : number
        price : number | null
        status : string
        product_url : string
        image_url : string | null
        category_ids : number[]
        shops : name
    }

    class ShopCount {
        id : number
        name : string
        count : number
    }

    class SupabaseRPC {
        <<PostgreSQL 함수>>
        search_condition(term_groups) text
        search_products(term_groups, 필터, sort, page_size, page_offset)
        search_product_shops(term_groups)
        search_vocabulary() text[]
    }

    Home --> Filters
    Home ..> SearchRoute : fetch
    SearchRoute --> Adapter : search()
    SearchRoute ..> SearchOptions : 만든다
    Adapter --> Normalize
    Adapter --> DictionaryModule
    Adapter --> VocabularyModule
    Adapter --> Retrieve
    Adapter ..> SearchResult : 돌려준다
    DictionaryModule --> Normalize
    VocabularyModule --> Normalize
    DictionaryModule *-- Dictionary : 메모리 캐시
    VocabularyModule *-- Vocabulary : 메모리 캐시
    Retrieve ..> SearchOptions
    Retrieve --> SupabaseRPC : rpc
    VocabularyModule --> SupabaseRPC : rpc
    SearchResult *-- "0..*" Product
    SearchResult *-- "0..*" ShopCount
```

## 데이터 모델

검색에 쓰이는 테이블만 그렸습니다.

```mermaid
erDiagram
    shops ||--o{ shop_products : "판매"
    categories }o--o{ shop_products : "category_ids 배열"
    search_items ||--o{ search_aliases : "별명"
    search_items ||--o{ search_items : "parent_id (하위 품종)"
    shop_products ||..o{ product_tokens : "상품명에서 단어 추출"

    shops {
        bigint id PK
        text name
        text url UK
        text address
    }

    shop_products {
        bigint id PK
        bigint shop_id FK
        text name
        text name_norm "생성 열, trgm 인덱스"
        text status "on_sale 또는 sold_out"
        bigint price "가격 문의 상품은 NULL"
        text product_url "shop_id 와 묶어 UNIQUE"
        text image_url
        bigint_array category_ids "GIN 인덱스"
        timestamptz last_crawled_at
    }

    categories {
        bigint id PK
        text name "생물 수조 사료 등 10종"
        bigint parent_id FK
    }

    search_items {
        bigint id PK
        text name "정식 이름"
        bigint parent_id FK
    }

    search_aliases {
        bigint search_item_id FK
        text alias
    }

    product_tokens {
        text token "materialized view"
        bigint shops "이 단어를 쓰는 쇼핑몰 수"
    }
```

| RPC 함수 | 호출 주체 | 하는 일 |
|---|---|---|
| `search_products` | 웹 (`anon`) | 단어 묶음 + 필터 + 정렬 + 페이지로 상품 조회, 전체 건수 포함 |
| `search_product_shops` | 웹 (`anon`) | 검색어에 걸리는 쇼핑몰과 상품 수 |
| `search_vocabulary` | 웹 (`anon`) | 쇼핑몰 2곳 이상에서 쓰는 단어 목록 |
| `delete_stale_products` | 크롤러 (`service_role` 전용) | 오래 수집되지 않은 상품 삭제 |
| `refresh_product_tokens` | 크롤러 (`service_role` 전용) | 단어 목록 새로 만들기 |

## 문제와 해결

### 1. 쇼핑몰마다 크롤러를 만들면 끝이 없다

쇼핑몰 13곳까지는 사이트별로 크롤러를 만들었지만, 대상이 70곳을 넘자 유지할 수 없었습니다. 홈페이지 HTML로 플랫폼을 판별해 보니 6종으로 묶였고, 플랫폼별 공통 크롤러 + 설정 파일 구조로 바꿨습니다. 같은 플랫폼 안에서도 스킨에 따라 달라지는 부분(품절 표시, 가격 위치, EUC-KR 인코딩, 구버전 경로)은 설정의 선택 항목으로 처리했습니다.

### 2. 목록 페이지의 가격은 생각보다 지저분하다

- 정가와 할인가가 같이 있다 → 취소선(`<s>`, `line-through`)이 아닌 마지막 금액을 사용
- `1쌍 15000원`, `1만5천원` → "원"이 붙은 금액을 먼저 찾고 만/천 단위를 해석
- 적립금, 할인율(%)이 가격 영역에 섞여 있다 → 해당 글줄 제외
- "가격 문의" 상품에 `1111111111`을 넣어 둔 쇼핑몰 → 1억 원 이상은 가격 없음으로 처리

이런 규칙은 실제 쇼핑몰 HTML을 fixture로 저장해 두고 테스트로 고정했습니다.

### 3. 한글 오타는 글자 단위로 비교하면 안 된다

`카디날`과 `카디널`은 글자로는 1/3이 다르지만 자모로는 `ㅏ`와 `ㅓ` 하나 차이입니다. 그래서 한글을 초성·중성·종성으로 풀고 편집 거리 1 이하를 오타로 봅니다. 다만 짧은 단어는 자모 하나만 달라도 전혀 다른 말이 되므로(`구피` ↔ `구미`), 자모 5개 미만은 보정하지 않습니다.

### 4. 부분 일치 검색을 인덱스로

상품명은 `[특가] 카디널 테트라 (10마리)`처럼 띄어쓰기와 기호가 제각각입니다. 소문자로 바꾸고 한글·영문·숫자만 남긴 `name_norm`을 생성 열로 두고 `pg_trgm` GIN 인덱스를 걸어, `LIKE '%카디널%'`가 인덱스를 타게 했습니다. 생성 열이라 크롤러는 이 열을 몰라도 됩니다.

검색 조건은 PL/pgSQL에서 문자열로 조립해 `EXECUTE`합니다. 패턴 배열이 상수로 들어가야 플래너가 trgm 인덱스를 고르기 때문입니다. 값은 `format('%L')`로 넣고, 함수 안에서 한 번 더 정규화하고 개수를 제한해 API를 거치지 않은 직접 호출에도 안전하게 했습니다.

### 5. 필터와 정렬을 브라우저에서 DB로

처음에는 검색 결과 전체를 내려받아 브라우저에서 필터링했습니다. 상품이 늘면서 한 검색어에 수천 건이 걸리자, 필터·정렬·페이지를 모두 `search_products` 안으로 옮기고 `count(*) OVER ()`로 전체 건수를 같이 받게 했습니다. 정렬은 마지막에 `id`를 붙여 순서를 고정해야 페이지 사이에 상품이 겹치거나 빠지지 않습니다.

### 6. 사라진 상품과 실패한 수집을 구분하기

쇼핑몰에서 내려간 상품은 크롤러에 다시 잡히지 않으므로 `last_crawled_at`이 7일 넘게 그대로면 삭제합니다. 그런데 쇼핑몰 접속이 안 돼서 수집에 실패한 경우에도 같은 일이 벌어지므로, 그날 실패한 쇼핑몰은 삭제 대상에서 뺍니다.

## 개발 과정

| 시기 | 내용 |
|---|---|
| 2026-08 | 프로젝트 시작, DB 스키마 초안 (쇼핑몰 · 상품 · 카테고리) |
| 2026-09 | MVP: 쇼핑몰별 크롤러, 검색 화면, 판매 상태 · 쇼핑몰 필터 |
| 2026-10 | 검색 로직을 API 라우트에서 `lib/search`로 분리 |
| 2026-11 초 | 플랫폼 공통 크롤러로 전환 (쇼핑몰 13곳 → 73곳), 상품 카테고리 10종과 카테고리 필터 |
| 2026-11 중 | 검색 어댑터: 별명 사전, 자모 오타 보정, trgm 인덱스, DB 필터 · 정렬 · 페이지 나누기 |

## 실행 방법

### 웹

```bash
npm install
```

`.env.example`을 `.env.local`로 복사하고 Supabase 주소와 공개(anon) 키를 넣습니다.

```bash
cp .env.example .env.local
```

```bash
npm run dev
```

DB 스키마는 `supabase/migrations/`에 있습니다.

### 크롤러

크롤러는 `aquasearch_crawler/`에 있습니다. 구조는 위 [크롤링](#크롤링) 항목을 참고하세요.

```bash
cd aquasearch_crawler
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

`deploy/env.example`을 참고해 `.env`에 `SUPABASE_URL`과 쓰기 권한 키(`SUPABASE_KEY`)를 넣습니다. 메일 보고 설정은 선택입니다.

```bash
python main.py healingaqua
```

```bash
python main.py all
```

파서 테스트는 저장해 둔 실제 쇼핑몰 HTML로 돌아가며, 네트워크나 DB 없이 실행됩니다.

```bash
python -m unittest discover -t . -s tests
```

## 폴더 구조

```
app/
  page.tsx                 검색 화면 (상태 관리, 요청)
  api/search/route.ts      검색 API (입력 검증)
components/                검색창, 결과 목록, 상품 카드, 필터
lib/search/
  adapter.ts               검색어 → 단어 묶음 → 결과
  dictionary.ts            별명 사전 (search_items, search_aliases)
  vocabulary.ts            상품명 단어 목록 (product_tokens)
  normalize.ts             정규화, 자모 분해, 오타 판정
  retrieve.ts              Supabase RPC 호출
  types.ts                 공용 타입
supabase/migrations/       테이블, 인덱스, RPC 함수

aquasearch_crawler/        크롤러 (Python)
  main.py                  수집 → 정제 → 검증 → 저장 → 정리
  sites.py                 쇼핑몰 설정 71곳
  crawler_registry.py      설정과 플랫폼 크롤러 연결
  platforms/               플랫폼 공통 크롤러 6종 + base
  crawlers/                사이트별 크롤러
  common/                  normalize, validate, upsert
  tests/                   실제 HTML fixture 기반 파서 테스트
  tools/                   분류 조사, 주소 이전, 쇼핑몰별 실제 수집 확인(live_check)
```
