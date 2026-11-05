"use client";

import StatusFilter from "./StatusFilter";
import CheckboxFilter from "./CheckboxFilter";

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
    </div>
  );
}
