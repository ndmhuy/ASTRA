import assert from 'node:assert/strict';
import test from 'node:test';
import formats from '../../eval/agent-semantic/local-catalog.fixture.json' with { type: 'json' };
import text from '../../eval/agent-v3/input-admission.fixture.json' with { type: 'json' };
import { admit } from '../src/agent/inputPolicy.ts';
import { guardInferredMeaning, meaning, planMeaning, understandLocal } from '../src/agent/intelligence.ts';
import { matchLibraryTitles, searchSessions } from '../src/agent/memory.ts';

const context = {formats};
const read = message => {
  const local = understandLocal(message, context);
  assert.notEqual(local.kind, 'defer', message);
  return local.frame;
};

test('chat rejects spam and bypass directives while accepting ordinary academic text', () => {
  for (const message of text.blocked) assert.ok(admit(message).error, JSON.stringify(message));
  for (const message of text.allowed) assert.equal(admit(message).error, undefined, message);
  assert.ok(admit('x'.repeat(4001)).error);
  assert.equal(admit('  Sạch  ').text, 'Sạch');
});

test('unlisted address, accent, regional and typing variations preserve meaning', () => {
  const cases = [
    ['Ad ơi, tui muốn coi bản đề với ạ！', 'VIEW_EXAM', {view: 'paper'}],
    ['TỚ MUỐN MỞ BẢN IN NHA', 'VIEW_EXAM', {view: 'pdf'}],
    ['Mở xem trước PDF để duyệt', 'VIEW_EXAM', {view: 'pdf'}],
    ['co the mo bang dap an dc hong?', 'VIEW_EXAM', {view: 'review'}],
    ['Bạn ơi, tớ cần xem lại đề gần nhất', 'OPEN_WORKSPACE', {}],
    ['Đề ni răng rồi?', 'READ_PROGRESS', {}],
    ['Hiện tại chừng mô xong vậy?', 'READ_PROGRESS', {estimate: true}],
    ['ban oi, liệt kê lượt sinh đề đang chạy nha', 'READ_PROGRESS', {scope: 'active'}],
    ['Kể tên tài liệu đã tải với ạ', 'LIST_DOCUMENTS', {}],
    ['Tới giờ đã upload những file nào?', 'LIST_DOCUMENTS', {}],
    ['Coi lại lịch sử đề', 'OPEN_HISTORY', {}],
    ['Vui lòng mở cửa sổ chọn mẫu!', 'OPEN_CONFIGURATION', {}],
    ['Tớ muốn làm cho tớ một đề thi Toán THPT', 'REQUEST_GENERATION', {family: 'thpt', subject: 'Toán Học'}],
    ['Coi đáp án của câu số 3 ở phần II ý b là gì?', 'INSPECT_QUESTION', {number: 3, part: 'P2', subItem: 'b', aspect: 'answer'}],
    ['Bạn ơi, đọc nội dung câu số 2 phần tiếng Anh nha', 'INSPECT_QUESTION', {number: 2, part: 'TA', view: 'paper'}],
  ];
  for (const [utterance, goal, parameters] of cases) {
    assert.deepEqual(read(utterance).goals, [{goal, parameters}], utterance);
  }
});

test('saved exam navigation uses the sidebar title and keeps a library query on the current exam', () => {
  assert.deepEqual(planMeaning(read('Mở tủ đề cũ')).intents, [{id: 'LIST_SESSIONS', args: {}}]);
  assert.deepEqual(planMeaning(read('Mở lại đề “Đề thi Sinh Học” trong tủ đề đã lưu')).intents, [
    {id: 'OPEN_SESSION', args: {title: 'de thi sinh hoc'}},
  ]);
  assert.equal(understandLocal('“Mở đề Toán”', context).kind, 'defer');
  const source = {
    id: 'current', title: 'Nháp đang mở', mode: 'custom',
    messages: [{id: 'turn', role: 'user', content: 'Mở đề Vắng Mặt'}],
  };
  const saved = {id: 'old', title: 'Tiêu đề lưu cũ', mode: 'template', meta: {title: 'Đề thi Sinh Học'}, messages: []};
  const near = {id: 'near', title: 'Đề Sinh Học mở rộng', mode: 'custom', messages: []};
  const sessions = [source, near, saved];
  assert.deepEqual(matchLibraryTitles(sessions, 'Sinh Học'), [saved]);
  assert.deepEqual(matchLibraryTitles(sessions, 'Tiêu đề lưu cũ'), [saved]);
  assert.deepEqual(matchLibraryTitles(sessions, 'Sinh'), [near, saved]);
  assert.deepEqual(matchLibraryTitles(sessions, 'inh'), []);
  assert.deepEqual(matchLibraryTitles(sessions, 'Vắng Mặt'), []);
  assert.deepEqual(searchSessions(sessions, 'Vắng Mặt', 'turn'), []);
});

