import { NextRequest, NextResponse } from "next/server";

import { search } from "@/lib/search/adapter";
import {
  SORTS,
  STATUSES,
  type SearchOptions,
  type Sort,
  type Status,
} from "@/lib/search/types";

const MAX_PAGE = 500;
const MAX_FILTER_IDS = 100;

// "3,5,8" → [3, 5, 8]. 숫자가 아닌 값은 버린다
function parseIds(value: string | null) {
  if (!value) {
    return [];
  }

  return value
    .split(",")
    .map(Number)
    .filter((id) => Number.isInteger(id) && id > 0)
    .slice(0, MAX_FILTER_IDS);
}

// 정해진 값이 아니면 기본값으로 바꾼다
function parseOptions(searchParams: URLSearchParams): SearchOptions {
  const page = Number(searchParams.get("page"));
  const status = searchParams.get("status");
  const sort = searchParams.get("sort");

  return {
    page:
      Number.isInteger(page) && page >= 1
        ? Math.min(page, MAX_PAGE)
        : 1,
    status: STATUSES.includes(status as Status)
      ? (status as Status)
      : null,
    shopIds: parseIds(searchParams.get("shops")),
    categoryIds: parseIds(searchParams.get("categories")),
    sort: SORTS.includes(sort as Sort) ? (sort as Sort) : "default",
  };
}

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);

  const query = searchParams.get("q")?.trim();

  if (!query) {
    return NextResponse.json({ products: [], total: 0, shops: [] });
  }

  try {
    const result = await search(query, parseOptions(searchParams));

    return NextResponse.json(result);

  } catch (error) {
    console.error("검색 오류:", error);

    return NextResponse.json(
      {
        error:
          "상품 검색 중 오류가 발생했습니다.",
      },
      { status: 500 }
    );
  }
}
