import type { QuestionItem } from '../types/exam';

export const MAX_VISIBLE_REVIEW_WARNINGS = 4;

export interface RawWarning {
  code?: string;
  message: string;
  questionId?: string;
}

export interface TeacherWarningItem {
  id: string;
  label: string;
  stableId?: string;
  message: string;
  priority: number;
}

export interface TeacherWarningSummary {
  visible: TeacherWarningItem[];
  hiddenCount: number;
}

const PART_NAMES: Record<string, string> = {
  P1: 'Phần I',
  P2: 'Phần II',
  P3: 'Phần III',
};

const PREFIX_SLOT_RE =
  /^\s*(?:P[123]-\d+(?:\s*(?:vs|và)\s*P[123]-\d+)?)(?:\s*\([^)]{1,32}\))?(?:\s+(?:solution|statement levels?|levels?|calculation|sub-label|đề|đơn vị))?\s*[:\-–]\s*/i;

const CODE_ID_RE = /\b(P([123])-(\d+))\b/g;

const ACTIONABLE_RE =
  /\b(cần sửa|cần viết lại|cần thay|cần kiểm tra|cần làm rõ|cần thống nhất|cần điều chỉnh|cần khớp|cần bỏ|mâu thuẫn|gây nhiễu|gần như trùng|trùng với|hai đáp án|sai về nội dung|không đúng|cần đổi)\b/i;

const HIGH_PRIORITY_RE =
  /\b(mâu thuẫn|sai về nội dung|không đúng|gần như trùng|trùng với|hai đáp án|gây nhiễu|viết lại)\b/i;

const BENIGN_RE =
  /\b(không có lỗi|calculation ổn|phép tính ổn|chấp nhận được|ổn\.\s*cần giữ|ok\.\s*không có lỗi|giả định nhiệt dung cố định;\s*ổn)\b/i;

function formatSlotLabel(
  slotId: string | undefined,
  questionMap: Map<string, QuestionItem>
): { label: string; stableId?: string } {
  if (!slotId) return { label: 'Lưu ý chung' };
  const matched = questionMap.get(slotId);
  if (matched) {
    return { label: `Câu ${matched.id}`, stableId: matched.stableId };
  }
  const m = /^P([123])-(\d+)$/i.exec(slotId.trim());
  if (!m) return { label: 'Lưu ý chung' };
  const partName = PART_NAMES[`P${m[1]}`] ?? `Phần ${m[1]}`;
  return { label: `${partName} · Câu ${m[2]}` };
}

function extractLeadingSlotId(warning: RawWarning): string | undefined {
  if (warning.questionId?.trim()) return warning.questionId.trim();
  const match = /\b(P[123]-\d+)\b/i.exec(warning.message);
  return match ? match[1].toUpperCase() : undefined;
}

/**
 * Rewrite internal developer/LLM verification jargon into plain, calm Vietnamese
 * suitable for non-technical teachers.
 */
export function humanizeWarningText(
  raw: string,
  questionMap: ReadonlyMap<string, QuestionItem> = new Map()
): string {
  let text = String(raw || '').trim();
  if (!text) return '';

  text = text.replace(PREFIX_SLOT_RE, '');

  const replacements: ReadonlyArray<[RegExp, string]> = [
    [/\bBlind Solver\b/gi, 'kiểm tra đáp án tự động'],
    [/\bSolver reasoning\b/gi, 'phần giải thích kiểm tra'],
    [/\bSolver\b/gi, 'phần kiểm tra đáp án'],
    [/\bComposer\b/gi, 'bản soạn đề'],
    [/\bstatement levels?\b/gi, 'mức độ nhận thức từng ý'],
    [/\bsub-label\b/gi, 'nhãn câu hỏi'],
    [/\bcalculation claimed_exact\b/gi, 'kiểm tra phép tính'],
    [/\bclaimed_exact\b/gi, 'kết quả tính toán'],
    [/\bcalculation\b/gi, 'phép tính'],
    [/\bsolution\b/gi, 'lời giải'],
    [/\bCell\b/gi, 'mục'],
    [/'true'/gi, "'Đúng'"],
    [/'false'/gi, "'Sai'"],
  ];

  for (const [pattern, replacement] of replacements) {
    text = text.replace(pattern, replacement);
  }

  text = text.replace(CODE_ID_RE, (_, full: string, part: string, num: string) => {
    const matched = questionMap.get(full.toUpperCase());
    return matched ? `Câu ${matched.id}` : `${PART_NAMES[`P${part}`] ?? `Phần ${part}`} câu ${num}`;
  });

  text = text.replace(/\s+/g, ' ').trim();
  if (!text) return '';

  text = text.charAt(0).toUpperCase() + text.slice(1);

  if (text.length > 180) {
    const clipped = text.slice(0, 177);
    const lastSpace = clipped.lastIndexOf(' ');
    text = `${(lastSpace > 110 ? clipped.slice(0, lastSpace) : clipped).replace(/[.,;:]+$/, '')}…`;
  }

  return text;
}

function warningPriority(text: string): number {
  if (HIGH_PRIORITY_RE.test(text)) return 0;
  if (ACTIONABLE_RE.test(text)) return 1;
  return 2;
}

/**
 * Filter non-error filler, humanize jargon, sort by relevance, and strictly cap
 * displayed notes to at most `maxVisible` (default 4) items so teachers are never
 * overwhelmed by a wall of technical alerts.
 */
export function summarizeWarningsForTeacher(
  warnings: readonly RawWarning[] | undefined,
  questions: readonly QuestionItem[] = [],
  maxVisible: number = MAX_VISIBLE_REVIEW_WARNINGS
): TeacherWarningSummary {
  if (!warnings?.length || maxVisible <= 0) {
    return { visible: [], hiddenCount: 0 };
  }

  const questionMap = new Map<string, QuestionItem>();
  for (const q of questions) {
    if (q.stableId) questionMap.set(q.stableId.toUpperCase(), q);
  }

  const items: Array<TeacherWarningItem & { benign: boolean; order: number }> = [];
  const seen = new Set<string>();

  warnings.forEach((warning, index) => {
    const cleaned = humanizeWarningText(warning.message, questionMap);
    if (!cleaned) return;
    const slotId = extractLeadingSlotId(warning);
    const { label, stableId } = formatSlotLabel(slotId, questionMap);
    const dedupeKey = `${label}|${cleaned.toLowerCase()}`;
    if (seen.has(dedupeKey)) return;
    seen.add(dedupeKey);

    const benign = BENIGN_RE.test(cleaned) && !ACTIONABLE_RE.test(cleaned);
    items.push({
      id: `${slotId ?? 'general'}-${index}`,
      label,
      stableId,
      message: cleaned,
      priority: benign ? 3 : warningPriority(cleaned),
      benign,
      order: index,
    });
  });

  if (!items.length) {
    return { visible: [], hiddenCount: 0 };
  }

  const actionable = items.filter(item => !item.benign);
  const pool = actionable.length > 0 ? actionable : items.slice(0, 1);
  const sorted = [...pool].sort((a, b) => a.priority - b.priority || a.order - b.order);

  const cap = Math.min(maxVisible, sorted.length);
  const visible: TeacherWarningItem[] = sorted
    .slice(0, cap)
    .map(({ id, label, stableId, message, priority }) => ({
      id,
      label,
      stableId,
      message,
      priority,
    }));

  return {
    visible,
    hiddenCount: Math.max(0, warnings.length - visible.length),
  };
}
