import documentPolicy from '../../../src/exam_baseline/resources/input_documents_v1.json' with { type: 'json' };
import type { ConnectionStatus } from '../services/connection.ts';
import type { ExamSession } from '../state/examSessions.ts';
import type { ExamFormat } from '../types/exam.ts';
import type { ChatSupport } from './chatSituations.ts';
import { activeGeneration } from './lifecycle.ts';
import { liveStatusText, type LiveWorkspace } from './liveState.ts';

type Context = {
  session?: ExamSession;
  live?: LiveWorkspace;
  liveUnavailable?: boolean;
  editor: boolean;
  pending: boolean;
  confirmInChat?: string;
  itemRunning: boolean;
  openSetup: boolean;
  canApprove: boolean;
  formats: ExamFormat[];
  connection?: Pick<ConnectionStatus, 'configured' | 'verified' | 'configurationError' | 'lastFailure'> | null;
};

const generationTypes = new Set<ChatSupport['type']>([
  'next_step', 'generation_start', 'generation_slow', 'generation_error', 'generation_done',
  'generation_paused', 'generation_resume', 'generation_cancelled', 'paper_missing', 'answer_missing',
]);
export const needsGenerationState = (type: ChatSupport['type']) => generationTypes.has(type);
export const needsConnectionState = (type: ChatSupport['type']) => type === 'connection' || type === 'key_saved';

const inLibrary = 'Mở Tủ đề ở thanh bên và chọn đúng tên đề. Nếu vừa tải lại trang, hãy kiểm tra danh sách đã tải xong.';
const questionHint = 'Bạn muốn xem hay sửa câu nào? Gửi thao tác, số câu và phần thi, ví dụ “Xem đáp án câu 2 phần II”.';
const openConnection = 'Mở Kết nối AI ở góc trên để kiểm tra. Nhập key trong ô kết nối của app.';
const inspectPaper = 'Mở Đề thi và Xem đáp án để rà lại câu hỏi, sau đó kiểm tra bản xem trước PDF.';
const reportError = 'Bạn thấy thông báo ở bước tạo đề, đính kèm, lưu câu hay tải tệp? Gửi mình dòng báo lỗi đang hiện để kiểm tra đúng chỗ.';

function planningHelp(code: string) {
  switch (code) {
    case 'mas_document_original_missing':
      return 'Hãy bỏ tệp đính kèm cũ rồi đính kèm lại tệp gốc để lập kế hoạch.';
    case 'mas_matrix_conflict':
      return 'Đề đang dùng nhiều ma trận. Hãy chọn một ma trận rồi soạn lại.';
    case 'mas_matrix_format':
      return 'Hãy lưu ma trận dưới dạng CSV hoặc DOCX rồi đính kèm lại.';
    case 'mas_file_count_limit': case 'mas_file_bytes_limit': case 'mas_total_bytes_limit':
      return 'Tài liệu quá nhiều hoặc quá lớn. Hãy giữ lại phần bạn muốn dùng cho đề rồi đính kèm lại.';
    case 'mas_plan_blocked': case 'mas_plan_incompatible':
      return 'Chưa lên được kế hoạch cho đề này. Hãy kiểm tra ma trận có khớp mẫu đề hoặc ghi rõ phần kiến thức cần ra.';
    default:
      return 'Bước lập kế hoạch chưa xong. Hãy xem thông báo trên đề để biết cần sửa yêu cầu hay đính kèm lại tài liệu.';
  }
}

