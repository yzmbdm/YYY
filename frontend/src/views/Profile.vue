<template>
  <div class="page" style="max-width:900px">
    <div class="page-header"><div><h1 class="page-title">个人中心</h1><div class="page-subtitle">管理个人资料与登录密码</div></div></div>
    <el-row :gutter="16">
      <el-col :span="8">
        <div class="card" style="text-align:center">
          <el-avatar :size="90" :src="avatarUrl" style="background:linear-gradient(135deg,#4f46e5,#a855f7);font-size:32px">{{ (form.real_name || form.username || 'U').charAt(0) }}</el-avatar>
          <h3 style="margin:14px 0 4px">{{ form.real_name || form.username }}</h3>
          <div class="muted">{{ form.student_id || '未填写学号' }}</div>
          <el-tag size="small" style="margin-top:10px">{{ form.role === 'admin' ? '管理员' : '学生' }}</el-tag>
          <el-divider />
          <el-upload :action="uploadUrl" :headers="headers" :show-file-list="false" :on-success="onUpload" accept=".png,.jpg,.jpeg">
            <el-button size="small" plain>上传新头像</el-button>
          </el-upload>
        </div>
      </el-col>
      <el-col :span="16">
        <div class="card">
          <h3 style="margin:0 0 18px">基本资料</h3>
          <el-form :model="form" label-width="90px">
            <el-form-item label="用户名"><el-input v-model="form.username" disabled /></el-form-item>
            <el-form-item label="姓名"><el-input v-model="form.real_name" /></el-form-item>
            <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
            <el-form-item label="手机号"><el-input v-model="form.phone" /></el-form-item>
            <el-form-item label="学号"><el-input v-model="form.student_id" /></el-form-item>
            <el-form-item><el-button type="primary" :loading="saving" @click="save">保存资料</el-button></el-form-item>
          </el-form>
        </div>
        <div class="card mt-16">
          <h3 style="margin:0 0 18px">修改密码</h3>
          <el-form :model="pwd" label-width="90px">
            <el-form-item label="原密码"><el-input v-model="pwd.old_password" type="password" show-password /></el-form-item>
            <el-form-item label="新密码"><el-input v-model="pwd.new_password" type="password" show-password placeholder="至少 6 位" /></el-form-item>
            <el-form-item><el-button :loading="savingPwd" @click="changePwd">修改密码</el-button></el-form-item>
          </el-form>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api'
import { useUserStore } from '@/stores/user'

const store = useUserStore()
const form = reactive({ username: '', real_name: '', email: '', phone: '', student_id: '', avatar: '' })
const pwd = reactive({ old_password: '', new_password: '' })
const saving = ref(false)
const savingPwd = ref(false)
const uploadUrl = '/api/upload'
const headers = computed(() => ({ Authorization: `Bearer ${localStorage.getItem('lab_token')}` }))
const avatarUrl = computed(() => form.avatar || '')

async function load() {
  const user = await userApi.profile()
  Object.assign(form, user)
}
async function save() {
  saving.value = true
  try {
    const user = await userApi.updateProfile({
      real_name: form.real_name, email: form.email, phone: form.phone, student_id: form.student_id
    })
    store.updateUser(user)
    ElMessage.success('资料已保存')
  } finally { saving.value = false }
}
async function changePwd() {
  if (!pwd.old_password || pwd.new_password.length < 6) return ElMessage.warning('请填写原密码和至少 6 位的新密码')
  savingPwd.value = true
  try {
    await userApi.changePassword({ ...pwd })
    ElMessage.success('密码修改成功，请重新登录')
    Object.assign(pwd, { old_password: '', new_password: '' })
  } finally { savingPwd.value = false }
}
function onUpload(res) {
  form.avatar = res.url
  userApi.updateProfile({ avatar: res.url }).then(user => {
    store.updateUser(user)
    ElMessage.success('头像上传成功')
  })
}
onMounted(load)
</script>
