<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">实验室管理</h1><div class="page-subtitle">维护实验室信息、开放时间与状态</div></div>
      <div class="flex">
        <el-input v-model="keyword" placeholder="搜索实验室" clearable style="width:220px" :prefix-icon="Search" @input="load" />
        <el-button type="primary" @click="openDialog()"><el-icon><Plus /></el-icon>新增实验室</el-button>
      </div>
    </div>
    <div class="card">
      <el-table :data="list" v-loading="loading" empty-text="暂无数据">
        <el-table-column prop="code" label="编号" width="130" />
        <el-table-column prop="name" label="名称" min-width="160" />
        <el-table-column prop="location" label="位置" min-width="140" />
        <el-table-column prop="capacity" label="容量" width="80" />
        <el-table-column label="开放时间" width="150"><template #default="{ row }">{{ row.open_time }} - {{ row.close_time }}</template></el-table-column>
        <el-table-column label="状态" width="90"><template #default="{ row }"><el-tag :type="row.status ? 'success' : 'info'" size="small">{{ row.status ? '开放' : '停用' }}</el-tag></template></el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <el-dialog v-model="dialog" :title="form.id ? '编辑实验室' : '新增实验室'" width="620px">
      <el-form :model="form" label-width="90px">
        <el-row :gutter="12">
          <el-col :span="12"><el-form-item label="名称"><el-input v-model="form.name" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="编号"><el-input v-model="form.code" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="位置"><el-input v-model="form.location" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="容量"><el-input-number v-model="form.capacity" :min="1" style="width:100%" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="开放"><el-input v-model="form.open_time" placeholder="08:00" /></el-form-item></el-col>
          <el-col :span="12"><el-form-item label="关闭"><el-input v-model="form.close_time" placeholder="22:00" /></el-form-item></el-col>
        </el-row>
        <el-form-item label="简介"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="状态"><el-switch v-model="form.status" :active-value="1" :inactive-value="0" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialog=false">取消</el-button><el-button type="primary" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { labApi } from '@/api'

const list = ref([]), keyword = ref(''), loading = ref(false), dialog = ref(false)
const empty = () => ({ id: null, name: '', code: '', location: '', capacity: 30, open_time: '08:00', close_time: '22:00', description: '', status: 1 })
const form = reactive(empty())
async function load() {
  loading.value = true
  try { const res = await labApi.list({ keyword: keyword.value, size: 100 }); list.value = res.list }
  finally { loading.value = false }
}
function openDialog(row) { Object.assign(form, row ? { ...row } : empty()); dialog.value = true }
async function save() {
  const payload = { ...form }
  delete payload.id
  delete payload.created_at
  if (form.id) await labApi.update(form.id, payload); else await labApi.create(payload)
  ElMessage.success('保存成功'); dialog.value = false; load()
}
async function remove(row) {
  await ElMessageBox.confirm(`确定删除实验室 ${row.name} 吗？`, '提示', { type: 'warning' })
  await labApi.remove(row.id); ElMessage.success('已删除'); load()
}
onMounted(load)
</script>
