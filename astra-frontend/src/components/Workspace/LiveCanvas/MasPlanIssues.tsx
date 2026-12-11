import type { MasPlanStatus } from '../../../types/exam';

function issueText(value: unknown): string | undefined {
  if (!value || typeof value !== 'object') return;
  const gap = value as Record<string, unknown>;
  const message = typeof gap.message === 'string' ? gap.message.trim() : '';
  const address = gap.address as Record<string, unknown> | undefined;
  const part = typeof address?.part_id === 'string' && /^P\d+$/.test(address.part_id)
    ? address.part_id.slice(1) : '';
  const index = typeof address?.idx === 'number' && Number.isInteger(address.idx)
    && address.idx > 0 ? address.idx : undefined;
  const sub = typeof address?.sub === 'string' && /^[a-d]$/.test(address.sub) ? address.sub : '';
  const location = part && index ? `Phần ${part}, câu ${index}${sub ? `, ý ${sub}` : ''}` : '';
  if (message) return location ? `${location} · ${message}` : message;
  if (location) return `${location} cần kiểm tra lại phạm vi hoặc tài liệu.`;
}

export function MasPlanIssues({ plan }: { plan?: MasPlanStatus }) {
  if (!plan || !Array.isArray(plan.gaps)) return null;
  const issues = [...new Set(plan.gaps.map(issueText).filter((issue): issue is string => Boolean(issue)))];
  if (!issues.length) return null;
  const visible = issues.slice(0, 8);
  const items = (
    <>
      <ul>{visible.map(issue => <li key={issue}>{issue}</li>)}</ul>
      {issues.length > visible.length && <p>Còn {issues.length - visible.length} mục cần kiểm tra.</p>}
    </>
  );
  if (plan.state === 'ready') {
    return (
      <details className="canvas-error-recovery-meta">
        <summary>Cảnh báo về dữ liệu đầu vào ({issues.length})</summary>
        {items}
      </details>
    );
  }
  return (
    <div className="canvas-error-recovery-meta">
      <strong>Dữ liệu đầu vào cần kiểm tra</strong>
      {items}
    </div>
  );
}
