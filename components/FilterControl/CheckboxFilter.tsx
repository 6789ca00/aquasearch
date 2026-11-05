"use client";

import { useEffect, useState } from "react";

// 버튼을 누르면 목록을 띄우고 체크한 항목만 적용하는 필터 (쇼핑몰 / 카테고리)
type CheckboxFilterProps = {
  label: string;
  options: string[];
  selected: string[];
  onApply: (selected: string[]) => void;
};

export default function CheckboxFilter({
  label,
  options,
  selected,
  onApply,
}: CheckboxFilterProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [tempSelected, setTempSelected] =
    useState<string[]>(selected);

  // 모달이 열릴 때 현재 적용된 필터를 임시 선택 상태로 복사
  useEffect(() => {
    if (isOpen) {
      setTempSelected(selected);
    }
  }, [isOpen, selected]);

  // 모달 열기/닫기
  const handleOpen = () => {
    setIsOpen(true);
  };

  const handleClose = () => {
    setIsOpen(false);
  };

  // 항목 선택/해제
  const handleToggle = (option: string) => {
    setTempSelected((prev) => {
      if (prev.includes(option)) {
        return prev.filter((item) => item !== option);
      }

      return [...prev, option];
    });
  };

  // 전체 선택
  const handleSelectAll = () => {
    setTempSelected([]);
  };

  // 적용
  const handleApply = () => {
    onApply(tempSelected);
    setIsOpen(false);
  };

  const buttonLabel =
    selected.length === 0
      ? label
      : `${label} ${selected.length}`;

  return (
    <>
      <button
        type="button"
        className="filter-button"
        onClick={handleOpen}
      >
        {buttonLabel}
      </button>

      {isOpen && (
        <div
          className="shop-modal-overlay"
          onClick={handleClose}
        >
          <div
            className="shop-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="shop-modal-header">
              <h3>{label} 선택</h3>

              <button
                type="button"
                className="shop-modal-close"
                onClick={handleClose}
              >
                ×
              </button>
            </div>

            <div className="shop-modal-content">
              <button
                type="button"
                className={`shop-option shop-all ${
                  tempSelected.length === 0
                    ? "active"
                    : ""
                }`}
                onClick={handleSelectAll}
              >
                전체
              </button>

              {options.map((option) => (
                <label
                  key={option}
                  className="shop-option"
                >
                  <input
                    type="checkbox"
                    checked={tempSelected.includes(option)}
                    onChange={() => handleToggle(option)}
                  />

                  <span>{option}</span>
                </label>
              ))}
            </div>

            <div className="shop-modal-footer">
              <button
                type="button"
                className="shop-modal-cancel"
                onClick={handleClose}
              >
                취소
              </button>

              <button
                type="button"
                className="shop-modal-apply"
                onClick={handleApply}
              >
                적용
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}