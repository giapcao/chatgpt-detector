```text
Bạn là senior backend engineer. Hãy tạo một project Python FastAPI để deploy model Hugging Face dưới dạng REST API chạy bằng Docker trên CPU.

Model Hugging Face:
https://huggingface.co/Hello-SimpleAI/chatgpt-detector-roberta

Model ID:
Hello-SimpleAI/chatgpt-detector-roberta

Yêu cầu quan trọng:
- Không dùng Hugging Face Inference API.
- Không cần Hugging Face API token.
- Không gọi API của Hugging Face ở mỗi request.
- App phải load model bằng Hugging Face Transformers pipeline("text-classification").
- Model chạy local trong container bằng CPU.
- Khi container chạy lần đầu, model có thể được tải từ Hugging Face Hub và cache lại trong Docker volume.
- Sau khi model đã cache, các request /detect phải inference local trong container.

Hãy tạo đầy đủ project với các file:
- app.py
- requirements.txt
- Dockerfile
- docker-compose.yml
- .dockerignore
- README.md

Yêu cầu cho app.py:
- Dùng FastAPI.
- Dùng Pydantic để validate request body.
- Load model bằng transformers pipeline.
- MODEL_NAME = "Hello-SimpleAI/chatgpt-detector-roberta"
- device=-1 để chạy CPU.

Tạo các endpoint:
1. GET /
   - Trả về message API đang chạy.
   - Trả về link docs /docs.

2. GET /health
   - Trả về status, model, device, torch_threads.

3. POST /detect
   - Nhận JSON:
     { "text": "some text here" }
   - Validate text không được rỗng.
   - Chạy inference với truncation=True và max_length=512.
   - Trả về text_length và prediction gồm label, score.

4. POST /detect-batch
   - Nhận JSON:
     { "texts": ["text 1", "text 2"] }
   - Validate texts là list không rỗng.
   - Chạy inference với truncation=True, max_length=512, batch_size=8.
   - Trả về count và predictions.

Yêu cầu cho Docker:
- Dùng base image python:3.11-slim.
- Expose port 8000.
- Chạy app bằng:
  uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1

Set environment variables:
- OMP_NUM_THREADS=4
- MKL_NUM_THREADS=4
- TOKENIZERS_PARALLELISM=false
- HF_HOME=/app/.cache/huggingface

Trong docker-compose.yml:
- Service tên ai-detector-api.
- Map port "8000:8000".
- Mount Docker volume:
  hf-cache:/app/.cache/huggingface
- restart: unless-stopped.

requirements.txt tối thiểu gồm:
- fastapi
- uvicorn[standard]
- transformers
- torch

README.md cần có:
- API này làm gì.
- API này chạy model local trong Docker container bằng CPU.
- API này không proxy request sang Hugging Face Inference API.
- Cách build và chạy:
  docker compose up -d --build
- Cách xem logs:
  docker compose logs -f
- Cách test /health bằng curl.
- Cách test /detect bằng curl.
- Cách test /detect-batch bằng curl.
- Ghi chú rằng AI-generated text detector không nên dùng như bằng chứng tuyệt đối vì có thể sai với văn bản tiếng Việt, văn bản bị paraphrase, văn bản từ model AI mới hơn, hoặc văn bản quá ngắn.

Yêu cầu chất lượng code:
- Code đơn giản, dễ đọc.
- Có type hints nếu hợp lý.
- Có error handling cơ bản.
- Không thêm database.
- Không thêm authentication ở version đầu tiên.
- Không dùng GPU.
- Không dùng Celery, Redis, queue, hoặc service phụ.
- Không hardcode Hugging Face token.
- Không gọi HTTP request tới Hugging Face Inference API.
- Ưu tiên project chạy được ngay bằng Docker Compose.

Sau khi tạo project, hãy in ra cấu trúc thư mục và nội dung đầy đủ của từng file.
```
