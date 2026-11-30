import registry from '../../../src/exam_baseline/resources/agent/registry-v3.json' with { type: 'json' };
import type { Decision, ExamIntake, Intent } from './contracts.ts';
import { validIntent } from './contracts.ts';
import type { Intake } from './intake.ts';
import type { ExamFormat } from '../types/exam.ts';
import { fastRoute } from './recipes.ts';
import { fold } from './language.ts';
import { requestText } from './local.ts';
import { quickRead, productOverview } from './quickRead.ts';
import { guideQuestion, type GuideTopic } from './guide.ts';
import { shortSubjectIntake, mentionedFamilies, matchAdjacentTopic, listAdjacentTopics, familyFor, namedTemplate, unsupportedPracticeMode } from './knowledge.ts';
import { sectionId } from './examActions.ts';
import { generationConfirmation, specDraft } from './examSpec.ts';

export const SEMANTIC_VERSION = registry.schemaVersion;
export const GOALS = registry.goals;
export const PRACTICE_LIMITS = registry.limits.practice;
export type GoalId = keyof typeof GOALS;
type Slots = Intent['args'];
export type ExamView = 'paper' | 'review' | 'pdf';
const intakeGoals = new Set<GoalId>(['PREPARE_EXAM', 'REQUEST_GENERATION', 'READ_EXAM_STRUCTURE']);
const examFieldLabels: Record<string, string> = {
  family: 'dạng đề', subject: 'môn học', count: 'số câu', minutes: 'thời gian', grade: 'khối lớp',
  topic: 'chủ đề', difficulty: 'độ khó', requirements: 'yêu cầu thêm', sourcePreference: 'nguồn tài liệu',
};
export const freeformHelp = 'ASTRA chưa hỗ trợ đề tự do ngoài các dạng bài luyện SAT, IELTS, TOEIC, TOEFL và ACT. Bạn vẫn có thể chọn mẫu THPT hoặc V-ACT nếu cấu trúc mẫu phù hợp.';
const approvalGoals = new Set<GoalId>(['APPROVE_EXAM', 'EXPORT_EXAM', 'EXPORT_DOCUMENT', 'EXPORT_ARTIFACT']);

export function examConsent(message: string): 'generate' | 'preset' | 'general' | undefined {
  if (/[?？]\s*$/.test(message)) return;
  const text = requestText(message);
  if (/^(?:dung mau chuan va (?:tao|soan) de|dong y tao theo mau chuan)$/.test(text)) return 'preset';
  if (/^(?:(?:xac nhan|dong y|bat dau) (?:tao|soan|sinh) de(?: thi)?|dong y bat dau|(?:(?:khong|khong them gi)[,;]? )?(?:tao|soan) (?:de )?luon)$/.test(text)) return 'generate';
  if (/^(?:xac nhan|dong y)$/.test(text)) return 'general';
}

export type Goal = { goal: GoalId; parameters: Slots; reference?: 'current' | 'previous' | 'recent'; prohibited?: boolean };
export type Frame = { schemaVersion: 'astra-semantic-v3'; dialogueAct: 'REQUEST' | 'INFORM' | 'QUESTION' | 'GUIDANCE' |
  'CORRECT' | 'CANCEL' | 'CONFIRM' | 'CONVERSATION' | 'AMBIGUOUS' | 'UNSUPPORTED' | 'OUT_OF_SCOPE';
  goals: Goal[]; constraints: Array<'NO_GENERATION' | 'NO_EXECUTION' | 'CONDITIONAL' | 'NEGATED' | 'CONTRADICTORY' | 'NO_WEB'>; title?: string; reply?: string };
const record = (value: unknown): value is Record<string, unknown> => !!value && typeof value === 'object' && !Array.isArray(value);
const acts = ['REQUEST','INFORM','QUESTION','GUIDANCE','CORRECT','CANCEL','CONFIRM','CONVERSATION','AMBIGUOUS','UNSUPPORTED','OUT_OF_SCOPE'];
const constraints = ['NO_GENERATION','NO_EXECUTION','CONDITIONAL','NEGATED','CONTRADICTORY','NO_WEB'];

export function parseCanonical(value: unknown): Frame {
  if (!record(value) || value.schemaVersion !== SEMANTIC_VERSION || !acts.includes(String(value.dialogueAct)) ||
      Object.keys(value).some(key => !['schemaVersion','dialogueAct','goals','constraints','title','reply'].includes(key))) throw new Error('agent_semantic_contract');
  const goals = value.goals ?? [], bounds = value.constraints ?? [];
  if (!Array.isArray(goals) || goals.length > registry.limits.goalsPerTurn || !Array.isArray(bounds) || bounds.length > 6 || bounds.some(item=>!constraints.includes(item))) throw new Error('agent_semantic_contract');
  const normalized = goals.map((item): Goal => {
    if (!record(item) || !Object.hasOwn(GOALS,String(item.goal)) ||
        Object.keys(item).some(key=>!['goal','parameters','reference','prohibited'].includes(key)) ||
        (item.reference != null && !['current','previous','recent'].includes(String(item.reference))) ||
        (item.prohibited != null && typeof item.prohibited !== 'boolean')) throw new Error('agent_semantic_goal');
    const goal = item.goal as GoalId, parameters = item.parameters ?? {};
    const rules: Record<string,string> = GOALS[goal].parameters;
    if (!record(parameters) || Object.entries(parameters).some(([key,val])=> {
      const rule = rules[key]?.replace(/\?$/,'');
      const limit = (registry.parameterBounds as Record<string,{maxLength?:number;maximum?:number}>)[key];
      if (!rule) return true;
      if (rule.includes('|')) return typeof val !== 'string' || !rule.split('|').includes(val);
      if (rule==='string') return typeof val!=='string' || [...val].length<1 || [...val].length>(limit?.maxLength??600);
      if (rule==='integer') return typeof val!=='number' || !Number.isInteger(val) || val<1 || val>(limit?.maximum??999);
      return typeof val!=='boolean';
    })) throw new Error('agent_semantic_parameter');
    return {goal,parameters:parameters as Slots,...(item.reference?{reference:item.reference as Goal['reference']}:{ }),...(item.prohibited?{prohibited:true}:{})};
  });
  const title = typeof value.title==='string' ? value.title.replace(/[\p{Cc}\p{Cf}]/gu,' ').replace(/\s+/g,' ').trim() : '';
  if(value.reply!==undefined && (typeof value.reply!=='string'||![...value.reply].length||[...value.reply].length>1200))throw new Error('agent_semantic_reply');
  const reply=typeof value.reply==='string'?value.reply.replace(/[\p{Cc}\p{Cf}]/gu,' ').trim():'';
  return {schemaVersion:'astra-semantic-v3',dialogueAct:value.dialogueAct as Frame['dialogueAct'],goals:normalized,constraints:bounds,
    ...(title && [...title].length<=60?{title}:{}),...(reply?{reply}:{})};
}

