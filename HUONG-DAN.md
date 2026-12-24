# Hướng dẫn dự án Job Application Agent

Tài liệu này giúp bạn cài đặt, chạy, hiểu từng phần code, rồi tự phát triển dự án qua 4 tuần.

---

## Mục lục

1. [Mục tiêu dự án](#1-mục-tiêu-dự-án)
2. [Cấu trúc thư mục](#2-cấu-trúc-thư-mục)
3. [Cài đặt](#3-cài-đặt)
4. [Chạy thử lần đầu](#4-chạy-thử-lần-đầu)
5. [Hiểu code: agent hoạt động thế nào](#5-hiểu-code-agent-hoạt-động-thế-nào)
6. [Giải thích từng file](#6-giải-thích-từng-file)
7. [Lỗi thường gặp](#7-lỗi-thường-gặp)
8. [Bài tập tuần 1](#8-bài-tập-tuần-1)
9. [Lộ trình tuần 2–4](#9-lộ-trình-tuần-24)
10. [Đưa lên GitHub và resume](#10-đưa-lên-github-và-resume)
11. [Câu hỏi phỏng vấn có thể gặp](#11-câu-hỏi-phỏng-vấn-có-thể-gặp)

---

## 1. Mục tiêu dự án

Xây một AI agent hỗ trợ đi xin việc. Agent sẽ:

- Đọc resume của bạn
- Đọc job description (từ link hoặc văn bản dán vào)
- Chấm điểm mức độ phù hợp (0–100), liệt kê kỹ năng khớp và kỹ năng còn thiếu
- Gợi ý 3–5 bullet resume viết lại cho khớp với job
- Lưu job vào tracker (SQLite) để theo dõi trạng thái ứng tuyển
- Viết nháp cover letter khi bạn yêu cầu

**Kiến thức bạn sẽ học được:** tool calling (function calling), vòng lặp agent, prompt engineering, xử lý lỗi, SQLite, viết test với LLM giả (mock), và sau này là LangGraph, FastAPI, Docker, evaluation.

---

## 2. Cấu trúc thư mục

```
job-agent/
├── main.py                 # Giao diện dòng lệnh (CLI) để chat với agent
├── job_agent/
│   ├── config.py           # Đọc cấu hình từ file .env
│   ├── agent.py            # Vòng lặp agent + system prompt  ← QUAN TRỌNG NHẤT
│   ├── tools.py            # Các tool agent được gọi + JSON schema
│   └── db.py               # Tracker lưu job bằng SQLite
├── tests/
│   └── test_agent.py       # 10 test, dùng LLM giả nên chạy offline
├── data/
│   └── resume.example.md   # Mẫu resume, copy thành resume.md
├── .env.example            # Mẫu cấu hình
├── requirements.txt
├── pytest.ini
└── README.md               # README tiếng Anh cho GitHub
```

---

## 3. Cài đặt

### 3.1. Tạo môi trường ảo

**macOS / Linux:**
```bash
cd job-agent
python -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
cd job-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3.2. Cài thư viện

```bash
pip install -r requirements.txt
```

### 3.3. Tạo file cấu hình và resume

```bash
cp .env.example .env
cp data/resume.example.md data/resume.md
```
(Windows dùng `copy` thay cho `cp`.)

Mở `data/resume.md` và dán resume thật của bạn vào. Nếu resume là file PDF, đặt nó vào `data/` rồi sửa trong `.env`:
```
RESUME_PATH=data/resume.pdf
```

### 3.4. Chuẩn bị model

**Cách A: Ollama (miễn phí, chạy trên máy)**
```bash
ollama pull qwen2.5:7b
```
Model phải hỗ trợ **tool calling**. Các lựa chọn tốt: `qwen2.5:7b`, `llama3.1:8b`, `qwen2.5:14b` (nếu máy đủ mạnh). Model nhỏ hơn 7B thường gọi tool sai.

**Cách B: OpenAI API (trả phí nhưng rẻ, thông minh hơn)**
Sửa `.env`:
```
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
```

> Code dùng chuẩn OpenAI-compatible API, nên bạn chỉ cần đổi 3 dòng trong `.env` để đổi model, không phải sửa code.

### 3.5. Chạy test để kiểm tra cài đặt

```bash
pytest -q
```
Kết quả mong đợi: `10 passed`.

---

## 4. Chạy thử lần đầu

```bash
python main.py --verbose
```

`--verbose` in ra kết quả của từng tool, rất hữu ích để học và debug.

### Các lệnh trong chat

| Lệnh | Tác dụng |
|---|---|
| Dán link job | Agent tự tải trang và phân tích |
| `<<<` ... `>>>` | Dán job description nhiều dòng |
| `/jobs` | Xem danh sách job đã lưu |
| `/reset` | Xóa lịch sử hội thoại |
| `/quit` | Thoát |

### Ví dụ một phiên

```
You: <<<
AI Engineer Intern - Acme Corp
Requirements: Python, LLMs, RAG, Docker, AWS...
>>>
  [tool] read_resume()
  [tool] save_job(company='Acme Corp', title='AI Engineer Intern', match_score=65, ...)

Agent: Match score: 65/100 ...

You: viết cover letter cho job này
  [tool] save_cover_letter(company='Acme Corp', content='Dear Hiring Manager...')

Agent: Đã lưu cover letter vào output/cover-letter-acme-corp.md

You: đánh dấu job 1 là đã nộp
  [tool] update_job_status(job_id=1, status='applied')
```

> **Lưu ý:** LinkedIn, Indeed thường chặn script tải trang. Với các trang này, hãy dùng `<<<` ... `>>>` để dán nội dung.

---

## 5. Hiểu code: agent hoạt động thế nào

### 5.1. Ý tưởng cốt lõi

LLM **không tự chạy được code**. Nó chỉ có thể *nói* "tôi muốn gọi tool X với tham số Y". Code của bạn chạy tool đó rồi gửi kết quả lại cho LLM. Lặp lại cho đến khi LLM trả lời bằng chữ.

```
        ┌─────────────────────────────────────┐
        │                                     │
        ▼                                     │
  Gửi messages + danh sách tool cho LLM       │
        │                                     │
        ▼                                     │
  LLM muốn gọi tool?                          │
     │            │                           │
    Không        Có                           │
     │            │                           │
     ▼            ▼                           │
  Trả lời     Chạy tool, thêm kết quả ────────┘
  người dùng  vào messages
```

### 5.2. Danh sách `messages` thay đổi thế nào

Đây là phần quan trọng nhất để hiểu. Sau một lượt chat, `agent.messages` trông như sau:

```python
[
  {"role": "system",    "content": "You are a job application assistant..."},
  {"role": "user",      "content": "Phân tích job này: ..."},

  # LLM yêu cầu gọi tool (chưa có câu trả lời)
  {"role": "assistant", "content": "",
   "tool_calls": [{"id": "call_1", "function": {"name": "read_resume", "arguments": "{}"}}]},

  # Kết quả tool, gắn với call_1 qua tool_call_id
  {"role": "tool", "tool_call_id": "call_1", "content": "{\"resume\": \"...\"}"},

  # LLM gọi tool tiếp
  {"role": "assistant", "content": "",
   "tool_calls": [{"id": "call_2", "function": {"name": "save_job", "arguments": "{...}"}}]},
  {"role": "tool", "tool_call_id": "call_2", "content": "{\"saved\": true, \"job_id\": 1}"},

  # LLM trả lời cuối cùng
  {"role": "assistant", "content": "Match score: 65/100 ..."}
]
```

**Quy tắc bắt buộc:** mỗi `tool_call` của assistant phải có đúng một message `role: "tool"` với `tool_call_id` tương ứng. Thiếu là API báo lỗi.

### 5.3. JSON schema: cách LLM biết có những tool nào

Trong `tools.py`, mỗi tool được mô tả bằng JSON schema:

```python
{
  "type": "function",
  "function": {
    "name": "save_job",
    "description": "Save a job to the application tracker after analysing it.",
    "parameters": {
      "type": "object",
      "properties": {
        "company": {"type": "string"},
        "match_score": {"type": "integer", "description": "0-100 fit ..."}
      },
      "required": ["company", "title"]
    }
  }
}
```

LLM đọc `description` để quyết định **khi nào** gọi tool, và đọc `parameters` để biết **truyền gì**. Viết description rõ ràng là một kỹ năng quan trọng: description mơ hồ thì agent gọi sai.

### 5.4. Nguyên tắc thiết kế

| Nguyên tắc | Ở đâu trong code | Vì sao |
|---|---|---|
| Tool chỉ lấy/lưu dữ liệu, LLM lo suy luận | `tools.py` | Tool dễ test, dễ thay model |
| Lỗi tool trả về JSON, không crash | `Toolbox.dispatch()` | LLM đọc lỗi và tự sửa |
| Giới hạn số bước | `max_steps` trong `agent.py` | Tránh lặp vô hạn, tốn tiền |
| Cấm bịa kinh nghiệm | System prompt | Resume giả = mất uy tín |
| Test bằng LLM giả | `tests/test_agent.py` | Test nhanh, miễn phí, ổn định |

---

## 6. Giải thích từng file

### `job_agent/config.py`
Đọc biến môi trường từ `.env`. Muốn thêm cấu hình mới (ví dụ `TEMPERATURE`), thêm một dòng vào class `Settings`.

### `job_agent/db.py`
Class `JobTracker` bọc SQLite với 3 hàm: `add_job`, `list_jobs`, `update_status`. Trạng thái hợp lệ: `saved`, `applied`, `interviewing`, `offer`, `rejected`.

Xem dữ liệu trực tiếp:
```bash
sqlite3 data/jobs.db "SELECT id, company, title, match_score, status FROM jobs;"
```

### `job_agent/tools.py`
- Class `Toolbox`: chứa các hàm tool và `_registry` (bảng ánh xạ tên → hàm).
- `dispatch(name, args)`: tìm hàm theo tên, chạy, luôn trả về chuỗi JSON.
- `TOOL_SCHEMAS`: mô tả các tool cho LLM.

**Thêm tool mới cần 3 bước:**
1. Viết method trong `Toolbox`
2. Thêm vào `_registry`
3. Thêm schema vào `TOOL_SCHEMAS`

(Test `test_every_schema_has_a_tool` sẽ báo lỗi nếu bạn quên bước 2.)

### `job_agent/agent.py`
- `SYSTEM_PROMPT`: hướng dẫn quy trình và luật cho agent. Đây là nơi bạn chỉnh để thay đổi hành vi.
- `JobAgent.chat()`: vòng lặp agent ở mục 5.1.
- `on_tool_call`: callback để in ra màn hình mỗi khi gọi tool (dùng trong `main.py`).

### `main.py`
Giao diện dòng lệnh. Xử lý các lệnh `/jobs`, `/reset`, `/quit` và chế độ dán nhiều dòng.

### `tests/test_agent.py`
`FakeClient` giả lập LLM bằng cách trả về các phản hồi đã soạn sẵn. Nhờ vậy bạn test được vòng lặp agent mà không cần Ollama hay API key.

---

## 7. Lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| `Connection refused` | Ollama chưa chạy | Chạy `ollama serve` hoặc mở app Ollama |
| `model not found` | Chưa pull model | `ollama pull qwen2.5:7b` |
| Agent không gọi tool, chỉ trả lời chung chung | Model không hỗ trợ tool calling hoặc quá nhỏ | Đổi sang `qwen2.5:7b`/`llama3.1:8b` hoặc OpenAI |
| `Stopped after 8 steps` | Agent lặp gọi tool | Chạy `--verbose` xem nó gọi gì; chỉnh system prompt hoặc description của tool |
| `Could not fetch page: 403` | Trang chặn script | Dán nội dung bằng `<<<` ... `>>>` |
| `Resume not found` | Chưa tạo `data/resume.md` | Xem mục 3.3 |
| Chấm điểm thất thường giữa các lần chạy | LLM có tính ngẫu nhiên | Thêm `temperature=0` vào lời gọi API (bài tập 3) |
| `ModuleNotFoundError: job_agent` khi chạy test | Chạy pytest sai thư mục | Chạy `pytest` từ thư mục gốc `job-agent/` |

---

## 8. Bài tập tuần 1

Làm theo thứ tự. Mỗi bài giúp bạn hiểu sâu hơn một phần của agent.

### Bài 1: Chạy và quan sát (30 phút)
Chạy `python main.py --verbose` với 3 job thật. Ghi lại:
- Agent gọi những tool nào, theo thứ tự nào?
- Điểm match có hợp lý không?
- Có chỗ nào agent bịa thông tin không?

### Bài 2: In toàn bộ `messages` (30 phút)
Thêm lệnh `/debug` vào `main.py` để in `agent.messages` dạng JSON đẹp. So sánh với ví dụ ở mục 5.2.

### Bài 3: Thêm `temperature` (15 phút)
Thêm `TEMPERATURE` vào `config.py`, truyền vào `client.chat.completions.create(...)`. Chạy cùng một job 3 lần với `temperature=0` và `temperature=1`, so sánh điểm.

### Bài 4: Thêm tool mới `delete_job` (1 giờ)
- Thêm hàm `delete_job` vào `JobTracker` (`db.py`)
- Thêm tool vào `Toolbox` theo 3 bước ở mục 6
- Viết test cho nó
- **Câu hỏi suy nghĩ:** có nên để agent tự xóa mà không hỏi lại không? (Gợi ý: human-in-the-loop)

### Bài 5: Structured output cho phần phân tích (1–2 giờ)
Hiện tại agent trả lời bằng văn bản tự do. Hãy thêm tool `submit_analysis` với schema gồm `match_score`, `matched_skills`, `missing_skills`, `suggested_bullets`, rồi sửa system prompt để agent luôn gọi tool này. Lợi ích: kết quả có cấu trúc, dễ lưu và dễ đánh giá ở tuần 4.

### Bài 6: Đếm token và thời gian (1 giờ)
`response.usage` chứa số token. Cộng dồn qua các bước và in ra cuối mỗi lượt chat, kèm thời gian chạy. Đây là thông tin nhà tuyển dụng rất quan tâm (chi phí và độ trễ).

### Checklist hoàn thành tuần 1
- [ ] Chạy được với ít nhất 5 job thật
- [ ] Hiểu và giải thích được `messages` thay đổi thế nào
- [ ] Làm xong bài 2, 3, 4
- [ ] `pytest` vẫn pass sau khi sửa code
- [ ] Đã push lên GitHub

---

## 9. Lộ trình tuần 2–4

### Tuần 2: LangGraph và memory
- Học khái niệm LangGraph: `StateGraph`, node, edge, conditional edge
- Viết lại vòng lặp trong `agent.py` bằng LangGraph (giữ nguyên `tools.py` và `db.py`)
- Thêm checkpointer để agent nhớ hội thoại giữa các lần chạy
- **Mục tiêu:** giải thích được vì sao dùng framework và khi nào tự viết thì tốt hơn

### Tuần 3: API, giao diện, triển khai
- Bọc agent bằng FastAPI (`POST /chat`, `GET /jobs`)
- Làm giao diện Streamlit: upload resume, dán job, xem tracker dạng bảng
- Viết `Dockerfile`, chạy bằng `docker compose`
- Deploy lên Render hoặc Railway (dùng OpenAI API vì server miễn phí không chạy nổi Ollama)
- **Mục tiêu:** có link demo để đặt lên resume

### Tuần 4: Evaluation
- Thu thập 20–50 job description thật, lưu vào `evals/jobs/`
- Tự chấm tay: điểm match hợp lý (khoảng), kỹ năng thiếu đúng
- Viết script `evals/run.py` chạy agent trên toàn bộ tập và đo:
  - Tỷ lệ gọi tool đúng thứ tự
  - Độ chính xác khi trích kỹ năng thiếu (precision/recall)
  - Tỷ lệ bịa thông tin (dùng LLM-as-judge)
  - Chi phí và thời gian trung bình
- So sánh 2–3 model, đưa bảng kết quả vào README
- **Mục tiêu:** có con số cụ thể để ghi vào resume

---

## 10. Đưa lên GitHub và resume

### Push lên GitHub
```bash
git init
git add .
git commit -m "Week 1: hand-written tool-calling agent with SQLite tracker"
git branch -M main
git remote add origin https://github.com/<username>/job-agent.git
git push -u origin main
```

> **Kiểm tra trước khi push:** file `.gitignore` đã loại `.env`, `data/resume.md`, `data/jobs.db`. Không bao giờ push API key hoặc resume thật lên GitHub công khai.

### README tốt cần có
- Một câu mô tả dự án làm gì
- GIF hoặc video demo (quay bằng [asciinema](https://asciinema.org) cho CLI, hoặc quay màn hình Streamlit)
- Sơ đồ kiến trúc
- Hướng dẫn cài đặt chạy được ngay
- Bảng kết quả evaluation (sau tuần 4)

### Ghi vào resume (mẫu, điền số liệu thật sau tuần 4)
```
Job Application Agent | Python, LangGraph, FastAPI, Docker, SQLite
- Built an LLM agent with 6 tools that analyzes job postings against a resume,
  scores fit, and drafts tailored resume bullets and cover letters
- Designed an evaluation set of [N] real job postings; improved missing-skill
  recall from [X]% to [Y]% through prompt and tool-schema iteration
- Deployed with FastAPI and Docker; tracked token cost and latency per request
  (avg [Z] s, $[W] per analysis)
```

---

## 11. Câu hỏi phỏng vấn có thể gặp

Tự trả lời được các câu này nghĩa là bạn đã hiểu dự án.

1. Tool calling hoạt động thế nào? LLM có tự chạy code không?
2. Vì sao mỗi tool result phải có `tool_call_id`?
3. Nếu tool bị lỗi thì agent của bạn xử lý ra sao?
4. Làm sao ngăn agent lặp vô hạn?
5. Làm sao ngăn agent bịa kinh nghiệm trong resume?
6. Vì sao bạn tự viết vòng lặp trước khi dùng LangGraph?
7. Bạn test một hệ thống dùng LLM (không xác định) như thế nào?
8. Bạn đánh giá chất lượng agent bằng cách nào? Dùng metric gì?
9. Nếu có 1.000 người dùng cùng lúc thì cần thay đổi gì? (SQLite → Postgres, hàng đợi, cache...)
10. Chi phí mỗi lần phân tích là bao nhiêu? Làm sao giảm?

---

*Chúc bạn làm dự án vui! Khi xong tuần 1, hãy chuyển sang tuần 2 với LangGraph.*
