# 本地调试指南

## 前端

1. 进入前端目录并安装依赖
   ```
   cd frontend
   npm install
   ```
2. 启动开发服务器
   ```
   npm run dev
   ```
   访问 http://localhost:5173
3. 页面与功能
   - 登录/注册：使用 Element Plus 表单校验与状态反馈
   - 账号导入：访问 /accounts/import 页面，上传 CSV，第一列为手机号

## 后端

1. 安装依赖
   ```
   pip install -r requirements.txt
   ```
2. 启动后端
   ```
   python run.py
   ```
   后端监听 http://localhost:5000

## 前后端联调

- 已启用 CORS
- 前端示例 API 基于 http://localhost:5000

## 容器

```
docker-compose up -d
```

## 监控

- 暴露指标: GET /metrics
- Prometheus 配置: [prometheus/prometheus.yml](file:///c:/Users/carti/Documents/trae_projects/whatsapp-auto-miller/whatsapp-auto-suite/prometheus/prometheus.yml)
- 监控编排: [monitoring/docker-compose.yml](file:///c:/Users/carti/Documents/trae_projects/whatsapp-auto-miller/whatsapp-auto-suite/monitoring/docker-compose.yml)

## HTTPS

- Nginx SSL 示例: [nginx/nginx-ssl.conf](file:///c:/Users/carti/Documents/trae_projects/whatsapp-auto-miller/whatsapp-auto-suite/nginx/nginx-ssl.conf)

## 文档

- 用户手册: [docs/USER_MANUAL.md](file:///c:/Users/carti/Documents/trae_projects/whatsapp-auto-miller/whatsapp-auto-suite/docs/USER_MANUAL.md) 或访问 http://localhost:5000/manual
- GDPR 合规声明: [docs/GDPR_NOTICE.md](file:///c:/Users/carti/Documents/trae_projects/whatsapp-auto-miller/whatsapp-auto-suite/docs/GDPR_NOTICE.md)

## 商业化部署说明

### 部署步骤

1. 克隆项目
```
git clone <repository-url>
cd whatsapp-commercial-suite
```

2. 启动服务
```
docker-compose up -d
```

3. 初始化数据库
```
docker-compose exec backend flask db upgrade
```

4. 访问应用
- 前端: http://localhost
- API: http://localhost/api

### 商业化特性

- 完整的用户认证系统
- 批量账号导入和管理
- 可配置的拉群任务系统
- 异步任务处理（Celery）
- 容器化部署（Docker）
- 生产级配置（Nginx反向代理）
- RESTful API设计
- 响应式前端界面

## Domain Config (hkd.llc)

Current project defaults are configured for `hkd.llc`:

- `PUBLIC_DOMAIN=hkd.llc`
- `CORS_ORIGINS` includes `hkd.llc` and `www.hkd.llc`
- `CM_UPDATE_URL=https://hkd.llc/updates/win`
- `nginx/nginx.conf` and `nginx/nginx-ssl.conf` use `server_name hkd.llc www.hkd.llc`

Deployment notes:

1. Point DNS `A` records for `hkd.llc` and `www.hkd.llc` to your server IP.
2. Issue SSL certs for both hosts (Let's Encrypt).
3. Ensure cert files exist at:
   - `/etc/letsencrypt/live/hkd.llc/fullchain.pem`
   - `/etc/letsencrypt/live/hkd.llc/privkey.pem`
4. Reload Nginx after deployment.