export function meaning(goal: GoalId, parameters: Slots = {}, act: Frame['dialogueAct'] = 'REQUEST'): Frame {
  return parseCanonical({schemaVersion:SEMANTIC_VERSION,dialogueAct:act,goals:[{goal,parameters}]});
}

// Legacy results are explicitly bridged by meaning, never by re-parsing the utterance.
export function decisionMeaning(decision: Decision, formats:ExamFormat[]=[], current?:Intake): Frame | undefined {
  if (decision.intake) {
    const {mode,...parameters} = decision.intake;
    return meaning(mode==='request'?'PREPARE_EXAM':'READ_EXAM_STRUCTURE',parameters,mode==='request'?'REQUEST':'QUESTION');
  }
  if(decision.guidance) return meaning('CAPABILITY_INQUIRY',{},'QUESTION');
  if(decision.kind!=='task') return;
  const goals = decision.intents.map(intent=> {
    if(['SELECT_FORMAT','FORMAT_DETAILS','PREPARE_GENERATION'].includes(intent.id)){
      const selected=formats.find(format=>format.available&&format.id===(intent.args.format??current?.formatId));
      if(!selected)return null;
      return {goal:intent.id==='FORMAT_DETAILS'?'READ_EXAM_STRUCTURE':intent.id==='PREPARE_GENERATION'?'REQUEST_GENERATION':'PREPARE_EXAM',
        parameters:{family:familyFor(selected),subject:selected.subjects[0],...(intent.args.topic?{topic:intent.args.topic}:{})}};
    }
    const entry = Object.entries(GOALS).find(([,def])=>'capability' in def && def.capability===intent.id);
    return entry ? {goal:entry[0],parameters:intent.args} : null;
  });
  if(goals.some(item=>!item)) return;
  return parseCanonical({schemaVersion:SEMANTIC_VERSION,dialogueAct:'REQUEST',goals});
}

export type LocalResult = {kind:'resolved'|'information'|'ambiguity';frame:Frame} | {kind:'defer'};
export function understandLocal(message: string, context: LocalContext): LocalResult {
  try {
    return classifyLocal(message, context);
  } catch (error) {
    // A recognized phrase can still contain an out-of-range slot such as "câu 0".
    if (error instanceof Error && error.message.startsWith('agent_semantic_')) {
      return {kind:'defer'};
    }
    throw error;
  }
}

