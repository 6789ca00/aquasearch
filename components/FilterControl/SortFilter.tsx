"use client";

import { useState } from "react";
import type { Sort } from "@/lib/search/types";

type SortFilterProps = {
    value: Sort;
    onChange: (value: Sort) => void;
};

const OPTIONS: { value: Sort; label: string }[] = [
    // 판매중인 상품 먼저, 그 안에서 가격 낮은순
    { value: "default", label: "기본순" },
    { value: "price_asc", label: "가격 낮은순" },
    { value: "price_desc", label: "가격 높은순" },
];

export default function SortFilter({
    value,
    onChange,
}: SortFilterProps) {
    const [isOpen, setIsOpen] = useState(false);

    const selectedOption = OPTIONS.find(
        (option) => option.value === value
    );

    const handleSelect = (newValue: Sort) => {
        onChange(newValue);
        setIsOpen(false);
    };

    return (
        <div className="filter-wrapper">
            <button
                type="button"
                className="filter-button"
                onClick={() => setIsOpen((prev) => !prev)}
            >
                {selectedOption?.label ?? "기본순"} ▾
            </button>

            {isOpen && (
                <div className="filter-dropdown">
                    {OPTIONS.map((option) => (
                        <button
                            key={option.value}
                            type="button"
                            className={`filter-option ${value === option.value ? "active" : ""
                                }`}
                            onClick={() => handleSelect(option.value)}
                        >
                            {option.label}
                        </button>
                    ))}
                </div>
            )}
        </div>
    );
}
