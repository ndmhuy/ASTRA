// Keep normalization separate from routing so data-driven local extensions share it.
export const fold = (value: string) => value.toLocaleLowerCase('vi').replace(/đ/g, 'd')
  .normalize('NFD').replace(/\p{Mark}/gu, '').replace(/\s+/g, ' ').trim();

export const withoutQuestionParticle = (text: string) =>
  text.replace(/(?:[, ]+(?:nhi|vay|the|a|ha|he|hen|rua))+$/, '');

export function polite(message: string) {
  let text = fold(message).replace(/[…！？。]/g, '.').replace(/[.!?]+$/, '');
  for (let pass = 0; pass < 3; pass++) {
    text = text.replace(/^(?:(?:astra(?: oi)?|em oi|ban oi|ad oi|anh oi|chi oi)[, ]+|(?:cho|giup|gium|ho) (?:co|thay|toi|minh|tao|tui|to|em|t) |nho em |hay |vui long |lam on )/, '')
      .replace(/(?: (?:cho|giup|gium|ho)(?: (?:co|thay|toi|minh|tao|tui|to|em|t))?(?: voi)?| (?:di|nhe|nha|nha a|voi|voi a|em))$/, '');
  }
  return text;
}