type LocalContext = {formats: ExamFormat[]; intake?: Intake; practiceDraft?: Intake};
function classifyLocal(message: string, context: LocalContext, compose = true): LocalResult {
  const text = requestText(message);
  const done = (frame:Frame):LocalResult=>({kind:frame.dialogueAct==='QUESTION'?'information':frame.dialogueAct==='AMBIGUOUS'?'ambiguity':'resolved',frame});
  const outsideQuotes = text.replace(/"[^"]*"|“[^”]*”|«[^»]*»|\x60[^\x60]*\x60/g, '');
  const exam = examRequestTail(outsideQuotes);
  const requested = outsideQuotes === text ? exam : examRequestTail(text);
  const declaredPractice = requested === undefined ? undefined : practiceFromTail(requested);
  if (declaredPractice) {
    const unsupported = unsupportedPracticeMode(declaredPractice.id, outsideQuotes);
    if (unsupported) return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'UNSUPPORTED', reply: unsupported}));
  }
  if (exam && isFreestyle(exam) && !declaredPractice && !/\b(?:neu|gia su|hay|hoac)\b/.test(exam)) {
    return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'UNSUPPORTED', reply: freeformHelp}));
  }
  // Quoted, hypothetical and conflicting intent belongs to the configured interpreter.
  if (/["“”«»\x60]/.test(message) || /\b(?:neu|gia su|dong thoi)\b/.test(text)) return {kind:'defer'};
  if (examConsent(message)) return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'CONFIRM'}));
  if (context.intake?.requestGeneration && /^(?:dung|chua|khong) (?:tao|soan|sinh) de$/.test(text)) {
    return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'CANCEL'}));
  }
  if (compose) {
    const exam = compoundExam(message, context);
    if (exam) return done(exam);
  }
  const quick = quickRead(text);
  if (quick) return done(meaning(quick.goal, quick.parameters, quick.act));
  const reads = compoundRead(text);
  if (reads) return done(reads);
  if (/\bsau do\b/.test(text)) return {kind:'defer'};
  const practiceDraft = context.practiceDraft;
  if (practiceDraft?.topic && !/[?？]\s*$/.test(message)) {
    const detail = message.replace(/^(?:đổi|chỉnh|sửa|doi|chinh|sua) (?:(?:thành|sang|thanh) )?/iu, '');
    const options = practiceDetails(detail);
    if (typeof options?.requirements === 'string' && practiceDraft.requirements && /^(?:them|bo sung|kem) /.test(text)) {
      options.requirements = [practiceDraft.requirements, options.requirements].join('\n');
    }
    if (/^\d+$/.test(text)) {
      const maxMinutes = practiceDraft.sourcePreference === 'web' ? PRACTICE_LIMITS.researchMinutesMax : PRACTICE_LIMITS.minutesMax;
      const invalidCount = practiceDraft.count !== undefined &&
        (practiceDraft.count < PRACTICE_LIMITS.countMin || practiceDraft.count > PRACTICE_LIMITS.countMax);
      const invalidTime = practiceDraft.minutes !== undefined &&
        (practiceDraft.minutes < PRACTICE_LIMITS.minutesMin || practiceDraft.minutes > maxMinutes);
      const needsCount = invalidCount || (!invalidTime && practiceDraft.count === undefined);
      const needsTime = invalidTime || (!invalidCount && practiceDraft.minutes === undefined);
      if (needsCount !== needsTime) return done(meaning('PREPARE_PRACTICE', {
        topic: practiceDraft.topic, [needsCount ? 'count' : 'minutes']: Number(text),
      }, 'CORRECT'));
    }
    if (options && Object.keys(options).length) {
      return done(meaning('PREPARE_PRACTICE', {topic: practiceDraft.topic, ...options}, 'CORRECT'));
    }
  }
  if (context.intake?.visible && !/[?？]\s*$/.test(message)) {
    const spec = context.intake;
    const standard = spec.formatId && (spec.family === 'thpt' || spec.family === 'vact');
    if (standard && /^(?:khong|khong co|khong can(?: them gi)?|khong them(?: gi| yeu cau)?|dung nguyen mau|giu nguyen mau|dung mau mac dinh)$/.test(text)) {
      const command = spec.requestGeneration
        ? generationConfirmation(specDraft(spec, context.formats)?.hasMismatch)
        : 'Soạn đề';
      return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'CONVERSATION',
        reply: 'Mình giữ yêu cầu đã ghi nhận. Khi muốn bắt đầu, nhắn “' + command + '”.'}));
    }
    const detail = message.replace(/^(?:đổi|chỉnh|sửa|doi|chinh|sua) (?:thành |sang |thanh )?/iu, '');
    const options = spec.requestGeneration ? examDetails(detail) : undefined;
    // Choosing a template can also be followed by an explicit note before asking to start.
    const extra = options ?? (standard ? templateSupplement(detail) : undefined);
    if (extra) {
      if (typeof extra.requirements === 'string' && spec.requirements && /^(?:bo sung|them) /.test(text)) {
        extra.requirements = [spec.requirements, extra.requirements].join('\n');
      }
      return done(meaning('PREPARE_EXAM', extra, 'CORRECT'));
    }
  }
  const item = questionRead(text);
  if (item) return done(meaning('INSPECT_QUESTION', item, 'QUESTION'));
  const recent = /^(?:coi |xem |doc )?(dap an|loi giai|noi dung)(?: cua)? cau (?:vua xem|luc nay|hoi nay|truoc do)(?: la gi)?$/.exec(text);
  if (recent) {
    const parameters = recent[1] === 'noi dung' ? {view: 'paper'} :
      {aspect: recent[1] === 'dap an' ? 'answer' : 'explanation'};
    return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'QUESTION',
      goals: [{goal: 'INSPECT_QUESTION', reference: 'recent', parameters}]}));
  }
  const help = guideQuestion(text, context.formats);
  if (help) return done(meaning('CAPABILITY_INQUIRY', help, 'GUIDANCE'));
  if (/\bnhung\b/.test(text)) return {kind:'defer'};
  const statusText=text.replace(/^(?:bay gio |hien tai )/,'').replace(/[.!?]+$/,'');
  if(/^(?:(?:may|ban|em|astra) )?dang (?:tao|soan|sinh|lam) (?:cai )?de (?:gi|nao)$/.test(statusText))
    return done(meaning('READ_PROGRESS',{scope:'active'},'QUESTION'));
  if(/^(?:cai )?de (?:nay )?(?:(?:da )?(?:soan |tao |lam )?xong (?:roi|chua)|dang (?:soan|tao|lam) (?:gi|toi dau))$/.test(statusText))
    return done(meaning('READ_PROGRESS',{},/roi$/.test(statusText)?'INFORM':'QUESTION'));
  if (!/[?？]\s*$/.test(message) && /^(?:dong y|xac nhan(?: lam)?|ok(?: lam)?|uh lam|roi lam)$/.test(text)) return done(parseCanonical({schemaVersion:SEMANTIC_VERSION,dialogueAct:'CONFIRM'}));
  if(/^(?:huy tac vu|huy yeu cau|thoi dung lai)$/.test(text)) return done(parseCanonical({schemaVersion:SEMANTIC_VERSION,dialogueAct:'CANCEL'}));
  const noGeneration = /^(?:dung|khong(?: can)?|chua(?: can)?) (?:tao|sinh|soan) de[,;]? (?:co |toi |minh )?chi (?:muon )?/.test(text);
  const reading = noGeneration ? text.replace(/^(?:dung|khong(?: can)?|chua(?: can)?) (?:tao|sinh|soan) de[,;]? (?:co |toi |minh )?chi (?:muon )?/,'') : declaredPractice ? text.replace(/\bkhong (?:theo|dung|theo dung|phai) (?:mau|form|format)\b/, '').replace(/\s+/g, ' ').trim() : text;
  if (!noGeneration && (/đừng/iu.test(message) || /\b(?:khong|ko|chua)\b/.test(reading))) {
    if(/^dung han (?:tao|sinh) de,? khong can tiep tuc$/.test(text)) return done(meaning('CANCEL_GENERATION'));
    return {kind:'defer'};
  }
  if (context.intake?.missing && !/[?？]\s*$/.test(message)) {
    const choice = namedTemplate(text, context.formats);
    if (choice) return done(meaning('PREPARE_EXAM', choice));
  }
  if (shortSubjectIntake(text, context.formats)) return {kind:'defer'};
  const structure = /^(?:xem cau truc|cau truc|de .* (?:co )?bao nhieu cau|thpt .*bao nhieu cau)/.test(reading);
  const request = reading.match(/^(tao|soan|ra|gen|chuan bi|chon|doi sang)(?: (?:mot|1))? (?:de(?: thi)? ?)?(.*)$/)
    ?? reading.match(/^(lam cho) (?:co|thay|toi|minh|tao|tui|to|em|t) (?:mot|1) de(?: thi)?(?: |$)(.*)$/);
  const practiceRequest = reading.match(/^(tim(?: kiem)?(?: tren (?:web|mang))?|tao|soan|ra|gen|chuan bi|chon|luyen)(?: (?:de|bai(?: luyen)?|tap))*\s+(.+)$/);
  const waitingForType = context.intake?.missing === 'family' && context.intake.requestGeneration && !/[?？]\s*$/.test(message);
  if ((practiceRequest || declaredPractice || structure || waitingForType) && !mentionedFamilies(reading).some(family => family !== 'custom')) {
    const practice = declaredPractice ?? matchAdjacentTopic(reading);
    if (practice) {
      const unsupported = unsupportedPracticeMode(practice.id, reading);
      if (unsupported) return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'UNSUPPORTED', reply: unsupported}));
      if (structure || (practiceRequest && /[?？]\s*$/.test(message))) {
        const reply = 'Bài luyện ' + practice.label + ' cho chọn ' + PRACTICE_LIMITS.countMin + '–' +
          PRACTICE_LIMITS.countMax + ' câu và ' + PRACTICE_LIMITS.minutesMin + '–' + PRACTICE_LIMITS.minutesMax + ' phút.';
        return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'QUESTION', reply}));
      }
      const input = practiceName(practiceRequest?.[2] ?? (declaredPractice && exam ? exam.trim() : reading));
      if (/\b\d+\s*(?:cau|phut)?\s+(?:hay|hoac)\s+\d+\s*(?:cau|phut)\b/.test(input)) {
        return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'AMBIGUOUS',
          reply: 'Bạn muốn chốt số câu và thời lượng nào cho bài luyện?'}));
      }
      const {parameters, tail} = practiceNumbers(input);
      const term = [practice.label, ...practice.terms].find(option =>
        fold(option).replace(/[,.;:]/g, ' ') === tail.replace(/\s+(?:tu do|tuy chinh|ngau nhien|freestyle|khong theo mau)$/, ''));
      if (term) {
        parameters.topic = term;
        if (practiceRequest?.[1].startsWith('tim')) parameters.sourcePreference = 'web';
        const frame = meaning('PREPARE_PRACTICE', parameters);
        if (noGeneration) frame.constraints.push('NO_GENERATION');
        return done(frame);
      }
    }
  }
  if(structure || request) {
    const rawTail = request?.[2] ?? reading.replace(/^(?:xem cau truc|cau truc)\s*/, '').replace(/^(?:de )?/,'').replace(/\s+(?:co )?bao nhieu cau\??$/,'');
    const alternatives = rawTail.split(/\s+(?:hay|hoac)\s+/);
    if (alternatives.length > 1 && alternatives.every(choice => namedTemplate(choice, context.formats) || matchAdjacentTopic(choice))) {
      return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'AMBIGUOUS',
        reply: 'Bạn muốn dùng mẫu nào trong các lựa chọn vừa nêu? Mình sẽ chuẩn bị theo mẫu bạn chọn.'}));
    }
    let tail = rawTail.replace(/^(?:(?:theo |tu )?mau|thi thu|thu)(?:\s+|$)/, '');
    const parameters: Slots = {};
    const families = mentionedFamilies(tail);
    if (families.length === 1 && families[0] === 'custom') return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'UNSUPPORTED', reply: freeformHelp}));
    const dimensions = practiceNumbers(tail);
    Object.assign(parameters, dimensions.parameters);
    tail = dimensions.tail;
    const grade = tail.match(/\blop\s+(\d+)\b/);
    if (grade) { parameters.grade = Number(grade[1]); tail = tail.replace(grade[0], ' '); }
    if(/\b(?:moi|khac)\b/.test(tail)){parameters.fresh=true;tail=tail.replace(/\b(?:moi|khac)\b/g,' ');}
    const choice = namedTemplate(tail, context.formats);
    if (tail.replace(/[,.;:?!]/g, '').trim() && !choice) return {kind:'defer'};
    Object.assign(parameters, choice);
    const frame=meaning(structure?'READ_EXAM_STRUCTURE':request?.[1] && ['tao','soan','ra','gen','lam cho'].includes(request[1])?'REQUEST_GENERATION':'PREPARE_EXAM',parameters,structure||/[?？]\s*$/.test(message)?'QUESTION':request?.[1]==='doi sang'?'CORRECT':'REQUEST');
    if(noGeneration) frame.constraints.push('NO_GENERATION');
    return done(frame);
  }
  const version=text.match(/^(xem|khoi phuc) phien ban (dau tien|truoc|\d+)$/);
  if(version) return done(meaning(version[1]==='xem'?'INSPECT_VERSION':'RESTORE_VERSION',/^\d+$/.test(version[2])?{version:Number(version[2])}:{relative:version[2]==='dau tien'?'initial':'previous'}));
  const exportArtifact=text.match(/^(?:tai|xuat) (?:dap an giao vien|ma tran)(?: dang)? (json|tex|pdf|docx|md)$/);
  if(exportArtifact) return done(meaning('EXPORT_ARTIFACT',{artifact:/dap an/.test(text)?'teacher':'matrix',format:exportArtifact[1]}));
  if(/^(?:chi )?dung (?:luot )?tao lai cau hoi$/.test(text)) return done(meaning('STOP_ITEM_REGENERATION'));
  if(/^(?:xem )?(?:trang thai|tien do) tao lai cau hoi$/.test(text)) return done(meaning('READ_ITEM_REGENERATION',{},'QUESTION'));
  if(/^(?:luu chinh sua|luu cau hoi)$/.test(text)) return done(meaning('SAVE_EDITOR'));
  if (/^(?:xin chao|chao(?: em| ban| astra)?|hello|hi|helo|cam on(?: em| ban| astra)?|thanks|thank you|thank kiu)$/.test(text)) {
    return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'CONVERSATION',
      reply: /^(?:cam on|thank)/.test(text) ? 'Rất vui được giúp bạn!' : 'Chào bạn! Bạn muốn bắt đầu soạn đề hay xem lại đề đang làm?'}));
  }
  if (/^(?:ok ?ok|okie|oke|uk|u|uh|hic|alo|roi|hieu roi|tot qua|duoc roi)$/.test(text)) {
    return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'CONVERSATION',
      reply: 'Mình ở đây nếu bạn muốn xem lại đề, theo dõi tiến độ hoặc hỏi bước tiếp theo.'}));
  }
  if (/^(?:(?:lam|thuc hien) (?:cai |viec )?(?:nay|do|kia)|mo (?:cai )?(?:do|nay)|lam tiep cai do|sua (?:no|cai do|cau nay)|giup voi|khong hieu|nhu cu)$/.test(text)) {
    return done(parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'AMBIGUOUS',
      reply: 'Bạn muốn mình xem đề, sửa một câu hay soạn đề mới? Nếu đang nói tới một câu cụ thể, hãy gửi số câu và phần thi nhé.'}));
  }
  const local=fastRoute(message);
  if(!local) return {kind:'defer'};
  if('text' in local) {
    if(/^(?:upload|dinh kem file|them tai lieu tham khao)$/.test(text)) return done(meaning('UPLOAD_GUIDANCE',{},'QUESTION'));
    return {kind:'defer'};
  }
  const candidate=decisionMeaning('intents' in local?{kind:'task',intents:local.intents}:'intake' in local?{kind:'answer',intents:[],intake:local.intake}:{kind:'clarify',intents:[]},context.formats,context.intake);
  if(!candidate) return {kind:'defer'};
  // A question about an operation must not be promoted to its execution.
  if(/\b(?:co the|duoc khong|tai sao|vi sao|lam sao|the nao)\b/.test(text) || /[?？]\s*$/.test(message)) candidate.dialogueAct='QUESTION';
  if(candidate.goals[0]?.goal==='INSPECT_QUESTION' && /xem dap an/.test(text)) candidate.dialogueAct='QUESTION';
  return done(candidate);
}

