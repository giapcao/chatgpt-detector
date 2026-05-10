# CI/CD Setup Guide

Guide này cấu hình GitHub Actions để build Docker image, push lên GitHub
Container Registry (GHCR), gửi thông báo Discord khi thành công, và deploy image
lên VPS qua SSH.

## Workflows

- `.github/workflows/build-and-push-ghcr.yml`
  - Chạy khi push vào branch `main`, push tag `v*`, hoặc chạy thủ công.
  - Build Docker image từ `Dockerfile`.
  - Push image lên GHCR với các tag như `latest`, `main`, `sha-xxxxxxx`, và tag
    release nếu push `v*`.
  - Gửi Discord notification nếu có secret `DISCORD_WEBHOOK_URL`.

- `.github/workflows/deploy-vps.yml`
  - Tự chạy sau khi workflow build thành công trên branch `main`.
  - Có thể chạy thủ công và chọn `image_tag`.
  - SSH vào VPS, tạo `docker-compose.yml` runtime dùng image GHCR, pull image,
    rồi chạy container.

## GitHub Repository Settings

Vào GitHub repository:

1. `Settings` -> `Actions` -> `General`.
2. Bật GitHub Actions nếu chưa bật.
3. Trong `Workflow permissions`, chọn `Read and write permissions` nếu repo hoặc
   organization đang giới hạn quyền mặc định.
4. Lưu cấu hình.

Workflow build dùng `GITHUB_TOKEN` mặc định để push package lên GHCR, nên không
cần tạo token riêng cho bước build.

## GitHub Secrets

Vào `Settings` -> `Secrets and variables` -> `Actions` -> `New repository secret`.

### Required for Discord notify

`DISCORD_WEBHOOK_URL`

Discord webhook URL của channel nhận thông báo. Tạo trong Discord bằng cách vào
channel -> `Edit Channel` -> `Integrations` -> `Webhooks` -> `New Webhook`.

### Required for VPS deploy

`VPS_HOST`

IP hoặc domain của VPS, ví dụ:

```text
203.0.113.10
```

`VPS_USER`

User dùng để SSH vào VPS, ví dụ:

```text
deploy
```

`VPS_SSH_KEY`

Private SSH key dùng để GitHub Actions SSH vào VPS. Nên tạo key riêng cho deploy:

```bash
ssh-keygen -t ed25519 -C "github-actions-ai-detector" -f ~/.ssh/ai_detector_deploy
```

Copy public key vào VPS:

```bash
ssh-copy-id -i ~/.ssh/ai_detector_deploy.pub deploy@203.0.113.10
```

Sau đó copy toàn bộ nội dung private key `~/.ssh/ai_detector_deploy` vào secret
`VPS_SSH_KEY`.

### Optional for VPS deploy

`VPS_PORT`

SSH port. Nếu không set, workflow dùng `22`.

`VPS_APP_DIR`

Thư mục deploy trên VPS. Nếu không set, workflow dùng:

```text
/opt/ai-detector-api
```

Nếu dùng user không phải `root`, hãy tạo trước thư mục này và cấp quyền cho
user deploy:

```bash
sudo mkdir -p /opt/ai-detector-api
sudo chown deploy:deploy /opt/ai-detector-api
```

`GHCR_USERNAME`

GitHub username dùng để VPS login vào GHCR. Cần set nếu GHCR package là private.

`GHCR_TOKEN`

GitHub Personal Access Token dùng để VPS pull private GHCR image. Với classic
token, cấp scope `read:packages`. Nếu package public thì có thể không cần set
`GHCR_USERNAME` và `GHCR_TOKEN`.

## VPS Requirements

VPS cần có:

- Docker Engine.
- Docker Compose plugin (`docker compose`) hoặc Compose v1 (`docker-compose`).
- User SSH có quyền chạy Docker.
- Port `8000` mở inbound nếu muốn gọi API trực tiếp từ internet.
- Outbound internet để pull image từ GHCR và tải model từ Hugging Face Hub ở lần
  chạy đầu tiên.

Nếu user deploy chưa chạy được Docker, thêm user vào group `docker`:

```bash
sudo usermod -aG docker deploy
```

Đăng xuất rồi đăng nhập lại SSH để group mới có hiệu lực.

## Image Names

Workflow push image theo dạng:

```text
ghcr.io/<owner>/<repo>:latest
ghcr.io/<owner>/<repo>:main
ghcr.io/<owner>/<repo>:sha-xxxxxxx
```

Tên image được lower-case tự động vì Docker image name không chấp nhận chữ hoa.

## How to Deploy

Deploy tự động:

1. Push code vào branch `main`.
2. Workflow `Build and Push GHCR` build và push image.
3. Nếu build thành công, workflow `Deploy to VPS` tự chạy.

Deploy thủ công:

1. Vào tab `Actions`.
2. Chọn workflow `Deploy to VPS`.
3. Chọn `Run workflow`.
4. Nhập `image_tag`, ví dụ `latest`, `main`, hoặc `sha-xxxxxxx`.

## Verify After Deploy

Trên máy local:

```bash
curl http://<VPS_HOST>:8000/health
```

Xem logs trên VPS:

```bash
cd /opt/ai-detector-api
docker compose logs -f
```

Nếu VPS dùng Compose v1:

```bash
cd /opt/ai-detector-api
docker-compose logs -f
```
