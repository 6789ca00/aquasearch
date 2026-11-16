export type SearchItem = {
  id: number;
  name: string;
  parent_id: number | null;
};

export type Product = {
  id: number;
  name: string;
  shop_id: number;
  price: number | null;
  status: string;
  product_url: string;
  image_url: string | null;
  category_ids: number[];

  shops: {
    name: string;
  } | null;
};

export const SORTS = ["default", "price_asc", "price_desc"] as const;

export type Sort = (typeof SORTS)[number];

export const STATUSES = ["on_sale", "sold_out"] as const;

export type Status = (typeof STATUSES)[number];

export const PAGE_SIZE = 80;

export type SearchOptions = {
  // 1부터 시작
  page: number;
  status: Status | null;
  shopIds: number[];
  categoryIds: number[];
  sort: Sort;
};

// 검색 결과에 걸린 쇼핑몰과 그 상품 수 (쇼핑몰 필터용)
export type ShopCount = {
  id: number;
  name: string;
  count: number;
};

export type SearchResult = {
  products: Product[];
  // 필터를 적용한 전체 건수 (페이지를 나누기 전)
  total: number;
  // 첫 페이지에서만 내려준다
  shops?: ShopCount[];
};