// Parse only the full question reference. Extra targets, new work and ambiguous text go to interpretation.
function questionRead(text: string): Slots | undefined {
  const request = text.match(/^(?:cho )?(?:coi |xem |doc |hoi )?(dap an|loi giai|giai thich|noi dung)(?: cua)?(?: y ([abcd]))? cau(?: so)? (\d{1,3})(?: (?:o )?phan ([\w -]+?))?(?: y ([abcd]))?(?: (?:la gi|sao vay|the nao|sao lai vay))?$/);
  if (!request || (request[2] && request[5])) return;
  const [, kind, before, number, part, after] = request;
  const subItem = before ?? after;
  const section = part && sectionId(part);
  if (section && !/^(?:P[123]|TV|TA|TO|LOGIC|SCIENCE)$/.test(section)) return;
  return {
    number: Number(number),
    ...(section ? {part: section} : {}),
    ...(subItem ? {subItem} : {}),
    ...(kind === 'noi dung' ? {view: 'paper'} :
      {aspect: kind === 'dap an' ? 'answer' : 'explanation'}),
  };
}

// Only explicitly labelled options are absorbed into the request. The provider sees
// the full message when a clause cannot be represented locally.
function examDetails(clause: string): Slots | undefined {
  const plain = requestText(clause);
  const {parameters, tail} = practiceNumbers(plain);
  if (!tail && Object.keys(parameters).length) return parameters;
  const grade = /^lop ([1-9]\d?)$/.exec(plain);
  if (grade) return {grade: Number(grade[1])};
  return templateSupplement(clause);
}