test('ordered actions keep a quoted exam name and a specific question together', () => {
  assert.deepEqual(planMeaning(read('Mở đề “Sinh học và sức khỏe” rồi xem đáp án câu 5 phần I')).intents, [
    {id: 'OPEN_SESSION', args: {title: 'sinh hoc va suc khoe'}},
    {id: 'FOCUS_QUESTION', args: {number: 5, part: 'P1', aspect: 'answer'}},
  ]);
  assert.deepEqual(planMeaning(read('Mở đề Hóa A, mở PDF rồi duyệt đề rồi xuất PDF')).intents.map(intent => intent.id),
    ['OPEN_SESSION', 'SET_VIEW', 'APPROVE', 'EXPORT']);
  for (const message of [
    'Mở đề Hóa A rồi đừng xuất PDF',
    'Mở đề Hóa A rồi “duyệt đề”',
    'Mở đề Hóa A rồi làm công việc khác',
    'Nếu đã kiểm tra thì mở PDF rồi duyệt đề',
    'Mở PDF rồi duyệt đề được không?',
  ]) assert.equal(understandLocal(message, context).kind, 'defer', message);
});

test('coordinated read requests run together while incompatible requests defer intact', () => {
  const list = read('Coi cảnh báo;đang có file nào?');
  assert.deepEqual(planMeaning(list).intents.map(intent => intent.id), ['WARNINGS', 'LIST_DOCUMENTS']);
  const answers = read('Đáp án câu 4 phần 1 và lời giải câu số 2 ở phần II');
  assert.deepEqual(planMeaning(answers), {
    kind: 'inspect',
    targets: [{number: 4, part: 'P1', aspect: 'answer'}, {number: 2, part: 'P2', aspect: 'explanation'}],
  });
  const recent = read('Coi lời giải của câu hồi nãy nha');
  assert.equal(planMeaning(recent).kind, 'text');
  assert.deepEqual(planMeaning(recent, {number: 3, part: 'P2'}), {
    kind: 'inspect', targets: [{number: 3, part: 'P2', aspect: 'explanation'}],
  });
  assert.equal(read('Coi cảnh báo rồi xem các cảnh báo').goals.length, 1);
  for (const message of [
    'Tui muốn coi đề rồi duyệt luôn',
    'Đáp án câu 3 phần 1 hay phần 2',
    'Xem đáp án câu 2 và tạo lại câu 3',
    'Sửa câu 2 thành dạng đúng sai nhưng giữ câu gốc',
    'Nếu rảnh thì tạo đề Toán',
    'Tôi muốn ví dụ “xuất PDF”',
  ]) assert.equal(understandLocal(message, context).kind, 'defer', message);
});

test('AI interpretations cannot override conditions, negate an explicit negative or self-confirm', () => {
  const generation = meaning('REQUEST_GENERATION', {family: 'thpt', subject: 'Toán Học'});
  for (const message of ['Nếu mai rảnh thì tạo đề Toán', 'Đừng có tạo đề',
    'Astra ơi, chưa cần tạo đề', 'Không muốn tạo đề', '“Tạo đề Toán”', 'Cách tạo đề mà không mất bản cũ']) {
    assert.equal(planMeaning(guardInferredMeaning(message, generation)).kind, 'text', message);
  }
  assert.equal(planMeaning(guardInferredMeaning('Tạo đề Toán được ko?', generation)).information, true);
  assert.equal(planMeaning(read('Tạo đề Toán THPT?')).information, true);
  const resume = meaning('PAUSE_GENERATION', {title: 'Sinh A'});
  assert.equal(planMeaning(guardInferredMeaning('Dừng tạo đề Sinh A', resume)).kind, 'task');
  const scoped = meaning('OPEN_WORKSPACE', {title: 'Sinh A'}, 'CORRECT');
  assert.equal(planMeaning(guardInferredMeaning('Đừng mở đề B, mở đề Sinh A', scoped)).kind, 'task');
  const maliciousConfirmation = {schemaVersion: 'astra-semantic-v3', dialogueAct: 'CONFIRM', goals: [], constraints: []};
  assert.equal(planMeaning(guardInferredMeaning('Không, chỉ hỏi thôi', maliciousConfirmation)).kind, 'text');
  assert.equal(planMeaning(read('OK làm đi!')).kind, 'confirm');
  assert.equal(planMeaning(read('uk')).kind, 'text');
  assert.equal(planMeaning(read('mở cái đó')).kind, 'text');
});
