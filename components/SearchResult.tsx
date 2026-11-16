"use client";

import ProductCard from "./ProductCard";
import FilterControls from "./FilterControl/FilterControls";
import { CATEGORIES } from "@/lib/categories";
import type { Filters } from "@/app/page";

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

type SearchResultProps = {
  // 지금까지 받은 페이지의 상품 (필터와 정렬은 서버에서 적용된 상태)
  products: Product[];
  // 필터를 적용한 전체 건수
  total: number;
  // 검색 결과에 포함된 쇼핑몰 목록
  shops: string[];
  filters: Filters;
  onFiltersChange: (filters: Filters) => void;
  loading: boolean;
  loadingMore: boolean;
  onLoadMore: () => void;
  searchQuery: string;
};

export default function SearchResult({
  products,
  total,
  shops,
  filters,
  onFiltersChange,
  loading,
  loadingMore,
  onLoadMore,
  searchQuery,
}: SearchResultProps) {
  // 필터를 걸어서 0건이 된 경우에도 필터를 풀 수 있어야 한다
  const hasFilters =
    filters.status !== "all" ||
    filters.shops.length > 0 ||
    filters.categories.length > 0;

  return (
    <section className="results-section">
      <div className="results-header">
        <div className="results-title">
          <h2>검색 결과</h2>

          {!loading && (
            <p>
              '{searchQuery}' 검색 결과 ·{" "}
              {total.toLocaleString()}개
            </p>
          )}
        </div>

        {!loading && (products.length > 0 || hasFilters) && (
          <FilterControls
            statusFilter={filters.status}
            onStatusChange={(status) =>
              onFiltersChange({ ...filters, status })
            }
            shops={shops}
            selectedShops={filters.shops}
            onShopChange={(selected) =>
              onFiltersChange({ ...filters, shops: selected })
            }
            categories={CATEGORIES.map((category) => category.name)}
            selectedCategories={filters.categories}
            onCategoryChange={(selected) =>
              onFiltersChange({ ...filters, categories: selected })
            }
            sort={filters.sort}
            onSortChange={(sort) =>
              onFiltersChange({ ...filters, sort })
            }
          />
        )}
      </div>

      {loading ? (
        <p className="result-message">검색 중...</p>
      ) : products.length === 0 ? (
        <p className="result-message">
          검색 결과가 없습니다.
        </p>
      ) : (
        <>
          <div className="product-list">
            {products.map((product) => (
              <ProductCard
                key={product.id}
                product={product}
              />
            ))}
          </div>

          {products.length < total && (
            <button
              type="button"
              className="load-more-button"
              onClick={onLoadMore}
              disabled={loadingMore}
            >
              {loadingMore
                ? "불러오는 중..."
                : `더 보기 (${products.length.toLocaleString()} / ${total.toLocaleString()})`}
            </button>
          )}
        </>
      )}
    </section>
  );
}
