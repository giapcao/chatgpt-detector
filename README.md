# ChatGPT Detector API

REST API này dùng FastAPI để chạy model Hugging Face
`Hello-SimpleAI/chatgpt-detector-roberta` dưới dạng text classifier.

API chạy model local trong Docker container bằng CPU. Service không proxy request
sang Hugging Face Inference API, không cần Hugging Face API token, và không gọi
Inference API ở mỗi request. Lần chạy đầu tiên container có thể tải model từ
Hugging Face Hub rồi cache lại trong Docker volume `hf-cache`. Sau khi model đã
được cache, các request `/detect` và `/detect-batch` inference local trong
container.

## Chạy bằng Docker Compose

```bash
docker compose up -d --build
```

Xem logs:

```bash
docker compose logs -f
```

## Test API

Health check:

```bash
curl http://localhost:8000/health
```

Detect một văn bản:

```bash
curl -X POST http://localhost:8000/detect \
  -H "Content-Type: application/json" \
  -d '{"text":"This is a sample text to classify."}'
```

Detect nhiều văn bản:

```bash
curl -X POST http://localhost:8000/detect-batch \
  -H "Content-Type: application/json" \
  -d '{"texts":["This is the first text.","This is the second text."]}'
```

Swagger UI của FastAPI có tại:

```text
http://localhost:8000/docs
```

ReDoc có tại:

```text
http://localhost:8000/redoc
```

OpenAPI schema có tại:

```text
http://localhost:8000/openapi.json
```

## CI/CD

Project có GitHub Actions để build/push image lên GHCR, gửi Discord notification,
deploy lên VPS qua SSH, và có flow production build/deploy thủ công theo Git tag.
Xem chi tiết cấu hình secrets trong
[`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md).

## Lưu ý

AI-generated text detector không nên được dùng như bằng chứng tuyệt đối. Kết quả
có thể sai với văn bản tiếng Việt, văn bản bị paraphrase, văn bản từ model AI
mới hơn, hoặc văn bản quá ngắn.
