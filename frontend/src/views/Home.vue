<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h1 class="page-title">你好，{{ store.userInfo.real_name || store.userInfo.username }} 👋</h1>
        <div class="page-subtitle">今天是 {{ today }}，让实验室助手帮你高效完成预约</div>
      </div>
      <el-button type="primary" @click="$router.push('/assistant')"><el-icon><ChatDotRound /></el-icon>问问 AI 助手</el-button>
    </div>

    <el-row :gutter="16">
      <el-col :span="6" v-for="card in stats" :key="card.label">
        <div class="stat-card">
          <div class="flex" style="justify-content:space-between">
            <div class="label">{{ card.label }}</div>
            <div class="stat-icon" :style="{ background: card.bg, color: card.color }"><el-icon><component :is="card.icon" /></el-icon></div>
          </div>
          <div class="value">{{ card.value }}</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-16">
      <el-col :span="16">
        <div class="card">
          <div class="flex" style="justify-content:space-between;margin-bottom:12px">
            <h3 style="margin:0">最近预约</h3>
            <el-button link type="primary" @click="$router.push('/bookings')">查看全部 →</el-button>
          </div>
          <el-table :data="recent" size="small" empty-text="暂无预约记录">
            <el-table-column prop="lab_name" label="实验室" min-width="140" />
            <el-table-column label="预约时间" min-width="170">
              <template #default="{ row }">{{ row.booking_date }} {{ row.start_time }}-{{ row.end_time }}</template>
            </el-table-column>
            <el-table-column prop="purpose" label="用途" min-width="150" show-overflow-tooltip />
            <el-table-column label="状态" width="100">
              <template #default="{ row }"><el-tag :type="statusType(row.status)" size="small">{{ statusText[row.status] }}</el-tag></template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="card">
          <h3 style="margin:0 0 14px">快速开始</h3>
          <el-button class="quick-question" @click="go('/labs')"><el-icon><OfficeBuilding /></el-icon>浏览实验室与设备</el-button>
          <el-button class="quick-question" @click="go('/bookings')"><el-icon><Calendar /></el-icon>查看我的预约</el-button>
          <el-button class="quick-question" type="primary" plain @click="go('/assistant')"><el-icon><ChatDotRound /></el-icon>让 AI 帮我预约</el-button>
          <el-divider />
          <div class="muted" style="font-size:12px;line-height:1.8">
            提示：AI 助手已接入知识库与实时业务数据，可以直接说「帮我预约人工智能实验室明天 14 点到 16 点」。
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { labApi, bookingApi, userApi } from '@/api'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const store = useUserStore()
const labs = ref([])
const bookings = ref([])
const users = ref([])
const statusText = { pending: '待审核', approved: '已通过', rejected: '已驳回', cancelled: '已取消' }
const today = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })
const recent = computed(() => bookings.value.slice(0, 6))

const stats = computed(() => [
  { label: '开放实验室', value: labs.value.length, icon: 'OfficeBuilding', bg: '#eef2ff', color: '#4f46e5' },
  { label: isAdmin.value ? '全部预约' : '我的预约', value: bookings.value.length, icon: 'Calendar', bg: '#ecfdf5', color: '#059669' },
  { label: '待审核', value: bookings.value.filter(b => b.status === 'pending').length, icon: 'Clock', bg: '#fffbeb', color: '#d97706' },
  { label: isAdmin.value ? '系统用户' : '已通过', value: isAdmin.value ? users.value.length : bookings.value.filter(b => b.status === 'approved').length, icon: isAdmin.value ? 'User' : 'CircleCheck', bg: '#fdf2f8', color: '#db2777' }
])
const isAdmin = computed(() => store.userInfo.role === 'admin')

function statusType(s) { return { approved: 'success', pending: 'warning', rejected: 'danger', cancelled: 'info' }[s] || 'info' }
function go(path) { router.push(path) }

onMounted(async () => {
  const [labRes, bookRes] = await Promise.all([labApi.list({ size: 100 }), isAdmin.value ? bookingApi.all() : bookingApi.mine()])
  labs.value = labRes.list || []
  bookings.value = bookRes || []
  if (isAdmin.value) {
    const u = await userApi.list({ size: 100 })
    users.value = u.list || []
  }
})
</script>