function templateSupplement(clause: string): Slots | undefined {
  const text = requestText(clause);
  if (/\b(?:roi|sau do|dong thoi|va (?:tao|mo|sua|xoa|duyet|xuat|tai))\b/.test(text)) return;
  const detail = /^(?:(?:chỉ|chi) )?(chủ đề|chuyên đề|chu de|chuyen de|độ khó|do kho|yêu cầu thêm|yeu cau them|yêu cầu bổ sung|yeu cau bo sung|tập trung vào|tap trung vao|tập trung|tap trung|về|ve)\s*(?::\s*|\s+)(.+)$/iu.exec(clause);
  if (detail) {
    const label = fold(detail[1]);
    return {[label === 'do kho' ? 'difficulty' : label.startsWith('yeu cau') ? 'requirements' : 'topic']: detail[2]};
  }
  // A request like "ưu tiên từ vựng" is a note. Accessory actions remain full-turn interpretation.
  if (/^(?:uu tien|bo sung|them) (?!(?:de|mau|tai lieu|tep|file|cai dat)(?: |$))\S/.test(text)
      && !/\b(?:tai len|dinh kem|yeu cau gi|bao nhieu)\b/.test(text)) {
    return {requirements: clause};
  }
}

function practiceName(text: string) {
  return text.replace(/^(?:(?:theo |tu )?mau|thi thu|thu|tu do|tuy chinh|ngau nhien|freestyle|khong theo mau|dang|kieu|mon)\s+/, '')
    .replace(/^(?:dang|kieu|mon)\s+/, '');
}

function examRequestTail(text: string) {
  return /^(?:(?:tao|soan|ra|gen|sinh|lam|chuan bi)(?: (?:cho|giup) (?:toi|minh|tao|tui|co|thay|em))? (?:mot |1 )?|(?:mot |1 ))(?:(?:cai )?de(?: thi)?|bai (?:kiem tra|thi|luyen))(?:\s|$)(.*)$/.exec(text)?.[1];
}

