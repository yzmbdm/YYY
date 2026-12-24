<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">预约审核</h1><div class="page-subtitle">审核学生提交的实验室预约申请</div></div>
      <el-select v-model="status" placeholder="全部状态" clearable style="width:160px" @change="load">
        <el-option label="待审核" value="pending" /><el-option label="已通过" value="approved" />
        <el-option label="已驳回" value="rejected" /><el-option label="已取消" value="cancelled" />
      </el-select>
    </div>
    <div class="card">
      <el-table :data="list" v-loading="loading" empty-text="暂无预约">
        <el-table-column prop="id" label="编号" width="65" />
        <el-table-column prop="user_name" label="申请人" width="100" />
        <el-table-column prop="lab_name" label="实验室" min-width="150" />
        <el-table-column label="时间" min-width="180"><template #default="{ row }">{{ row.booking_date }} {{ row.start_time }}-{{ row.end_time }}</template></el-table-column>
        <el-table-column prop="purpose" label="用途" min-width="150" show-overflow-tooltip />
        <el-table-column label="状态" width="95"><template #default="{ row }"><el-tag :type="type(row.status)" size="small">{{ text[row.status] }}</el-tag></template></el-table-column>
        <el-table-column prop="review_note" label="审核意见" min-width="140" show-overflow-tooltip />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <template v-if="row.status === 'pending'">
              <el-button link type="success" @click="review(row, 'approved')">通过</el-button>
              <el-button link type="danger" @click="review(row, 'rejected')">驳回</el-button>
            </template>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { bookingApi } from '@/api'

const list = ref([]), status = ref(''), loading = ref(false)
const text = { pending: '待审核', approved: '已通过', rejected: '已驳回', cancelled: '已取消' }
function type(s) { return { approved: 'success', pending: 'warning', rejected: 'danger', cancelled: 'info' }[s] || 'info' }
async function load() {
  loading.value = true
  try { list.value = await bookingApi.all(status.value ? { status: status.value } : {}) }
  finally { loading.value = false }
}
async function review(row, result) {
  const { value } = await ElMessageBox.prompt(result === 'approved' ? '审核通过，可填写意见' : '请填写驳回原因', '预约审核', {
    inputValue: result === 'approved' ? '审核通过' : '', inputPlaceholder: '审核意见'
  }).catch(() => ({ value: '' }))
  if (!value && result === 'rejected') return
  await bookingApi.review(row.id, { status: result, review_note: value })
  ElMessage.success('审核完成')
  load()
}
onMounted(load)
</script>
