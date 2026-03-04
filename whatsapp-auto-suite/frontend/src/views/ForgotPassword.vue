<template>
  <div class="fp-container">
    <el-card class="fp-box" shadow="always">
      <div class="header">
        <el-icon size="40" color="#409eff"><Lock /></el-icon>
        <h2>找回密码</h2>
      </div>

      <div class="content">
        <p>为了保障账户安全，系统暂不提供自助找回功能。</p>
        <p>请联系技术支持或管理员进行人工重置。</p>

        <div class="contact-info">
          <p>Telegram: <span class="highlight">@Millercartier</span></p>
          <p>WhatsApp: <span class="highlight">+856 20 97 177 888</span></p>
        </div>
      </div>

      <el-button class="back-btn" type="primary" @click="$router.push('/login')" plain>
        返回登录
      </el-button>
    </el-card>
  </div>
</template>

<script setup>
import { Lock } from '@element-plus/icons-vue'
</script>

<style scoped>
.fp-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
}

.fp-box {
  width: 100%;
  max-width: 400px;
  text-align: center;
  border-radius: 12px;
  padding: 20px;
}

.header {
  margin-bottom: 24px;
}

.header h2 {
  margin-top: 12px;
  color: #303133;
  font-size: 22px;
}

.content {
  color: #606266;
  line-height: 1.6;
  margin-bottom: 30px;
}

.contact-info {
  margin-top: 20px;
  padding: 15px;
  background: #ecf5ff;
  border-radius: 8px;
  text-align: left;
}

.highlight {
  color: #409eff;
  font-weight: bold;
  user-select: all;
}

.back-btn {
  width: 100%;
  height: 45px;
  font-size: 16px;
}
</style>