function practiceAtStart(text: string) {
  const name = practiceName(text.trim()).replace(/^["“'‘]/, '');
  return listAdjacentTopics().find(topic => [topic.label, ...topic.terms].some(alias => {
    const prefix = fold(alias);
    return name === prefix || (name.startsWith(prefix) && /^[\s,.:;"”'’]/.test(name.slice(prefix.length)));
  }));
}

function practiceFromTail(tail: string) {
  const style = /\btheo (?:dang|kieu|format) (.+)$/.exec(tail);
  return practiceAtStart(tail) ?? (style && !/\b(?:tham khao|vi du|giong nhu)\b/.test(tail.slice(0, style.index))
    ? practiceAtStart(style[1]) : undefined);
}

export function requestedPractice(message: string) {
  const text = requestText(message);
  const tail = examRequestTail(text);
  return tail === undefined ? matchAdjacentTopic(text) : practiceFromTail(tail);
}

function isFreestyle(text: string) {
  return /\b(?:freestyle|khong (?:theo|dung|theo dung|phai) (?:mau|form|format)|ngoai (?:danh muc|mau|form|format)|tu thiet (?:lap|ke))\b/.test(text)
    || /^(?:(?:mon )?[\w ]{1,35} )?(?:tu do|tuy chinh|ngau nhien)\b/.test(text.split(/[,;:]|\b(?:chu de|chuyen de|uu tien|ve)\b/)[0]);
}

function practiceNumbers(text: string) {
  const parameters: Slots = {};
  const count = text.match(/\b(?:so cau\s*:?\s*(\d+)(?:\s*cau)?|(\d+)\s*cau)\b/);
  if (count) {
    parameters.count = Number(count[1] ?? count[2]);
    text = text.replace(count[0], ' ');
  }
  const duration = text.match(/\b(?:(?:trong|lam bai|thoi luong|thoi gian)\s*:?\s*)?(\d+)\s*(phut|gio|tieng|h)\b(?:\s*(\d+)\s*phut\b)?/);
  if (duration) {
    parameters.minutes = Number(duration[1]) * (duration[2] === 'phut' ? 1 : 60) + Number(duration[3] ?? 0);
    text = text.replace(duration[0], ' ');
  }
  return {parameters, tail:text.replace(/[,.;:/]/g, ' ').replace(/\bva\b/g, ' ').replace(/\s+/g, ' ').trim()};
}

function practiceDetails(clause: string): Slots | undefined {
  const text = requestText(clause);
  const {parameters, tail} = practiceNumbers(text);
  if (!tail && Object.keys(parameters).length) return parameters;
  if (/^(?:tim(?: kiem)? tren|dung nguon tren) (?:web|mang)$/.test(text)) return {sourcePreference: 'web'};
  if (/^khong (?:tim(?: tren)?|dung|su dung)(?: nguon tren)? (?:web|mang)$/.test(text)) return {sourcePreference: 'no_web'};
  if (/^(?:muc do|muc) /.test(text)) return {difficulty: clause.replace(/^(?:mức độ|mức|muc do|muc)\s+/iu, '')};
  if (/^(?:theo|dung|chi dung) (?:tai lieu|tep|file) (?:da )?dinh kem$/.test(text)) return {sourcePreference: 'attachments'};
  const notes = templateSupplement(clause
    .replace(/^(?:chỉ|chi) (?:phần|phan|mục|muc)\s+/iu, 'Chủ đề ')
    .replace(/^(?:chỉ|chi) (?=(?:tập trung|tap trung|về|ve)\b)/iu, ''));
  if (!notes && /^(?:kem (?:loi giai|dap an|giai thich)|chi (?:gom |co )?trac nghiem)\b/.test(text)
      && !/\b(?:roi|va (?:tao|mo|sua|xoa|duyet|xuat|tai))\b/.test(text)) return {requirements: clause};
  if (!notes) return;
  if (typeof notes.topic === 'string') return {requirements: 'Tập trung vào ' + notes.topic};
  return notes;
}

function compoundExam(message: string, context: LocalContext): Frame | undefined {
  if (/[?？]/.test(message)) return;
  const parts = message.trim().split(/\s*[,;]\s*(?:(?:rồi|roi|sau đó|sau do|và|va)\s+)?|\s+(?:rồi|roi|sau đó|sau do)\s+|\s+(?:và|va)\s+(?=\d|mở |mo |xem |chủ đề|chu de|độ khó|do kho)/iu);
  const lead = /^(.+?)(?:\s+(?:nhưng|nhung|và|va))?\s+((?:chủ đề|chu de|chuyên đề|chuyen de|độ khó|do kho|yêu cầu (?:thêm|bổ sung)|yeu cau (?:them|bo sung)|ưu tiên|uu tien|mức độ|muc do|(?:chỉ |chi )?(?:tập trung(?: vào)?|tap trung(?: vao)?|về|ve)|chỉ (?:phần|mục)|chi (?:phan|muc)|kèm lời giải|kem loi giai|không dùng web|khong dung web)(?=[:\s]|$).*)$/iu.exec(parts[0]);
  if (lead) parts.splice(0, 1, lead[1], lead[2]);
  if (parts.length < 2 || parts.some(part => !part.trim())) return;
  const first = classifyLocal(parts[0], context, false);
  if (first.kind !== 'resolved' || first.frame.goals.length !== 1) return;
  const root = first.frame.goals[0];
  const practice = root.goal === 'PREPARE_PRACTICE';
  if ((!practice && root.goal !== 'REQUEST_GENERATION') || first.frame.constraints.length) return;
  const parameters = {...root.parameters};
  const followups: Goal[] = [];
  for (const fragment of parts.slice(1)) {
    const clause = fragment.trim();
    const detail = followups.length ? undefined : (practice ? practiceDetails(clause) : examDetails(clause));
    if (detail) {
      for (const [key, value] of Object.entries(detail)) {
        if (practice && key === 'requirements' && typeof parameters[key] === 'string' && parameters[key] !== value) {
          parameters[key] += '\n' + value;
          continue;
        }
        if (parameters[key] !== undefined && parameters[key] !== value) {
          return parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'AMBIGUOUS',
            reply: 'Mình thấy hai thông số khác nhau cho cùng một đề. Bạn muốn giữ số câu, thời gian hoặc yêu cầu nào?'});
        }
        parameters[key] = value;
      }
      continue;
    }
    if (practice) return;
    const found = classifyLocal(clause, context, false);
    if (found.kind !== 'resolved' || found.frame.goals.length !== 1 || found.frame.constraints.length) return;
    const step = found.frame.goals[0];
    if (step.goal !== 'VIEW_EXAM' && !approvalGoals.has(step.goal)) return;
    followups.push(step);
  }
  if (followups.length >= registry.limits.goalsPerTurn) return;
  return parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'REQUEST',
    goals: [{goal: root.goal, parameters}, ...followups]});
}

