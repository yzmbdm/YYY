<template>
  <div class="page">
    <div class="page-header">
      <div><h1 class="page-title">实验室列表</h1><div class="page-subtitle">查看开放实验室与设备，选择合适时段提交预约</div></div>
      <el-input v-model="keyword" placeholder="搜索名称 / 编号 / 位置" clearable style="width:280px" :prefix-icon="Search" @input="load" />
    </div>

    <div class="lab-grid">
      <div class="lab-card" v-for="lab in labs" :key="lab.id">
        <div class="lab-cover" :style="{ background: colors[lab.id % colors.length] }">{{ icons[lab.id % icons.length] }}</div>
        <div class="lab-body">
          <div class="flex" style="justify-content:space-between">
            <div class="lab-name">{{ lab.name }}</div>
            <el-tag size="small" effect="plain">{{ lab.code }}</el-tag>
          </div>
          <div class="lab-meta">
            <div>📍 {{ lab.location || '未填写位置' }}</div>
            <div>👥 可容纳 {{ lab.capacity }} 人 · 🕐 {{ lab.open_time }} - {{ lab.close_time }}</div>
            <div class="muted" style="margin-top:6px;min-height:36px">{{ lab.description }}</div>
          </div>
          <div class="flex" style="justify-content:space-between;margin-top:14px">
            <el-button link type="primary" @click="showDetail(lab)">查看详情</el-button>
            <el-button type="primary" size="small" @click="openBooking(lab)">立即预约</el-button>
          </div>
        </div>
      </div>
    </div>
    <el-empty v-if="!labs.length" description="暂无实验室数据" />

    <el-dialog v-model="detailVisible" :title="detail.name" width="560px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="编号">{{ detail.code }}</el-descriptions-item>
        <el-descriptions-item label="位置">{{ detail.location }}</el-descriptions-item>
        <el-descriptions-item label="容纳人数">{{ detail.capacity }} 人</el-descriptions-item>
        <el-descriptions-item label="开放时间">{{ detail.open_time }} - {{ detail.close_time }}</el-descriptions-item>
        <el-descriptions-item label="简介" :span="2">{{ detail.description }}</el-descriptions-item>
      </el-descriptions>
      <h4 class="mt-16">可用设备</h4>
      <el-table :data="detailEquipments" size="small" empty-text="该实验室暂无设备">
        <el-table-column prop="name" label="设备名称" />
        <el-table-column prop="model" label="型号" />
        <el-table-column prop="quantity" label="数量" width="70" />
      </el-table>
    </el-dialog>

    <el-dialog v-model="bookVisible" title="提交实验室预约" width="540px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="实验室"><el-input :model-value="currentLab.name" readonly /></el-form-item>
        <el-form-item label="预约日期">
          <el-date-picker v-model="form.booking_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width:100%" :disabled-date="disabledDate" />
        </el-form-item>
        <el-form-item label="时段">
          <el-time-picker v-model="form.range" is-range value-format="HH:mm" format="HH:mm" range-separator="至" start-placeholder="开始" end-placeholder="结束" style="width:100%" />
        </el-form-item>
        <el-form-item label="设备">
          <el-select v-model="form.equipment_id" clearable placeholder="不选则仅预约实验室" style="width:100%">
            <el-option v-for="e in equipments" :key="e.id" :label="`${e.name} (${e.model || e.code})`" :value="e.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="用途"><el-input v-model="form.purpose" type="textarea" :rows="2" placeholder="例如：课程实验、项目开发" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="bookVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submit">提交预约</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { labApi, equipmentApi, bookingApi } from '@/api'

const colors = ['linear-gradient(135deg,#4f46e5,#7c3aed)', 'linear-gradient(135deg,#0ea5e9,#2563eb)', 'linear-gradient(135deg,#059669,#0d9488)', 'linear-gradient(135deg,#f59e0b,#ea580c)', 'linear-gradient(135deg,#8b5cf6,#d946ef)', 'linear-gradient(135deg,#ec4899,#f43f5e)']
const icons = ['🤖', '🛡️', '📡', '🦾', '☁️', '🔌']
const labs = ref([])
const keyword = ref('')
const detail = ref({})
const detailEquipments = ref([])
const detailVisible = ref(false)
const bookVisible = ref(false)
const equipments = ref([])
const currentLab = ref({})
const submitting = ref(false)
const form = reactive({ booking_date: '', range: [], equipment_id: null, purpose: '' })
const disabledDate = d => d < new Date(new Date().setHours(0, 0, 0, 0))

async function load() {
  const res = await labApi.list({ keyword: keyword.value, size: 100 })
  labs.value = res.list || []
}
async function showDetail(lab) {
  detail.value = lab
  detailVisible.value = true
  const res = await equipmentApi.list({ lab_id: lab.id })
  detailEquipments.value = res.list || []
}
async function openBooking(lab) {
  currentLab.value = lab
  form.booking_date = ''
  form.range = []
  form.equipment_id = null
  form.purpose = ''
  const res = await equipmentApi.list({ lab_id: lab.id })
  equipments.value = res.list || []
  bookVisible.value = true
}
async function submit() {
  if (!form.booking_date || form.range?.length !== 2) return ElMessage.warning('请选择日期和时段')
  submitting.value = true
  try {
    await bookingApi.create({
      lab_id: currentLab.value.id,
      booking_date: form.booking_date,
      start_time: form.range[0],
      end_time: form.range[1],
      equipment_id: form.equipment_id || undefined,
      purpose: form.purpose
    })
    ElMessage.success('预约提交成功，等待管理员审核')
    bookVisible.value = false
  } finally { submitting.value = false }
}
onMounted(load)
</script>
