import { normalize } from "./normalize";
import { resolveExact, resolveTypo } from "./dictionary";
import { isProductWord, correctTypo } from "./vocabulary";
import { retrieve, retrieveShops } from "./retrieve";
import type { SearchOptions, SearchResult } from "./types";

// 지나치게 긴 검색어로 무거운 쿼리가 만들어지지 않게 자른다
const MAX_QUERY_LENGTH = 50;
const MAX_WORDS = 5;

// 단어 하나를 실제로 검색할 이름들로 바꾼다
async function toSearchTerms(word: string) {
  // 1. 사전에 그대로 있으면 이름 + 별명 + 하위 항목으로 넓힌다
  const exact = await resolveExact(word);

  if (exact) {
    return exact;
  }

  // 2. 상품명에 그대로 나오는 단어면 고치지 않는다
  if (await isProductWord(word)) {
    return [word];
  }

  // 3. 사전 단어의 오타
  const typo = await resolveTypo(word);

  if (typo) {
    return typo;
  }

  // 4. 상품명 단어의 오타. 못 찾으면 입력한 그대로
  const corrections = await correctTypo(word);

  return corrections.length > 0 ? corrections : [word];
}

// 검색어를 DB 에 넘길 단어 묶음으로 바꾼다
async function toTermGroups(query: string) {
  const whole = normalize(query);

  if (!whole) {
    return [];
  }

  // "카디널 테트라"처럼 띄어 쓴 이름이 사전에 통째로 있으면 그걸 쓴다
  const wholeTerms = await resolveExact(whole);

  if (wholeTerms) {
    return [wholeTerms];
  }

  // 아니면 단어마다 따로 찾고, 모든 단어가 들어간 상품만
  const words = query
    .split(/\s+/)
    .map(normalize)
    .filter(Boolean)
    .slice(0, MAX_WORDS);

  return Promise.all(words.map(toSearchTerms));
}

export async function search(
  query: string,
  options: SearchOptions
): Promise<SearchResult> {
  const termGroups = await toTermGroups(
    query.slice(0, MAX_QUERY_LENGTH)
  );

  if (termGroups.length === 0) {
    return { products: [], total: 0, shops: [] };
  }

  // 쇼핑몰 목록은 필터를 바꿔도 같으므로 첫 페이지에서만 가져온다
  const [page, shops] = await Promise.all([
    retrieve(termGroups, options),
    options.page === 1 ? retrieveShops(termGroups) : undefined,
  ]);

  return { ...page, shops };
}