function compoundRead(text: string): Frame | undefined {
  const clauses = text.split(/\s*;\s*|,?\s+(?:sau do|roi|va)\s+/);
  if (clauses.length < 2 || clauses.length > registry.limits.goalsPerTurn) return;
  const goals: Goal[] = [];
  for (const clause of clauses) {
    const phrase = requestText(clause);
    const reading = quickRead(phrase);
    if (reading && (GOALS[reading.goal].effect === 'read' || reading.goal === 'VIEW_EXAM') && reading.goal !== 'CAPABILITY_INQUIRY') {
      goals.push({goal: reading.goal, parameters: reading.parameters});
      continue;
    }
    const reference = questionRead(phrase);
    if (!reference) return;
    goals.push({goal: 'INSPECT_QUESTION', parameters: reference});
  }
  const itemCount = goals.filter(goal => goal.goal === 'INSPECT_QUESTION').length;
  if (itemCount && itemCount !== goals.length) return;
  const unique = [...new Map(goals.map(goal => [JSON.stringify(goal), goal])).values()];
  return parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'REQUEST', goals: unique});
}

/** Guard explicit input boundaries independently of how a provider classified the message. */
export function guardInferredMeaning(message: string, frame: Frame): Frame {
  // A model may explain a pending action. Only a local, explicit confirmation can execute it.
  if (frame.dialogueAct === 'CONFIRM') {
    return parseCanonical({schemaVersion: SEMANTIC_VERSION, dialogueAct: 'AMBIGUOUS',
      reply: 'Nếu muốn thực hiện bước đang chờ, hãy bấm Xác nhận hoặc nhắn “Xác nhận”.'});
  }
  if (frame.goals.every(goal => goal.prohibited || GOALS[goal.goal].effect === 'read') &&
      frame.dialogueAct !== 'CANCEL') return frame;

  const text = requestText(message);
  const oneClause = !/[,;\n]|\b(?:roi|va|nhung)\b/.test(text);
  // Keep the accented imperative "dừng" distinct from the negative "đừng".
  const stopping = /\bdừng\b/iu.test(message) && frame.goals.every(goal =>
    goal.prohibited || GOALS[goal.goal].effect === 'read' || ['PAUSE_GENERATION', 'CANCEL_GENERATION'].includes(goal.goal));
  const negative = !stopping && /^(?:dung(?: co)?|khong(?: muon| can| duoc)?|ko|k|chua(?: can)?)\s+(?:mo|tao|sinh|duyet|xuat|tai|sua|xoa|gui|kiem tra|tiep tuc|chon|tam dung)\b/.test(text);
  const example = /^(?:neu|gia su|vi du|thuong thi|toi dang trich)\b/.test(text) ||
    /^["“«\x60].*["”»\x60]$/su.test(message.trim());
  const asksHow = /^(?:cach|huong dan|lam the nao|lam sao|tai sao|vi sao)\b/.test(text);
  const asksPermission = /\b(?:duoc (?:khong|ko|k|hong|hem)|dc (?:khong|ko|k|hong))$/.test(text) ||
    (/[?？]\s*$/.test(message) && frame.goals.some(goal => GOALS[goal.goal].effect === 'inference'));
  if (example || asksHow || (negative && oneClause)) {
    const constraints = [...new Set([...frame.constraints, 'NO_EXECUTION' as const])];
    return {...frame, constraints};
  }
  if (asksPermission && frame.dialogueAct !== 'QUESTION') return {...frame, dialogueAct: 'QUESTION'};
  return frame;
}

export type Plan = {kind:'text';text:string} | {kind:'confirm'} | {kind:'cancel'} |
  {kind:'intake';proposal:ExamIntake;information:boolean;start:boolean;after:ExamView[];reviewLater:boolean} | {kind:'inspect';targets:Slots[]} |
  {kind:'task';intents:Intent[]} | {kind:'practice';parameters:Slots} |
  {kind:'guide';topic:GuideTopic;subject?:string;family?:string};
