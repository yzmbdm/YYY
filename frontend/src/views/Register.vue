<template>
  <div class="login-wrap">
    <div class="login-hero">
      <h1>加入实验室</h1>
      <p>注册后即可查询实验室与设备，提交预约申请，并让 AI 助手帮你完成整个流程。</p>
      <div class="login-badges"><span class="login-badge">在线预约</span><span class="login-badge">智能审核</span><span class="login-badge">AI 助手</span></div>
    </div>
    <div class="login-panel">
      <div class="login-form">
        <h2>创建账号</h2>
        <p class="muted">填写基本信息，立即开始使用</p>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" class="mt-16">
          <el-form-item label="用户名" prop="username"><el-input v-model="form.username" placeholder="用于登录" /></el-form-item>
          <el-form-item label="邮箱" prop="email"><el-input v-model="form.email" placeholder="name@example.com" /></el-form-item>
          <el-form-item label="姓名" prop="real_name"><el-input v-model="form.real_name" placeholder="真实姓名" /></el-form-item>
          <el-form-item label="学号" prop="student_id"><el-input v-model="form.student_id" placeholder="选填" /></el-form-item>
          <el-form-item label="密码" prop="password"><el-input v-model="form.password" type="password" show-password placeholder="至少 6 位" /></el-form-item>
          <el-button type="primary" size="large" style="width:100%" :loading="loading" @click="submit">注 册</el-button>
        </el-form>
        <div style="margin-top:16px;text-align:center"><router-link to="/login" class="muted">已有账号？返回登录</router-link></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const store = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', email: '', password: '', real_name: '', student_id: '' })
const rules = {
  username: [{ required: true, min: 2, message: '用户名至少 2 个字符', trigger: 'blur' }],
  email: [{ required: true, type: 'email', message: '邮箱格式不正确', trigger: 'blur' }],
  password: [{ required: true, min: 6, message: '密码至少 6 位', trigger: 'blur' }]
}
async function submit() {
  await formRef.value.validate()
  loading.value = true
  try {
    await store.register(form)
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } finally { loading.value = false }
}
</script>
