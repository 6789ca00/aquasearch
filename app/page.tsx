"use client";

import { useRef, useState } from "react";
import SearchBar from "@/components/SearchBar";
import SearchResult from "@/components/SearchResult";
import { CATEGORIES } from "@/lib/categories";
import type { ShopCount, Sort } from "@/lib/search/types";

type Product = {
  id: number;
  name: string;
  price: number | null;
  status: "on_sale" | "sold_out";
  product_url: string;
  image_url: string;
  category_ids: number[];
  shops: {
    name: string;
  };
};

type SearchResponse = {
  products: Product[];
  total: number;
  // 첫 페이지에서만 온다
  shops?: ShopCount[];
};

// 필터와 정렬 (쇼핑몰 / 카테고리는 이름으로 들고 있다가 요청할 때 id 로 바꾼다)
export type Filters = {
  status: "all" | "on_sale" | "sold_out";
  shops: string[];
  categories: string[];
  sort: Sort;
};

const DEFAULT_FILTERS: Filters = {
  status: "all",
  shops: [],
  categories: [],
  sort: "default",
};

export default function Home() {
  const [search, setSearch] = useState("");
  const [searchedQuery, setSearchedQuery] = useState("");
  const [filters, setFilters] = useState<Filters>(DEFAULT_FILTERS);
  const [products, setProducts] = useState<Product[]>([]);
  const [total, setTotal] = useState(0);
  const [shops, setShops] = useState<ShopCount[]>([]);
  const [page, setPage] = useState(1);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);

  // 늦게 도착한 이전 요청의 응답은 버린다
  const latestRequest = useRef(0);

  const fetchPage = async (
    query: string,
    nextFilters: Filters,
    nextPage: number,
    // 새 검색이면 쇼핑몰 목록이 아직 없으므로 따로 받는다
    shopList: ShopCount[]
  ) => {
    const requestId = ++latestRequest.current;

    const params = new URLSearchParams({
      q: query,
      page: String(nextPage),
      sort: nextFilters.sort,
    });

    if (nextFilters.status !== "all") {
      params.set("status", nextFilters.status);
    }

    const shopIds = shopList
      .filter((shop) => nextFilters.shops.includes(shop.name))
      .map((shop) => shop.id);

    if (shopIds.length > 0) {
      params.set("shops", shopIds.join(","));
    }

    const categoryIds = CATEGORIES
      .filter((category) =>
        nextFilters.categories.includes(category.name)
      )
      .map((category) => category.id);

    if (categoryIds.length > 0) {
      params.set("categories", categoryIds.join(","));
    }

    if (nextPage === 1) {
      setLoading(true);
    } else {
      setLoadingMore(true);
    }

    try {
      const response = await fetch(`/api/search?${params}`);

      if (!response.ok) {
        throw new Error("검색 요청에 실패했습니다.");
      }

      const data: SearchResponse = await response.json();

      if (requestId !== latestRequest.current) {
        return;
      }

      // 첫 페이지면 바꾸고, 다음 페이지면 뒤에 붙인다
      setProducts((prev) =>
        nextPage === 1 ? data.products : [...prev, ...data.products]
      );
      setTotal(data.total);
      setPage(nextPage);

      if (data.shops) {
        setShops(data.shops);
      }
    } catch (error) {
      if (requestId !== latestRequest.current) {
        return;
      }

      console.error("검색 오류:", error);

      if (nextPage === 1) {
        setProducts([]);
        setTotal(0);
      }
    } finally {
      if (requestId === latestRequest.current) {
        setLoading(false);
        setLoadingMore(false);
      }
    }
  };

  // 새 검색: 필터를 처음 상태로 되돌린다
  const handleSearch = () => {
    const query = search.trim();

    if (!query) {
      return;
    }

    setSearchedQuery(query);
    setSearched(true);
    setFilters(DEFAULT_FILTERS);
    setShops([]);

    fetchPage(query, DEFAULT_FILTERS, 1, []);
  };

  // 필터나 정렬이 바뀌면 첫 페이지부터 다시 받는다
  const handleFiltersChange = (nextFilters: Filters) => {
    setFilters(nextFilters);

    fetchPage(searchedQuery, nextFilters, 1, shops);
  };

  const handleLoadMore = () => {
    fetchPage(searchedQuery, filters, page + 1, shops);
  };

  return (
    <main className="container">
      <header className="header">
        <h1>AquaSearch</h1>
        <p>수족관 상품을 한 곳에서 검색하세요.</p>
      </header>

      <section className="search-section">
        <SearchBar
          value={search}
          onChange={setSearch}
          onSearch={handleSearch}
        />
      </section>

      {searched && (
        <SearchResult
          products={products}
          total={total}
          shops={shops.map((shop) => shop.name)}
          filters={filters}
          onFiltersChange={handleFiltersChange}
          loading={loading}
          loadingMore={loadingMore}
          onLoadMore={handleLoadMore}
          searchQuery={searchedQuery}
        />
      )}
    </main>
  );
}