function providerHelp(code?: string) {
  switch (code) {
    case 'provider_auth_error': case 'provider_access_denied': case 'provider_not_configured':
      return 'Dịch vụ AI từ chối kết nối hoặc chưa có thiết lập phù hợp. Hãy mở Kết nối AI để kiểm tra key và thông báo chi tiết.';
    case 'model_not_configured': case 'provider_not_found':
      return 'Dịch vụ không tìm thấy lựa chọn AI hiện tại. Hãy kiểm tra thiết lập trong Kết nối AI.';
    case 'provider_quota_exhausted': case 'spend_limit_exceeded':
      return 'Dịch vụ đã báo hết lượt hoặc chạm hạn mức đang dùng. Kiểm tra hạn mức trước khi thử lại.';
    case 'provider_rate_limited': case 'provider_capacity':
      return 'Dịch vụ đang bận hoặc nhận quá nhiều yêu cầu. Đợi một chút, rồi kiểm tra đề trước khi thử lại.';
    case 'provider_timeout': case 'provider_gateway_timeout': case 'provider_unreachable':
      return 'Chưa nhận được phản hồi đúng lúc. Mở đề để xem yêu cầu trước còn chạy hay đã dừng rồi mới thử lại.';
    case 'provider_connect_timeout': case 'provider_connection_failed': case 'network_error':
      return 'Kết nối bị gián đoạn. Kiểm tra mạng và trạng thái đề trước khi bấm lại.';
    default:
      return undefined;
  }
}

