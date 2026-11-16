"use client";

import StatusFilter from "./StatusFilter";
import CheckboxFilter from "./CheckboxFilter";
import SortFilter from "./SortFilter";
import type { Sort } from "@/lib/search/types";

type StatusFilterValue = "all" | "on_sale" | "sold_out";

type FilterControlsProps = {
  statusFilter: StatusFilterValue;
  onStatusChange: (value: StatusFilterValue) => void;

  shops: string[];
  selectedShops: string[];
  onShopChange: (shops: string[]) => void;

  categories: string[];
  selectedCategories: string[];
  onCategoryChange: (categories: string[]) => void;

  sort: Sort;
  onSortChange: (sort: Sort) => void;
};

export default function FilterControls({
  statusFilter,
  onStatusChange,
  shops,
  selectedShops,
  onShopChange,
  categories,
  selectedCategories,
  onCategoryChange,
  sort,
  onSortChange,
}: FilterControlsProps) {
  return (
    <div className="result-controls">
      <StatusFilter
        value={statusFilter}
        onChange={onStatusChange}
      />

      <CheckboxFilter
        label="쇼핑몰"
        options={shops}
        selected={selectedShops}
        onApply={onShopChange}
      />

      <CheckboxFilter
        label="카테고리"
        options={categories}
        selected={selectedCategories}
        onApply={onCategoryChange}
      />

      <SortFilter
        value={sort}
        onChange={onSortChange}
      />
    </div>
  );
}
