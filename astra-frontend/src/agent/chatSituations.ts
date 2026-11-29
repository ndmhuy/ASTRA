import corpus from '../../../src/exam_baseline/resources/agent/chat-situations.json' with { type: 'json' };
import { requestText } from './local.ts';

export type Situation = keyof typeof corpus.situations;
export type ChatSupport = { type: Situation } | { type: 'bare_count' | 'bare_minutes'; value: number };

function situationText(message: string): string {
  return requestText(message).replace(/[,;:.]+\s+/g, ' ').replace(/\s+/g, ' ').trim();
}

export function* situationExamples() {
  for (const [type, entry] of Object.entries(corpus.situations)) {
    for (const phrase of entry.examples) yield { type: type as Situation, phrase };
    for (const stem of entry.pattern.stems) {
      for (const followup of entry.pattern.followups) {
        yield { type: type as Situation, phrase: stem + ', ' + followup };
      }
    }
  }
}

const situations = new Map([...situationExamples()].map(({type, phrase}) => [situationText(phrase), type]));

export function chatSupport(message: string): ChatSupport | undefined {
  const text = situationText(message);
  const type = situations.get(text);
  if (type) return { type };
  // Keep these read-only patterns anchored so commands in a longer turn still reach the planner.
  if (/^(?:(?:gio|bay gio|tiep theo|den day|toi day) )?(?:(?:minh|toi|tao|em) )?(?:nen |can |phai )?lam (?:gi|sao|the nao)(?: tiep| nua| day| bay gio)?$/.test(text)) {
    return { type: 'next_step' };
  }
  if (/^(?:(?:de(?: nay)?|no|astra) )?(?:(?:dang|bi) )?(?:ket|mac|vung|loi) (?:o )?(?:buoc|khau|cho) nao(?: roi| vay| the)?$/.test(text)) {
    return { type: 'generation_error' };
  }
  const quantity = /^([1-9]\d{0,2}) (cau|phut)$/.exec(text);
  if (quantity) return { type: quantity[2] === 'cau' ? 'bare_count' : 'bare_minutes', value: Number(quantity[1]) };
}
