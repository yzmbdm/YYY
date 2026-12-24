<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">用户管理</h1><div class="page-subtitle">管理系统账号与角色</div></div>
      <div class="flex">
        <el-input v-model="keyword" placeholder="搜索用户名 / 邮箱 / 姓名" clearable style="width:240px" :prefix-icon="Search" @input="load(1)" />
        <el-button type="primary" @click="openDialog()"><el-icon><Plus /></el-icon>新增用户</el-button>
      </div>
    </div>
    <div class="card">
      <el-table :data="list" v-loading="loading" empty-text="暂无数据">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="real_name" label="姓名" width="110" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column label="角色" width="100"><template #default="{ row }"><el-tag :type="row.role === 'admin' ? 'warning' : 'info'" size="small">{{ row.role === 'admin' ? '管理员' : '学生' }}</el-tag></template></el-table-column>
        <el-table-column label="状态" width="90"><template #default="{ row }"><el-tag :type="row.is_active ? 'success' : 'danger'" size="small">{{ row.is_active ? '启用' : '禁用' }}</el-tag></template></el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link :type="row.is_active ? 'warning' : 'success'" @click="toggle(row)">{{ row.is_active ? '禁用' : '启用' }}</el-button>
            <el-button link type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="text-right mt-16"><el-pagination layout="prev, pager, next" :total="total" :page-size="size" v-model:current-page="page" @current-change="load" /></div>
    </div>

    <el-dialog v-model="dialog" :title="form.id ? '编辑用户' : '新增用户'" width="500px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="用户名"><el-input v-model="form.username" :disabled="!!form.id" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
        <el-form-item v-if="!form.id" label="密码"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="学号"><el-input v-model="form.student_id" /></el-form-item>
        <el-form-item label="角色"><el-select v-model="form.role" style="width:100%"><el-option label="学生" value="student" /><el-option label="管理员" value="admin" /></el-select></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialog=false">取消</el-button><el-button type="primary" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { userApi } from '@/api'

const list = ref([]), total = ref(0), page = ref(1), size = 10, keyword = ref(''), loading = ref(false), dialog = ref(false)
const empty = () => ({ id: null, username: '', email: '', password: '', real_name: '', student_id: '', role: 'student' })
const form = reactive(empty())
async function load(p = page.value) {
  page.value = p; loading.value = true
  try {
    const res = await userApi.list({ page: p, size, keyword: keyword.value })
    list.value = res.list; total.value = res.total
  } finally { loading.value = false }
}
function openDialog(row) { Object.assign(form, row ? { ...row, password: '' } : empty()); dialog.value = true }
async function save() {
  if (form.id) await userApi.update(form.id, { email: form.email, real_name: form.real_name, student_id: form.student_id, role: form.role })
  else await userApi.create(form)
  ElMessage.success('保存成功'); dialog.value = false; load()
}
async function toggle(row) { await userApi.update(row.id, { is_active: !row.is_active }); load() }
async function remove(row) {
  await ElMessageBox.confirm(`确定删除用户 ${row.username} 吗？`, '提示', { type: 'warning' })
  await userApi.remove(row.id); ElMessage.success('已删除'); load()
}
onMounted(() => load(1))
</script>
