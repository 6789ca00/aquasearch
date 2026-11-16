import { supabase } from "@/lib/supabase";
import {
  PAGE_SIZE,
  type Product,
  type SearchOptions,
  type ShopCount,
} from "./types";

type ProductRow = Omit<Product, "shops"> & {
  shop_name: string | null;
  total_count: number;
};

type ShopRow = {
  shop_id: number;
  shop_name: string;
  product_count: number;
};

// termGroups: 묶음 안의 단어는 하나만 들어 있으면 되고, 묶음은 모두 만족해야 한다
export async function retrieve(
  termGroups: string[][],
  options: SearchOptions
) {
  const { data, error } = await supabase.rpc("search_products", {
    term_groups: termGroups,
    filter_status: options.status,
    // 빈 배열이면 필터를 적용하지 않는다
    filter_shop_ids:
      options.shopIds.length > 0 ? options.shopIds : null,
    filter_category_ids:
      options.categoryIds.length > 0 ? options.categoryIds : null,
    sort: options.sort,
    page_size: PAGE_SIZE,
    page_offset: (options.page - 1) * PAGE_SIZE,
  });

  if (error) {
    throw error;
  }

  const rows = (data ?? []) as ProductRow[];

  const products: Product[] = rows.map((row) => ({
    id: row.id,
    name: row.name,
    shop_id: row.shop_id,
    price: row.price,
    status: row.status,
    product_url: row.product_url,
    image_url: row.image_url,
    category_ids: row.category_ids ?? [],

    // 기존 프론트 구조 유지
    shops: row.shop_name === null ? null : { name: row.shop_name },
  }));

  return {
    products,
    total: rows[0]?.total_count ?? 0,
  };
}

// 검색어에 걸리는 상품이 있는 쇼핑몰 목록
export async function retrieveShops(
  termGroups: string[][]
): Promise<ShopCount[]> {
  const { data, error } = await supabase.rpc(
    "search_product_shops",
    { term_groups: termGroups }
  );

  if (error) {
    throw error;
  }

  return ((data ?? []) as ShopRow[]).map((row) => ({
    id: row.shop_id,
    name: row.shop_name,
    count: row.product_count,
  }));
}