export function supportReply(intent: ChatSupport, context: Context): string {
  const {session, live, editor, pending, openSetup, formats} = context;
  const lifecycle = live?.lifecycle ?? session?.progress?.status ??
    (session?.status === 'complete' ? 'completed' : session?.status === 'error' ? 'failed' : 'draft');
  const running = activeGeneration(lifecycle as NonNullable<ExamSession['progress']>['status']) ||
    (!live && session?.status === 'generating' && lifecycle === 'draft');
  const paper = live?.artifactAvailable ?? Boolean(session?.package);
  const approved = live?.approved ?? Boolean(session?.package?.approved);
  const count = session?.inputDocuments?.length ?? 0;
  const intake = session?.intake;
  const format = formats.find(item => item.available && item.id === (intake?.formatId ?? session?.lastParams?.formatId));
  const savedStatus = live ? liveStatusText(live, intent.type === 'generation_slow') : undefined;
  if (context.liveUnavailable) {
    return 'Mình chưa lấy được tiến độ mới nhất. Mở bảng tiến độ của đúng đề và kiểm tra lượt hiện tại trước khi bấm tạo lại.';
  }
  const observed = (help: string) => savedStatus ? savedStatus + '\n\n' + help : help;
  const eligible = !editor && paper && !session?.artifactChanged;
  const previewReady = session?.preview?.status === 'ready' && session.preview.revision === session.package?.revision &&
    session.preview.contentHash === session.package?.contentHash;
  const requestMissing = intake?.missing === 'subject'
    ? 'Bạn muốn soạn môn nào? Gửi tên môn, ví dụ “Tiếng Anh”.'
    : 'Bạn muốn dùng dạng đề nào? Mở Soạn từ mẫu để xem các mẫu đang có.';
  const errorCode = live ? live.errorCode : session?.progress?.error?.code ?? session?.errorCode;
  const failure = errorCode?.startsWith('mas_')
    ? (session?.errorCode === errorCode ? session?.error : undefined) ??
      (session?.progress?.error?.code === errorCode ? session?.progress?.error?.message : undefined) ??
      planningHelp(errorCode)
    : providerHelp(errorCode);

  switch (intent.type) {
    case 'next_step':
      if (editor) return 'Bạn đang chỉnh một câu. Kiểm tra nội dung rồi bấm Lưu nếu đã xong.';
      if (running) return observed('Mình đang xử lý đề này. Bạn có thể nhắn “Tạm dừng” nếu cần nghỉ.');
      if (context.confirmInChat) return 'Nhắn “' + context.confirmInChat + '” để bắt đầu, hoặc nói phần muốn đổi.';
      if (pending) return 'Có một thao tác đang chờ. Xem lại nội dung rồi nhắn “Xác nhận” nếu muốn tiếp tục.';
      if (lifecycle === 'failed') return observed(failure ?? 'Mở bảng tiến độ để xem lỗi của lượt soạn. Nếu muốn mình xem cùng, gửi dòng thông báo đang hiện.');
      if (lifecycle === 'paused' || lifecycle === 'interrupted') return observed('Mở đúng đề và dùng Tiếp tục nếu nút đó đang hiện.');
      if (paper) return observed(approved ? 'Bản đang xem đã được duyệt. Mở mục tải xuống để chọn loại tệp.' : inspectPaper);
      if (intake?.missing) return requestMissing;
      if (openSetup) return 'Bạn đang mở cấu hình. Chọn mẫu và bấm “Tạo đề thi” khi sẵn sàng.';
      if (intake?.formatId) return 'Bạn đã chọn dạng đề. Nhắn “Soạn đề” để mình tóm tắt yêu cầu cho bạn chốt.';
      return 'Bấm Soạn từ mẫu, rồi chọn dạng đề và môn bạn cần. Nếu đã có đề, mở Tủ đề để chọn lại.';
    case 'unclear':
      return editor ? 'Bạn muốn đổi nội dung, đáp án hay lời giải của câu đang mở?' :
        pending ? 'Bạn muốn mình giải thích nội dung đang chờ, hay muốn xác nhận bước đó?' :
        intake?.missing ? requestMissing : 'Bạn muốn xem đề, sửa một câu hay tạo đề mới? Nếu đang nói tới một đề khác, gửi tên đề giúp mình.';
    case 'missing_subject':
      return intake?.subject && intake.missing !== 'subject'
        ? 'Cấu hình hiện chọn môn ' + intake.subject + '. Bạn muốn giữ môn này hay đổi sang môn nào?'
        : intake?.missing === 'subject' ? requestMissing :
          'Bạn muốn đề môn nào, theo dạng nào? Mở Soạn từ mẫu để xem danh sách hoặc nhắn như “Soạn đề Tiếng Anh THPT”.';
    case 'missing_format': case 'unsupported': {
      const available = formats.filter(item => item.available).map(item => item.displayName);
      const inventory = available.length ? ' Mẫu đang có gồm ' + available.join(', ') + '.' : '';
      return (intent.type === 'unsupported' ? 'Bạn gửi tên môn và dạng đề cần làm để mình kiểm tra xem có mẫu khớp.' :
        'Bạn muốn soạn đề môn nào và theo dạng nào? Ví dụ “Soạn đề Toán THPT” hoặc “Chọn V-ACT”.') + inventory;
    }
    case 'template_limits':
      return format ? 'Mẫu ' + format.displayName + ' có sẵn ' + format.totalQuestions + ' câu trong ' + format.durationMinutes +
        ' phút. Bạn có thể giữ mẫu này và gửi thêm chủ đề hoặc yêu cầu riêng trong chat.' :
        'Một số mẫu có số câu và thời gian cố định. Bạn đang dùng mẫu nào? Mở Soạn từ mẫu để xem thông số từng mẫu.';
    case 'bare_count': case 'bare_minutes': {
      const quantity = intent.value + (intent.type === 'bare_count' ? ' câu' : ' phút');
      if (intake?.missing) return 'Bạn đang nhắc đến ' + quantity + '. ' + requestMissing;
      if (format) return 'Mẫu đang chọn có ' + format.totalQuestions + ' câu, ' + format.durationMinutes +
        ' phút. Bạn muốn đổi cấu hình thành ' + quantity + ' hay chỉ đang hỏi thông số của mẫu?';
      return 'Bạn muốn đề có ' + quantity + ', hay đang hỏi về đề hiện tại? Cho mình thêm tên mẫu hoặc môn nhé.';
    }
    case 'requirements':
      return 'Bạn có thể nhắn thêm chủ đề, độ khó hoặc nguồn muốn dùng. Ví dụ “Chỉ phần hàm số, mức vừa, theo tài liệu đính kèm”.';
    case 'confirmation':
      if (context.confirmInChat) return 'Mình đang chờ bạn chốt mẫu đề. Nhắn “' + context.confirmInChat + '” để bắt đầu.';
      return pending ? 'Có một thao tác đang chờ. Đọc nội dung cạnh nút Xác nhận và kiểm tra đúng đề hoặc đúng câu trước khi bấm.' :
        'Hiện mình không thấy thao tác nào đang chờ xác nhận ở đề này. Bạn muốn kiểm tra bước nào?';
    case 'generation_start':
      if (running) return observed('Yêu cầu đã vào lượt soạn. Theo dõi tiến độ tại đây, không cần bấm tạo thêm.');
      if (lifecycle === 'failed') return observed(failure ?? 'Kiểm tra thông báo ở bảng tiến độ trước khi thử lại.');
      if (lifecycle === 'completed') return observed(inspectPaper);
      if (lifecycle !== 'draft') return observed('Mở bảng tiến độ của đúng đề để xem lượt trước và các nút đang khả dụng.');
      if (context.confirmInChat) return observed('Nhắn “' + context.confirmInChat + '” để bắt đầu.');
      return observed('Mình chưa thấy lượt soạn đang chạy. Nhắn “Soạn đề” kèm môn hoặc tên mẫu để mình chuẩn bị.');
    case 'generation_slow':
      return observed(running ? 'Bạn có thể để đề tiếp tục chạy và xem lại bảng tiến độ. Đủ số câu vẫn còn bước kiểm tra trước khi bản đề sẵn sàng.' :
        lifecycle === 'completed' ? inspectPaper : 'Bạn đang xem đề nào? Mở đúng đề trong Tủ đề để kiểm tra lượt soạn gần nhất.');
    case 'generation_error':
      if (running) return observed('Lượt soạn vẫn đang chạy. Nếu app hiện báo lỗi, gửi mình dòng thông báo để xem cùng.');
      if (lifecycle === 'failed' || (!live && session?.errorCode)) {
        return observed(failure ?? 'Mình chưa xác định được nguyên nhân từ trạng thái hiện có. Gửi dòng báo lỗi đang hiện ở bảng tiến độ để mình xem đúng chỗ.');
      }
      return observed(reportError);
    case 'generation_done':
      return observed(lifecycle === 'completed' ? (approved
        ? 'Bản hiện tại đã duyệt. Bạn có thể chọn loại tệp để tải xuống.' : inspectPaper)
        : running ? 'Bạn chờ bảng tiến độ báo hoàn tất rồi mở Đề thi. Nếu có bản cũ, nó vẫn có thể đang hiển thị.' :
          'Hiện chưa xác nhận được lượt soạn đã xong. Mở bảng tiến độ của đúng đề để kiểm tra.');
    case 'generation_paused':
      return observed(lifecycle === 'paused' ? 'Đề đã tạm dừng. Khi muốn làm tiếp, mở lại đúng đề và xem nút Tiếp tục.' :
        lifecycle === 'pausing' ? 'Chờ bảng tiến độ chuyển sang Đã tạm dừng để biết bước lưu đã xong.' :
          'Xem trạng thái trên bảng tiến độ. Khi còn hiện Đang soạn hoặc Đang tạm dừng, hãy đợi xác nhận đã tạm dừng.');
    case 'generation_resume':
      return observed(lifecycle === 'completed' ? inspectPaper : running ?
        'Đề đang được xử lý. Xem bảng tiến độ của lượt hiện tại trước khi gửi thêm yêu cầu.' :
        'Mở lại đúng đề trong Tủ đề. Nếu đang có nút Tiếp tục, dùng nút đó để giữ phần đã lưu. Nếu chỉ có Thử lại, đọc thông báo trước khi bấm.');
    case 'generation_cancelled':
      return observed(lifecycle === 'cancelled' ? 'Lượt đó đã dừng. Mở đúng đề để kiểm tra phần còn lưu và bản đề cũ nếu có.' :
        'Kiểm tra bảng tiến độ xem lượt đó đã báo Đã dừng chưa. Hãy mở đúng tên đề để kiểm tra phần còn lưu.');
    case 'draft_saved':
      return 'Mở lại đúng tên đề trong Tủ đề và xem phần cấu hình hoặc ô đang nhập. Nếu app đang báo lỗi lưu, giữ nội dung trên màn hình và gửi mình dòng báo lỗi.';
    case 'draft_missing':
      return inLibrary + ' Bạn còn nhớ tên đề hoặc môn không?';
    case 'paper_missing': case 'answer_missing':
      if (running && !paper) return observed('Lượt này vẫn đang soạn. Khi hoàn tất, mở Đề thi để xem câu hỏi hoặc Xem đáp án để xem lời giải đã lưu.');
      return observed(paper ? (intent.type === 'paper_missing'
        ? 'Kiểm tra bạn đang mở đúng đề trong Tủ đề, rồi chọn tab Đề thi.'
        : 'Mở Xem đáp án. Nếu chỉ một câu thiếu lời giải, gửi mình số câu và phần thi để kiểm tra đúng câu.')
        : 'Mình chưa thấy bản đề hoàn chỉnh. Kiểm tra bảng tiến độ hoặc chọn đúng đề trong Tủ đề.');
    case 'question_target': return questionHint;
    case 'question_saved':
      return editor ? 'Khung sửa câu vẫn đang mở. Kiểm tra nút Lưu và thông báo trong khung để biết thay đổi đã được ghi nhận chưa.' :
        'Mở lại đúng câu để đối chiếu nội dung. Nếu bản đề đã đổi, xem lại bản in và trạng thái duyệt trước khi tải.';
    case 'question_problem':
      return 'Giữ nội dung đang sửa trên màn hình và xem dòng báo gần nút Lưu. Nếu đề báo đã đổi, mở lại đúng câu ở bản mới trước khi lưu tiếp. Bạn đang sửa câu số mấy, phần nào?';
    case 'item_regeneration':
      return context.itemRunning ? 'Có một câu đang được tạo lại. Xem trạng thái cạnh câu hỏi và chờ kết quả trước khi bấm lại.' :
        'Hiện mình không thấy lượt tạo lại câu đang chạy ở đề này. Mở đúng câu để so với nội dung cũ. Nếu báo lỗi, gửi số câu, phần thi và dòng thông báo.';
    case 'pdf_problem': case 'pdf_wait':
      if (!session?.package) return 'Chưa có đề hoàn chỉnh để xem trước PDF. Kiểm tra bảng tiến độ của đề trước.';
      if (session.artifactChanged) return 'Bản đề vừa thay đổi. Mở lại bản hiện tại rồi vào Xem trước PDF.';
      if (previewReady) return 'Bản xem trước của phiên bản hiện tại đã sẵn sàng. Mở Xem trước PDF để xem lại.';
      if (['failed', 'unavailable'].includes(session.preview?.status ?? '')) {
        return 'Bản xem trước PDF đang gặp lỗi. Bạn vẫn có thể mở Đề thi để đọc câu hỏi. Kiểm tra thông báo ở tab Xem trước PDF, rồi dùng Thử lại nếu nút đó xuất hiện.';
      }
      return 'Mở Xem trước PDF để kiểm tra bản in của phiên bản hiện tại. Bạn có thể đọc câu hỏi trong tab Đề thi trong lúc chờ.';
    case 'download': case 'approval':
      if (editor) return 'Hãy hoàn tất câu đang chỉnh sửa rồi kiểm tra bản đề trước khi duyệt hoặc tải.';
      if (!eligible) return 'Mở bản đề hoàn chỉnh đang dùng trước. Nếu có thông báo đề đã đổi, hãy tải lại bản hiện tại.';
      if (approved) return intent.type === 'download' ?
        'Bản này đã duyệt. Chọn định dạng ở nút tải xuống rồi kiểm tra mục Tải xuống của trình duyệt. Nếu vẫn vướng, cho mình biết bạn chọn loại tệp nào.' :
        'Bản đang xem đã được duyệt. Bạn có thể tải tệp từ bản này.';
      return context.canApprove ? 'Bản đang xem chưa được duyệt. Sau khi kiểm tra đề, bấm Duyệt rồi chọn tệp cần tải.' :
        'Bản đang xem chưa được duyệt. Mở Xem trước PDF và kiểm tra bản in hiện tại để có thể duyệt.';
    case 'upload':
      return (count ? 'Đề này đang có ' + count + ' tệp đính kèm. ' : 'Mình chưa thấy tệp đính kèm trong đề này. ') +
        'Kiểm tra danh sách tài liệu cạnh ô nhập. Nếu tệp chưa hiện, chờ tải xong hoặc gửi dòng lỗi đang báo.';
    case 'upload_policy':
      return 'Mỗi đề nhận tối đa ' + documentPolicy.max_files + ' tệp, tối đa ' + documentPolicy.max_bytes / (1024 * 1024) +
        ' MB mỗi tệp. Loại được hỗ trợ gồm ' + documentPolicy.extensions.join(', ') + '. PDF tối đa ' +
        documentPolicy.max_pdf_pages + ' trang. Bạn có thể tách phần cần dùng thành tệp riêng.';
    case 'attachment_use':
      return count ? 'Đề này có ' + count + ' tệp. Kiểm tra tên tệp trong danh sách và ghi rõ “Chỉ dùng tài liệu [tên tệp]” nếu đó là nguồn bạn muốn.' :
        'Chưa thấy tài liệu ở đề này. Bấm Đính kèm, chọn tệp rồi chờ tên tệp hiện trước khi nêu yêu cầu.';
    case 'history':
      return inLibrary + ' Vào Lịch sử đề, chọn phiên bản để xem trước rồi mới quyết định có khôi phục hay không.';
    case 'revision':
      return 'Mở lại bản đề mới nhất trong Tủ đề. So lại câu vừa thay đổi và kiểm tra Xem trước PDF, vì trạng thái duyệt và tải tệp gắn với từng phiên bản.';
    case 'connection': case 'key_saved': {
      const connection = context.connection;
      if (connection === undefined) return 'Mình chưa đọc được trạng thái kết nối. Mở Kết nối AI ở góc trên để xem app đã lưu key chưa.';
      if (!connection?.configured) return openConnection;
      if (connection.configurationError) return openConnection;
      const help = providerHelp(connection.lastFailure?.code);
      if (intent.type === 'key_saved') {
        return 'App đã lưu kết nối AI. ' + (help ??
          'Bạn có thể tiếp tục trò chuyện hoặc chọn mẫu đề. Nếu soạn qua chat, bạn sẽ được xem lại yêu cầu trước khi xác nhận tạo đề.');
      }
      if (help) return help;
      return connection.verified ? 'Kết nối AI đã từng phản hồi thành công. Nếu vừa gặp lỗi, cho mình biết bạn đang chat hay tạo đề và app báo gì.' :
        'App đã lưu kết nối AI. Kết nối sẽ được kiểm tra khi bạn chủ động dùng một chức năng cần AI.';
    }
    case 'practice':
      return 'Bạn muốn luyện chủ đề nào, bao nhiêu câu và trong bao lâu? Ví dụ “Luyện phần đọc SAT, 10 câu, 20 phút”. Mình sẽ kiểm tra chủ đề trong danh mục hiện có.';
    case 'success':
      return 'Được nhé. Bạn có thể tiếp tục trên đề đang mở hoặc hỏi mình bước khác khi cần.';
  }
}
