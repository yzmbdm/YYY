<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">设备管理</h1><div class="page-subtitle">维护各实验室的设备台账</div></div>
      <div class="flex">
        <el-select v-model="labId" placeholder="全部实验室" clearable style="width:180px" @change="load">
          <el-option v-for="l in labs" :key="l.id" :label="l.name" :value="l.id" />
        </el-select>
        <el-input v-model="keyword" placeholder="搜索设备" clearable style="width:200px" :prefix-icon="Search" @input="load" />
        <el-button type="primary" @click="openDialog()"><el-icon><Plus /></el-icon>新增设备</el-button>
      </div>
    </div>
    <div class="card">
      <el-table :data="list" v-loading="loading" empty-text="暂无数据">
        <el-table-column prop="code" label="编号" width="130" />
        <el-table-column prop="name" label="设备名称" min-width="150" />
        <el-table-column prop="lab_name" label="所属实验室" min-width="150" />
        <el-table-column prop="model" label="型号" min-width="140" />
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column label="状态" width="90"><template #default="{ row }"><el-tag :type="row.status ? 'success' : 'danger'" size="small">{{ row.status ? '可用' : '不可用' }}</el-tag></template></el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <el-dialog v-model="dialog" :title="form.id ? '编辑设备' : '新增设备'" width="520px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="所属实验室"><el-select v-model="form.lab_id" style="width:100%"><el-option v-for="l in labs" :key="l.id" :label="l.name" :value="l.id" /></el-select></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="编号"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="型号"><el-input v-model="form.model" /></el-form-item>
        <el-form-item label="数量"><el-input-number v-model="form.quantity" :min="1" /></el-form-item>
        <el-form-item label="状态"><el-switch v-model="form.status" :active-value="1" :inactive-value="0" /></el-form-item>
        <el-form-item label="说明"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialog=false">取消</el-button><el-button type="primary" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { equipmentApi, labApi } from '@/api'

const list = ref([]), labs = ref([]), labId = ref(null), keyword = ref(''), loading = ref(false), dialog = ref(false)
const empty = () => ({ id: null, lab_id: null, name: '', code: '', model: '', quantity: 1, status: 1, description: '' })
const form = reactive(empty())
async function load() {
  loading.value = true
  try {
    const params = { keyword: keyword.value, size: 100 }
    if (labId.value) params.lab_id = labId.value
    const res = await equipmentApi.list(params)
    list.value = res.list
  } finally { loading.value = false }
}
function openDialog(row) { Object.assign(form, row ? { ...row } : { ...empty(), lab_id: labId.value || labs.value[0]?.id }); dialog.value = true }
async function save() {
  const payload = { ...form }; delete payload.id; delete payload.lab_name; delete payload.created_at
  if (form.id) await equipmentApi.update(form.id, payload); else await equipmentApi.create(payload)
  ElMessage.success('保存成功'); dialog.value = false; load()
}
async function remove(row) {
  await ElMessageBox.confirm(`确定删除设备 ${row.name} 吗？`, '提示', { type: 'warning' })
  await equipmentApi.remove(row.id); ElMessage.success('已删除'); load()
}
onMounted(async () => { labs.value = (await labApi.list({ size: 100 })).list || []; load() })
</script>
