import assert from 'node:assert/strict';
import test from 'node:test';
import routes from '../../src/exam_baseline/resources/agent/local-utterances.json' with {type: 'json'};
import guide from '../../src/exam_baseline/resources/agent/app-guide.json' with {type: 'json'};
import formats from '../../eval/agent-semantic/local-catalog.fixture.json' with {type: 'json'};
import { chatSupport, situationExamples } from '../src/agent/chatSituations.ts';
import { admit } from '../src/agent/inputPolicy.ts';
import { requestText } from '../src/agent/local.ts';
import { supportReply } from '../src/agent/supportReply.ts';

const context = {editor: false, pending: false, itemRunning: false, openSetup: false, canApprove: false, formats};
const session = {status: 'draft', title: 'Đề Vật Lý', questions: [], messages: [], jobId: null};
const live = {lifecycle: 'running', title: 'Đề Vật Lý', count: 28, completed: 3, artifactAvailable: false, approved: false};
const reply = (message, extra = {}) => {
  const intent = chatSupport(message);
  assert.ok(intent, message);
  return supportReply(intent, {...context, ...extra});
};

test('the expanded corpus has over two thousand distinct usable phrases and every support type replies', () => {
  const normalize = phrase => requestText(phrase).replace(/[,;:.]+\s+/g, ' ');
  const existing = [...routes.routes.flatMap(route => route.examples), ...Object.values(guide.topics).flatMap(card => card.examples)];
  const seen = new Set(existing.map(normalize));
  const types = new Set();
  for (const {type, phrase} of situationExamples()) {
    const key = normalize(phrase);
    assert.ok(!seen.has(key), phrase);
    seen.add(key);
    types.add(type);
    assert.equal(admit(phrase).error, undefined, phrase);
    assert.equal(chatSupport(phrase)?.type, type, phrase);
    assert.ok(supportReply({type}, context), type);
  }
  assert.equal(types.size, 36);
  assert.ok(seen.size >= 2000);
});

test('missing inputs get a targeted question and bare facts cannot start actions', () => {
  const setup = {session: {...session, intake: {missing: 'subject', family: 'thpt'}}};
  assert.match(reply('Giờ làm gì tiếp?', setup), /soạn môn nào/);
  assert.match(reply('Em ơi, 30 câu với ạ!', setup), /30 câu.*soạn môn nào/);
  assert.deepEqual(chatSupport('60 phút'), {type: 'bare_minutes', value: 60});
  assert.match(reply('Câu đó ấy'), /Xem đáp án câu 2 phần II/);
  assert.match(reply('Tới đây làm sao', {editor: true}), /đang chỉnh một câu/);
  assert.match(reply('Giúp mình với', {pending: true}), /đang chờ/);
  assert.match(reply('Vậy là được', {pending: true}), /tiếp tục trên đề/);
  assert.equal(chatSupport('Bấm tạo rồi chưa chạy, thử lại luôn đi'), undefined);
  assert.equal(chatSupport('“lỗi rồi”'), undefined);
  assert.equal(chatSupport('Tạo 25 câu Vật Lý trong 50 phút'), undefined);
});

test('one reported symptom yields different guidance for the observed lifecycle', () => {
  const message = 'Bấm tạo rồi chưa chạy';
  assert.match(reply(message, {session}), /chưa thấy lượt soạn đang chạy/);
  assert.match(reply(message, {session, live}), /Đã lưu 3\/28 câu[\s\S]*không cần bấm tạo thêm/);
  const failed = {...live, lifecycle: 'failed', errorCode: 'provider_rate_limited'};
  assert.match(reply('Lỗi rồi!', {session, live: failed}), /Dịch vụ đang bận/);
  assert.doesNotMatch(reply('Lỗi rồi!', {session, live}), /hết lượt|từ chối kết nối/);
  const finished = {...live, lifecycle: 'completed', completed: 28, artifactAvailable: true};
  assert.match(reply('Đề báo đã hoàn tất', {session, live: finished}), /Đã soạn xong 28 câu[\s\S]*Xem đáp án/);
  assert.match(reply('Đề báo đã hoàn tất', {session, liveUnavailable: true}), /chưa lấy được tiến độ/);
  assert.doesNotMatch(reply('Đề báo đã hoàn tất', {session, live}), /Đã soạn xong/);
  assert.match(reply('Tạm dừng xong chưa', {live: {...live, lifecycle: 'pausing'}}), /Chờ bảng tiến độ/);
});

test('export, attachment and local key advice uses actual readiness and product limits', () => {
  const completed = {...session, status: 'complete', package: {revision: 3, contentHash: 'current', approved: false}};
  assert.match(reply('Sao nút xuất bị khóa?', {session: completed}), /chưa được duyệt.*Xem trước PDF/);
  assert.match(reply('Đề đã duyệt chưa?', {session: completed, canApprove: true}), /bấm Duyệt/);
  assert.match(reply('Tải xong file ở đâu?', {session: {...completed, package: {...completed.package, approved: true}}}), /Tải xuống của trình duyệt/);
  assert.match(reply('PDF lỗi', {session: {...completed, preview: {status: 'failed'}}}), /vẫn có thể mở Đề thi/);
  assert.doesNotMatch(reply('Bản PDF xong chưa', {session: {...completed, preview: {status: 'ready', revision: 2, contentHash: 'old'}}}), /đã sẵn sàng/);
  assert.match(reply('File quá lớn là bao nhiêu'), /5 tệp.*10 MB.*100 trang/);
  assert.match(reply('Đính kèm xong có dùng được chưa', {session: {...session, inputDocuments: [{}]}}), /1 tệp đính kèm/);
  assert.match(reply('Nhập key rồi làm gì'), /chưa đọc được trạng thái/);
  assert.match(reply('Nhập key rồi làm gì', {connection: {configured: true, verified: false}}), /đã lưu kết nối AI/);
});

test('next-step guidance prioritizes the running job and preserves a planning error', () => {
  const message = 'Giờ làm gì tiếp?';
  const configured = {...session, intake: {formatId: 'thpt-physics', visible: true}};
  const confirm = {session: configured, pending: true, confirmInChat: 'Xác nhận tạo đề'};
  assert.match(reply(message, confirm), /Nhắn “Xác nhận tạo đề”/);
  assert.doesNotMatch(reply(message, {session: configured}), /đang mở cấu hình/);
  const planning = reply(message, {...confirm, live: {...live, stage: 'planning'}});
  assert.match(planning, /Đang lập kế hoạch đề/);
  assert.doesNotMatch(planning, /Xác nhận tạo đề/);
  const error = 'Hãy đính kèm lại tệp gốc để lập kế hoạch.';
  assert.match(reply(message, {
    session: {...session, errorCode: 'mas_document_original_missing', error},
    live: {...live, lifecycle: 'failed', errorCode: 'mas_document_original_missing'},
  }), /đính kèm lại tệp gốc/);
});

test('new ways of asking for a next step or a blocker stay local and read-only', () => {
  assert.equal(chatSupport('Giờ tao nên làm gì tiếp?')?.type, 'next_step');
  assert.equal(chatSupport('Đề này đang kẹt ở khâu nào vậy?')?.type, 'generation_error');
  assert.equal(chatSupport('Giờ cần làm gì, rồi tạm dừng đề luôn'), undefined);
  assert.equal(chatSupport('Nếu đề mắc bước nào thì thử lại'), undefined);
});
