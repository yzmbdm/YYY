<template>
  <div class="login-wrap">
    <div class="login-hero">
      <h1>智能实验室预约系统</h1>
      <p>从业务系统到 AI Agent：登录、查实验室、提交预约，一切都可以直接告诉你的实验室助手。</p>
      <div class="login-badges">
        <span class="login-badge">Vue 3 + Element Plus</span>
        <span class="login-badge">FastAPI + SQLAlchemy</span>
        <span class="login-badge">RAG + Tool Calling</span>
        <span class="login-badge">LangGraph + SSE</span>
      </div>
    </div>
    <div class="login-panel">
      <div class="login-form">
        <h2>欢迎回来 👋</h2>
        <p class="muted">登录你的账号，开始实验室预约</p>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" class="mt-16" @keyup.enter="submit">
          <el-form-item label="用户名" prop="username">
            <el-input v-model="form.username" size="large" placeholder="用户名或邮箱" :prefix-icon="User" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input v-model="form.password" size="large" type="password" show-password placeholder="请输入密码" :prefix-icon="Lock" />
          </el-form-item>
          <el-button type="primary" size="large" style="width:100%" :loading="loading" @click="submit">登 录</el-button>
        </el-form>
        <div class="flex" style="justify-content:space-between;margin-top:16px">
          <el-button link type="primary" @click="fill('student')">填入学生账号</el-button>
          <el-button link @click="fill('admin')">填入管理员账号</el-button>
          <router-link to="/register" class="muted" style="font-size:13px">没有账号？注册</router-link>
        </div>
        <el-alert class="mt-16" type="info" :closable="false" title="演示账号：admin / admin123，student / 123456" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const store = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

function fill(type) {
  form.username = type === 'admin' ? 'admin' : 'student'
  form.password = type === 'admin' ? 'admin123' : '123456'
}

async function submit() {
  await formRef.value.validate()
  loading.value = true
  try {
    await store.login({ username: form.username, password: form.password })
    ElMessage.success('登录成功')
    router.push(route.query.redirect || '/home')
  } finally {
    loading.value = false
  }
}
</script>
