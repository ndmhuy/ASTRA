import type { Frame, GoalId } from './intelligence.ts';
import type { Intent } from './contracts.ts';
import utterances from '../../../src/exam_baseline/resources/agent/local-utterances.json' with { type: 'json' };
import { withoutQuestionParticle } from './language.ts';
import { requestText } from './local.ts';

type Reading = { goal: GoalId; parameters: Intent['args']; act: Frame['dialogueAct'] };
const known = new Map(utterances.routes.flatMap(({examples, ...reading}) =>
  examples.map(phrase => [requestText(phrase), reading as Reading] as const)));

export function opensExamLibrary(message: string): boolean {
  return !/[?？]\s*$/.test(message) &&
    /^(?:mo(?: lai)?|vao) (?:(?:tu de|danh sach de)(?: (?:cu|da luu))?|(?:cai )?de(?: thi)? (?:cu|da luu))$/.test(requestText(message));
}

export function savedExamTitle(message: string): string | undefined {
  if (/[?？]\s*$/.test(message)) return;
  const text = requestText(message);
  const name = /^(?:mo(?: lai)?|xem lai) (?:de(?: thi)?|chat|cuoc tro chuyen) (?:(?:co ten|ten) )?(.+?)(?: (?:trong|tu) tu de(?: (?:cu|da luu))?)?$/.exec(text)?.[1];
  if (!name || /^(?:thi|nay|do|kia|cu|da luu|nao|hien tai|moi nhat|gan nhat|gan day nhat|vua roi|vua tao|hom nay|luc nay|hoi nay)$/.test(name)) return;
  const quoted = /^(?:"([^"]+)"|“([^”]+)”)$/.exec(name);
  if (quoted) return (quoted[1] ?? quoted[2]).trim();
  if (/["“”«»`;,\n]|\b(?:roi|sau do|dong thoi|hay mo|va (?:xem|mo|xuat|sua|duyet)|duoc (?:khong|ko|k|hong))\b/.test(name)) return;
  return name;
}

/** Match a whole request, so the quick path cannot consume part of a compound instruction. */
export function quickRead(text: string): Reading | undefined {
  const phrase = requestText(text)
    .replace(/^(?:bay gio |hien tai |ngay luc nay |luc nay |toi gio |tu nay gio )/, '');
  const matched = known.get(phrase) ?? known.get(phrase.replace(/^coi lai /, 'coi ')) ?? known.get(withoutQuestionParticle(phrase));
  if (matched) return matched;
  const politeView = /^(?:co the )?(.+?) (?:duoc (?:khong|ko|k|hong|hem)|dc (?:khong|ko|k|hong))$/.exec(phrase);
  const screen = politeView && known.get(politeView[1]);
  if (screen && ['VIEW_EXAM', 'OPEN_HISTORY', 'OPEN_CONFIGURATION'].includes(screen.goal)) return screen;
  const question = (goal: GoalId, parameters: Intent['args'] = {}): Reading =>
    ({ goal, parameters, act: 'QUESTION' });

  if (opensExamLibrary(phrase) || /^tu de (?:co gi|cu co gi)$/.test(phrase)) {
    return question('FIND_CONVERSATIONS');
  }
  if (/^(?:(?:de(?: thi)?(?: nay)? )?(?:khi nao|bao gio|luc nao) (?:moi )?(?:xong|hoan tat)(?: de(?: thi)?)?|con (?:bao lau|may phut|lau khong)(?: nua)?(?: thi xong)?)$/.test(phrase)) {
    return question('READ_PROGRESS', { estimate: true });
  }
  if (/^(?:(?:may|ban|em|astra|de(?: nay)?) )?(?:dang )?(?:tao|soan|sinh|lam) (?:de(?: thi)? )?(?:toi|den) dau(?: roi)?$/.test(phrase)) {
    return question('READ_PROGRESS');
  }
  if (/^(?:(?:cai |ung dung )?app(?: nay)?|ung dung nay|astra) (?:lam duoc gi|co the lam gi|dung de lam gi|co (?:nhung )?chuc nang gi)$/.test(phrase)) {
    return question('CAPABILITY_INQUIRY');
  }
  if (/^(?:xem|mo) (?:lich su|cac phien ban)(?: (?:cua )?de(?: nay)?)?$/.test(phrase)) {
    return { goal: 'OPEN_HISTORY', parameters: {}, act: 'REQUEST' };
  }
  if (/^(?:xem|liet ke) (?:danh sach )?tai lieu(?: dinh kem)?(?: (?:cua )?de nay)?$/.test(phrase)) {
    return question('LIST_DOCUMENTS');
  }
  const views = [
    ['paper', /^(?:xem|mo)(?: lai)? (?:cai |ban )?de(?: thi)?(?: (?:nay|hien tai))?$/],
    ['review', /^(?:xem|mo)(?: lai)? (?:phan |bang )?dap an(?: (?:cua )?de(?: nay)?)?$/],
    ['pdf', /^(?:mo(?: xem truoc)?|xem(?: truoc)?) (?:ban )?pdf(?: de (?:kiem tra|duyet|phe duyet))?$|^mo ban xem truoc$/],
  ] as const;
  const view = views.find(([, pattern]) => pattern.test(phrase))?.[0];
  if (view) return { goal: 'VIEW_EXAM', parameters: { view }, act: 'REQUEST' };
}

/** Current product overview, also used when the interpreter detects a general help question. */
export function productOverview(): string {
  return 'ASTRA giúp bạn soạn đề thi tốt nghiệp THPT theo môn, đề Đánh giá năng lực V-ACT và bài kiểm tra theo yêu cầu. Bạn nhận được đề cho học sinh và đáp án kèm lời giải cho giáo viên để kiểm tra, duyệt và xuất đề.';
}
