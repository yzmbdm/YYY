<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">我的预约</h1><div class="page-subtitle">管理你提交的实验室预约申请</div></div>
      <el-select v-model="status" placeholder="全部状态" clearable style="width:160px" @change="load">
        <el-option label="待审核" value="pending" /><el-option label="已通过" value="approved" />
        <el-option label="已驳回" value="rejected" /><el-option label="已取消" value="cancelled" />
      </el-select>
    </div>
    <div class="card">
      <el-table :data="list" v-loading="loading" empty-text="暂无预约记录">
        <el-table-column prop="id" label="编号" width="70" />
        <el-table-column prop="lab_name" label="实验室" min-width="150" />
        <el-table-column prop="equipment_name" label="设备" min-width="120">
          <template #default="{ row }">{{ row.equipment_name || '—' }}</template>
        </el-table-column>
        <el-table-column label="预约时间" min-width="180">
          <template #default="{ row }">{{ row.booking_date }} {{ row.start_time }}-{{ row.end_time }}</template>
        </el-table-column>
        <el-table-column prop="purpose" label="用途" min-width="160" show-overflow-tooltip />
        <el-table-column prop="review_note" label="审核意见" min-width="140" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }"><el-tag :type="type(row.status)" size="small">{{ text[row.status] }}</el-tag></template>
        </el-table-column>
        <el-table-column label="操作" width="110" fixed="right">
          <template #default="{ row }">
            <el-button v-if="['pending','approved'].includes(row.status)" link type="danger" @click="cancel(row)">取消预约</el-button>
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

const list = ref([])
const status = ref('')
const loading = ref(false)
const text = { pending: '待审核', approved: '已通过', rejected: '已驳回', cancelled: '已取消' }
function type(s) { return { approved: 'success', pending: 'warning', rejected: 'danger', cancelled: 'info' }[s] || 'info' }

async function load() {
  loading.value = true
  try { list.value = await bookingApi.mine(status.value ? { status: status.value } : {}) }
  finally { loading.value = false }
}
async function cancel(row) {
  await ElMessageBox.confirm(`确定取消 ${row.lab_name} 的预约吗？`, '提示', { type: 'warning' })
  await bookingApi.cancel(row.id)
  ElMessage.success('已取消')
  load()
}
onMounted(load)
</script>
