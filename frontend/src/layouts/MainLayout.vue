<template>
  <el-container style="height:100vh">
    <el-aside :width="collapsed ? '64px' : '220px'" class="aside">
      <div class="logo">
        <div class="logo-icon">⚗</div>
        <div v-if="!collapsed" class="logo-text">智能实验室<br><small>预约系统</small></div>
      </div>
      <el-menu :default-active="route.path" :collapse="collapsed" router background-color="#111827" text-color="#cbd5e1" active-text-color="#fff">
        <el-menu-item index="/home"><el-icon><HomeFilled /></el-icon><template #title>系统首页</template></el-menu-item>
        <el-menu-item index="/labs"><el-icon><OfficeBuilding /></el-icon><template #title>实验室列表</template></el-menu-item>
        <el-menu-item index="/bookings"><el-icon><Calendar /></el-icon><template #title>我的预约</template></el-menu-item>
        <el-menu-item index="/assistant"><el-icon><ChatDotRound /></el-icon><template #title>AI 实验室助手</template></el-menu-item>
        <el-menu-item index="/profile"><el-icon><User /></el-icon><template #title>个人中心</template></el-menu-item>
        <el-menu-item v-if="isAdmin" index="/admin/bookings"><el-icon><Checked /></el-icon><template #title>预约审核</template></el-menu-item>
        <el-sub-menu v-if="isAdmin" index="admin">
          <template #title><el-icon><Setting /></el-icon><span>后台管理</span></template>
          <el-menu-item index="/admin/users">用户管理</el-menu-item>
          <el-menu-item index="/admin/labs">实验室管理</el-menu-item>
          <el-menu-item index="/admin/equipments">设备管理</el-menu-item>
        </el-sub-menu>
      </el-menu>
      <div v-if="!collapsed" class="aside-foot">FastAPI · LangGraph<br>AI 项目实战</div>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="flex">
          <el-icon class="collapse-btn" @click="collapsed = !collapsed"><component :is="collapsed ? 'Expand' : 'Fold'" /></el-icon>
          <span class="crumb">{{ route.meta.title || '首页' }}</span>
        </div>
        <div class="flex">
          <el-tag v-if="isAdmin" type="warning" size="small">管理员</el-tag>
          <el-dropdown @command="onCommand">
            <span class="user-chip">
              <el-avatar :size="30" :src="avatarUrl" style="background:#4f46e5">{{ (store.userInfo.real_name || 'U').charAt(0) }}</el-avatar>
              <span>{{ store.userInfo.real_name || store.userInfo.username || '用户' }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const store = useUserStore()
const collapsed = ref(false)
const isAdmin = computed(() => store.userInfo.role === 'admin')
const avatarUrl = computed(() => store.userInfo.avatar ? `/static/${store.userInfo.avatar.replace(/^\/static\//, '')}` : '')

function onCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  if (cmd === 'logout') {
    ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' }).then(() => {
      store.logout()
      router.push('/login')
    }).catch(() => {})
  }
}
</script>

<style scoped>
.aside { background: #111827; transition: width .2s; overflow: hidden; }
.logo { height: 64px; display: flex; align-items: center; gap: 10px; padding: 0 16px; color: #fff; border-bottom: 1px solid #1f2937; }
.logo-icon { width: 34px; height: 34px; border-radius: 10px; background: linear-gradient(135deg,#6366f1,#a855f7); display:flex; align-items:center; justify-content:center; font-size:19px; flex-shrink:0; }
.logo-text { font-weight: 700; line-height: 1.3; font-size: 14px; }
.logo-text small { color: #94a3b8; font-size: 11px; letter-spacing: 2px; }
.aside :deep(.el-menu) { border-right: none; }
.aside-foot { position: absolute; bottom: 18px; left: 22px; color: #64748b; font-size: 11px; line-height: 1.6; }
.header { background: #fff; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; height: 64px; }
.collapse-btn { font-size: 20px; cursor: pointer; margin-right: 14px; }
.crumb { font-weight: 600; }
.user-chip { display: flex; align-items: center; gap: 8px; cursor: pointer; outline: none; }
.main { background: var(--bg); padding: 0; overflow-y: auto; }
</style>