export function planMeaning(frame:Frame,recent?:{number:number;part?:string},missing?:Intake['missing']):Plan {
  const stop=(text:string):Plan=>({kind:'text',text});
  if(frame.constraints.some(item=>['NO_EXECUTION','CONDITIONAL','NEGATED','CONTRADICTORY'].includes(item))) return stop('Yêu cầu có điều kiện hoặc mâu thuẫn. Thầy cô muốn thực hiện bước nào? Em chưa thay đổi dữ liệu.');
  if(frame.dialogueAct==='CONFIRM') return {kind:'confirm'};
  if(frame.dialogueAct==='CANCEL') return {kind:'cancel'};
  if(['CONVERSATION','GUIDANCE'].includes(frame.dialogueAct)&&!frame.goals.length) return stop(frame.reply??'Mình có thể cùng bạn xem đề hiện tại, theo dõi tiến độ hoặc chuẩn bị yêu cầu tiếp theo.');
  if(['UNSUPPORTED','OUT_OF_SCOPE','AMBIGUOUS'].includes(frame.dialogueAct)||!frame.goals.length) return stop(frame.reply??'Mình chưa xác định được mục tiêu. Bạn muốn xem thông tin, chỉnh sửa đề hiện tại hay chuẩn bị đề mới?');
  const excluded=frame.goals.filter(goal=>goal.prohibited);
  const goals=frame.goals.filter(goal=>!goal.prohibited);
  const signature=(value:Slots)=>JSON.stringify(Object.entries(value).sort(([a],[b])=>a.localeCompare(b)));
  if(goals.some(goal=>excluded.some(other=>(goal.goal===other.goal&&signature(goal.parameters)===signature(other.parameters))||
    (GOALS[goal.goal].effect!=='read'&&GOALS[other.goal].effect!=='read'&&goal.parameters.number!==undefined&&goal.parameters.number===other.parameters.number&&
      (!goal.parameters.part||!other.parameters.part||sectionId(String(goal.parameters.part))===sectionId(String(other.parameters.part))))))) return stop('Cùng một thao tác hoặc câu hỏi đang được yêu cầu sửa và bị cấm sửa. Thầy cô hãy làm rõ trước.');
  if(!goals.length)return stop('Đã giữ nguyên trạng thái theo yêu cầu.');
  const definitions=goals.map(goal=>GOALS[goal.goal]);
  if(frame.dialogueAct==='GUIDANCE' && definitions.some(def=>def.effect!=='read'))
    return stop('Bạn muốn mình chỉ cách chọn mẫu, thêm tài liệu hay xem lại đề?');
  if(['CONVERSATION','INFORM'].includes(frame.dialogueAct)&&goals.some(goal=>GOALS[goal.goal].effect!=='read'&&!(goal.goal==='PREPARE_EXAM'&&missing)))return stop('Mình đã ghi nhận thông tin, chưa thay đổi đề hay chạy tác vụ. Bạn muốn mình thực hiện thao tác nào?');
  const noAI=frame.constraints.includes('NO_GENERATION');
  if(noAI && definitions.some(def=>def.effect==='inference' && !['PREPARE_EXAM','REQUEST_GENERATION'].includes(goals[definitions.indexOf(def)].goal))) return stop('Yêu cầu không gọi AI đang có hiệu lực. Em chưa kiểm tra hay tạo lại nội dung.');
  const tailStart = goals.findIndex(goal => !intakeGoals.has(goal.goal));
  const intake = tailStart < 0 ? goals : goals.slice(0, tailStart);
  const tail = tailStart < 0 ? [] : goals.slice(tailStart);
  const start = intake.some(goal => goal.goal === 'REQUEST_GENERATION') && !noAI;
  if (intake.length) {
    if (tail.length && (!start || frame.dialogueAct !== 'REQUEST' ||
        tail.some(goal => (goal.reference && goal.reference !== 'current') ||
          (goal.goal === 'VIEW_EXAM' ? !['paper', 'review', 'pdf'].includes(String(goal.parameters.view)) : !approvalGoals.has(goal.goal))))) {
      return stop('Bạn muốn soạn đề trước, hay thao tác với một đề đã có? Hãy cho mình biết bước nào đi trước để chọn đúng đề.');
    }
    const parameters:Slots={};
    for(const item of intake) for(const [key,val] of Object.entries(item.parameters)) {
      if(parameters[key]!==undefined && parameters[key]!==val)return stop(`Thông tin về ${examFieldLabels[key] ?? 'cấu hình'} chưa thống nhất. Bạn muốn giữ yêu cầu nào?`);
      parameters[key]=val;
    }
    if (parameters.family === 'custom') return stop(freeformHelp);
    if (parameters.family === 'vact' && parameters.subject && parameters.subject !== 'Tổng hợp') {
      return stop('V-ACT là đề tổng hợp. Bạn muốn dùng mẫu V-ACT đầy đủ hay chọn đề THPT theo môn?');
    }
    const information=frame.dialogueAct==='QUESTION'||intake.every(goal=>goal.goal==='READ_EXAM_STRUCTURE');
    if(!information&&frame.dialogueAct==='INFORM'&&!missing)return stop('Em đã ghi nhận thông tin. Thầy cô muốn xem cấu trúc hay chuẩn bị một đề mới? Chưa có bước cấu hình đang chờ để điền thông tin này.');
    const after = tail.filter(goal => goal.goal === 'VIEW_EXAM').map(goal => goal.parameters.view as ExamView);
    return {kind:'intake',proposal:{mode:information?'structure':'request',...parameters,...(frame.constraints.includes('NO_WEB')&&parameters.sourcePreference!=='attachments'?{sourcePreference:'no_web'}:{})} as ExamIntake,
      information,start:!information&&start,after:[...new Set(after)],reviewLater:tail.some(goal => approvalGoals.has(goal.goal))};
  }
  if(frame.dialogueAct==='QUESTION' && definitions.some(def=>def.effect!=='read')) return stop('Em chưa thực hiện thao tác. Thao tác này cần đúng đề/câu và xác nhận khi có sửa dữ liệu hoặc dùng AI.');
  if(definitions.some(def=>!def.dialogueActs.includes(frame.dialogueAct))) return stop('Thầy cô đang hỏi thông tin hay muốn thực hiện thao tác? Em chưa thay đổi dữ liệu.');
  if(goals.every(goal=>goal.goal==='INSPECT_QUESTION')) {
    const targets:Slots[]=[];
    for(const goal of goals) {
      if(goal.reference==='previous'||goal.reference==='recent') {
        if(!recent)return stop('Chưa có câu vừa xem còn hiệu lực. Hãy ghi số câu và phần thi.');
        if((goal.parameters.number!==undefined&&goal.parameters.number!==recent.number)||(goal.parameters.part!==undefined&&sectionId(String(goal.parameters.part))!==sectionId(recent.part??'')))return stop('Tham chiếu câu vừa xem không khớp số/phần đã nêu.');
        targets.push({...goal.parameters,...recent});
      } else targets.push(goal.parameters);
    }
    return {kind:'inspect',targets};
  }
  if(goals.length===1 && goals[0].goal==='PREPARE_PRACTICE')return frame.constraints.includes('NO_WEB')&&goals[0].parameters.sourcePreference!=='attachments'?{kind:'practice',parameters:{...goals[0].parameters,sourcePreference:'no_web'}}:{kind:'practice',parameters:goals[0].parameters};
  if (goals.length === 1 && goals[0].goal === 'CAPABILITY_INQUIRY') {
    const { helpTopic, subject, family } = goals[0].parameters;
    if (!helpTopic) return stop(productOverview());
    return {kind:'guide', topic: helpTopic as GuideTopic,
      subject: typeof subject === 'string' ? subject : undefined,
      family: typeof family === 'string' ? family : undefined};
  }
  const intents:Intent[]=[];
  for(const goal of goals) {
    const def=GOALS[goal.goal];
    if(!('capability' in def))return stop('Mục tiêu này cần làm rõ riêng trước khi điều khiển đề.');
    let args=goal.parameters;
    if(goal.reference==='previous'||goal.reference==='recent') {
      if(!recent||goals.some(item=>item.goal==='OPEN_WORKSPACE'))return stop('Hãy mở đề đích rồi chỉ rõ câu cần thao tác.');
      if((args.number!==undefined&&args.number!==recent.number)||(args.part!==undefined&&sectionId(String(args.part))!==sectionId(recent.part??'')))return stop('Số câu/phần thi không khớp tham chiếu câu vừa xem. Hãy chỉ rõ mục tiêu.');
      args={...args,...recent};
    }
    const intent={id:def.capability,args} as Intent;
    if(!validIntent(intent))return stop(`Cần bổ sung thông tin cho: ${def.meaning}.`);
    intents.push(intent);
  }
  return {kind:'task',intents};
}
