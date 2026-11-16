const CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ";
const JUNG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ";
const JONG = ["", ..."ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"];

const HANGUL_START = 0xac00;
const HANGUL_COUNT = 11172;

// 자모가 이보다 짧은 단어(구피 등)는 오타 보정을 하지 않는다. 구피 ↔ 구미 같은 오매칭 방지
const MIN_FUZZY_JAMO = 5;

// shop_products.name_norm 과 같은 규칙 (소문자 + 한글/영문/숫자만)
export function normalize(text: string) {
  return text.toLowerCase().replace(/[^0-9a-z가-힣]/g, "");
}

// 카디날 → ㅋㅏㄷㅣㄴㅏㄹ
export function toJamo(text: string) {
  let jamo = "";

  for (const char of text) {
    const code = char.charCodeAt(0) - HANGUL_START;

    if (code < 0 || code >= HANGUL_COUNT) {
      jamo += char;
      continue;
    }

    jamo +=
      CHO[Math.floor(code / 588)] +
      JUNG[Math.floor((code % 588) / 28)] +
      JONG[code % 28];
  }

  return jamo;
}

// 편집 거리가 1 이하인지 (글자 하나 바꿈 / 빠짐 / 더 들어감)
function withinOneEdit(a: string, b: string) {
  if (Math.abs(a.length - b.length) > 1) {
    return false;
  }

  const [short, long] = a.length <= b.length ? [a, b] : [b, a];

  let i = 0;

  while (i < short.length && short[i] === long[i]) {
    i++;
  }

  // 처음 다른 자리 뒤가 같으면 한 번의 편집
  if (short.length === long.length) {
    return short.slice(i + 1) === long.slice(i + 1);
  }

  return short.slice(i) === long.slice(i + 1);
}

// 자모로 푼 두 단어가 오타 한 번 차이인지
export function isJamoTypo(jamoA: string, jamoB: string) {
  if (
    jamoA.length < MIN_FUZZY_JAMO ||
    jamoB.length < MIN_FUZZY_JAMO
  ) {
    return false;
  }

  return jamoA !== jamoB && withinOneEdit(jamoA, jamoB);
}
