import { supabase } from "@/lib/supabase";
import { normalize, toJamo, isJamoTypo } from "./normalize";

// search_items + search_aliases 를 메모리에 올려 둔 사전
type Dictionary = {
  // 정규화한 이름/별명 → search_item id (갤주처럼 여러 항목에 걸린 별명도 있다)
  itemIdsByTerm: Map<string, number[]>;
  // 오타 비교용: [이름/별명, 그 자모]
  termJamos: [string, string][];
  // search_item id → 정규화한 이름 + 별명
  termsByItemId: Map<number, string[]>;
  childIdsByItemId: Map<number, number[]>;
};

const CACHE_MS = 5 * 60 * 1000;
const PAGE_SIZE = 1000;

let cache: { loadedAt: number; dictionary: Dictionary } | null = null;

// 한 번에 1000행까지만 내려오므로 나눠서 끝까지 읽는다
async function fetchAll<Row>(table: string, columns: string) {
  const rows: Row[] = [];

  for (let from = 0; ; from += PAGE_SIZE) {
    const { data, error } = await supabase
      .from(table)
      .select(columns)
      .order("id")
      .range(from, from + PAGE_SIZE - 1);

    if (error) {
      throw error;
    }

    rows.push(...((data ?? []) as Row[]));

    if (!data || data.length < PAGE_SIZE) {
      return rows;
    }
  }
}

function push<Key, Value>(map: Map<Key, Value[]>, key: Key, value: Value) {
  const values = map.get(key);

  if (values) {
    values.push(value);
  } else {
    map.set(key, [value]);
  }
}

async function loadDictionary(): Promise<Dictionary> {
  if (cache && Date.now() - cache.loadedAt < CACHE_MS) {
    return cache.dictionary;
  }

  const [items, aliases] = await Promise.all([
    fetchAll<{ id: number; name: string; parent_id: number | null }>(
      "search_items",
      "id, name, parent_id"
    ),
    fetchAll<{ search_item_id: number; alias: string }>(
      "search_aliases",
      "search_item_id, alias"
    ),
  ]);

  const dictionary: Dictionary = {
    itemIdsByTerm: new Map(),
    termJamos: [],
    termsByItemId: new Map(),
    childIdsByItemId: new Map(),
  };

  const addTerm = (itemId: number, text: string) => {
    const term = normalize(text);

    if (!term) {
      return;
    }

    push(dictionary.itemIdsByTerm, term, itemId);
    push(dictionary.termsByItemId, itemId, term);
  };

  for (const item of items) {
    addTerm(item.id, item.name);

    if (item.parent_id !== null) {
      push(dictionary.childIdsByItemId, item.parent_id, item.id);
    }
  }

  for (const row of aliases) {
    addTerm(row.search_item_id, row.alias);
  }

  dictionary.termJamos = [...dictionary.itemIdsByTerm.keys()].map(
    (term) => [term, toJamo(term)]
  );

  cache = { loadedAt: Date.now(), dictionary };

  return dictionary;
}

// 항목과 그 하위 항목의 이름·별명을 모두 모은다
function expand(dictionary: Dictionary, itemIds: number[], word: string) {
  const terms = new Set<string>([word]);
  const seen = new Set<number>();
  const queue = [...itemIds];

  while (queue.length > 0) {
    const itemId = queue.pop()!;

    if (seen.has(itemId)) {
      continue;
    }

    seen.add(itemId);

    for (const term of dictionary.termsByItemId.get(itemId) ?? []) {
      terms.add(term);
    }

    queue.push(...(dictionary.childIdsByItemId.get(itemId) ?? []));
  }

  // "구피"가 있으면 "블루구피"는 어차피 포함되므로 뺀다
  const all = [...terms];

  return all.filter(
    (term) =>
      !all.some((other) => other !== term && term.includes(other))
  );
}

// 사전에 그대로 있는 단어 → 검색할 이름들. 없으면 null
export async function resolveExact(word: string) {
  const dictionary = await loadDictionary();
  const itemIds = dictionary.itemIdsByTerm.get(word);

  if (!itemIds) {
    return null;
  }

  return expand(dictionary, itemIds, word);
}

// 사전의 이름/별명과 자모 하나 차이인 단어 → 검색할 이름들. 없으면 null
export async function resolveTypo(word: string) {
  const dictionary = await loadDictionary();
  const wordJamo = toJamo(word);

  const itemIds = dictionary.termJamos
    .filter(([, termJamo]) => isJamoTypo(wordJamo, termJamo))
    .flatMap(([term]) => dictionary.itemIdsByTerm.get(term) ?? []);

  if (itemIds.length === 0) {
    return null;
  }

  // 오타인 원래 단어는 검색어에서 뺀다
  return expand(dictionary, itemIds, word).filter(
    (term) => term !== word
  );
}
