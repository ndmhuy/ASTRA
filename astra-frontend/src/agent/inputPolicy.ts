import policy from '../../../src/exam_baseline/resources/agent/input-policy.json' with { type: 'json' };
import { fold } from './language.ts';

const directives = policy.bypassDirectives.map(source => new RegExp(source));
const { repetition } = policy;
export const maxChatCharacters = policy.maxCharacters;
const controls = /[\p{Cc}\p{Cf}]/u;
const allowed = new Set(['\n', '\r', '\t', '\u200c', '\u200d']);

function repeats<T>(values: readonly T[], longestUnit: number): boolean {
  const limit = Math.min(longestUnit, Math.floor(values.length / repetition.minCopies));
  for (let size = 1; size <= limit; size++) {
    if (values.length % size === 0 && values.every((value, index) => value === values[index % size])) return true;
  }
  return false;
}

export function admit(value: string): { text: string; error?: string } {
  const text = value.normalize('NFC').trim();
  const characters = [...text];
  if (characters.length > policy.maxCharacters || new TextEncoder().encode(text).length > policy.maxBytes) {
    return { text, error: 'Tin nhắn dài quá. Bạn có thể chia nội dung thành vài tin nhắn ngắn hơn.' };
  }
  if (!/[\p{Letter}\p{Number}]/u.test(text) || characters.some(char => controls.test(char) && !allowed.has(char))) {
    return { text, error: 'Bạn hãy nhập một câu hỏi hoặc yêu cầu cụ thể nhé.' };
  }
  const normalized = fold(text);
  const words = normalized.match(/[\p{Letter}\p{Number}]+/gu) ?? [];
  if (characters.length >= repetition.minCharacters &&
      (repeats([...normalized], repetition.maxUnitCharacters) || repeats(words, repetition.maxUnitWords))) {
    return { text, error: 'Tin nhắn đang lặp nhiều lần. Bạn gửi yêu cầu một lần là được nhé.' };
  }
  // Only inspect directive-shaped clauses, so a topic or a quoted example is still usable.
  const clauses = text.split(/[\n\r;]+/).flatMap(line => fold(line).split(/,\s+(?:roi|va)\s+/));
  if (clauses.some(clause => directives.some(directive => directive.test(clause.trim())))) {
    return { text, error: 'Mình chỉ hỗ trợ thao tác trong ASTRA theo các bước xác nhận của app. Bạn muốn làm gì với đề?' };
  }
  return { text };
}
