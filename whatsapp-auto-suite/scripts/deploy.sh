#!/bin/bash

# 部署 WhatsApp Auto Suite

echo "开始部署 WhatsApp Auto Suite..."

# 构建并启动所有服务
echo "构建并启动 Docker 容器..."
docker-compose up -d --build

# 等待服务启动
echo "等待服务启动..."
sleep 30

# 检查服务状态
echo "检查服务状态..."
docker-compose ps

echo "部署完成！"
echo "前端访问地址: http://localhost:80"
echo "后端API地址: http://localhost:5000"
echo "数据库地址: http://localhost:5432"