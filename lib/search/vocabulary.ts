import { supabase } from "@/lib/supabase";
import { toJamo, isJamoTypo } from "./normalize";

// 상품명에 실제로 나오는 단어 목록 (product_tokens). 크롤링 때만 바뀐다
type Vocabulary = {
  tokens: Set<string>;
  // 오타 비교용: [단어, 그 자모]
  tokenJamos: [string, string][];
};

const CACHE_MS = 60 * 60 * 1000;
const MAX_CORRECTIONS = 5;

let cache: { loadedAt: number; vocabulary: Vocabulary } | null = null;

async function loadVocabulary(): Promise<Vocabulary> {
  if (cache && Date.now() - cache.loadedAt < CACHE_MS) {
    return cache.vocabulary;
  }

  const { data, error } = await supabase.rpc("search_vocabulary");

  if (error) {
    throw error;
  }

  const tokens: string[] = data ?? [];

  const vocabulary: Vocabulary = {
    tokens: new Set(tokens),
    tokenJamos: tokens.map((token) => [token, toJamo(token)]),
  };

  cache = { loadedAt: Date.now(), vocabulary };

  return vocabulary;
}

// 상품명에 그대로 나오는 단어인지
export async function isProductWord(word: string) {
  const vocabulary = await loadVocabulary();

  return vocabulary.tokens.has(word);
}

// 상품명에 나오는 단어 중 자모 하나 차이인 것들 (몽크호사 → 몽크호샤)
export async function correctTypo(word: string) {
  const vocabulary = await loadVocabulary();
  const wordJamo = toJamo(word);

  return vocabulary.tokenJamos
    .filter(([, tokenJamo]) => isJamoTypo(wordJamo, tokenJamo))
    .slice(0, MAX_CORRECTIONS)
    .map(([token]) => token);
}
