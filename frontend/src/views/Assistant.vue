<template>
  <div class="page" style="padding-bottom:20px">
    <div class="chat-layout">
      <div class="chat-main">
        <div class="chat-head">
          <div class="bot-avatar">🤖</div>
          <div class="grow">
            <div style="font-weight:700">实验室智能助手</div>
            <div class="muted" style="font-size:12px">RAG 知识库 · Tool Calling · LangGraph Agent · SSE 流式输出</div>
          </div>
          <el-button size="small" @click="clearChat"><el-icon><Delete /></el-icon>清空</el-button>
        </div>

        <div class="chat-body" ref="bodyRef">
          <div v-if="!messages.length" style="text-align:center;padding:60px 20px;color:var(--muted)">
            <div style="font-size:46px">🧪</div>
            <h2 style="color:var(--text)">有什么可以帮你？</h2>
            <p>试试下面的问题，或直接描述你想预约的实验室、日期和时段。</p>
            <div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:20px">
              <el-button v-for="q in examples" :key="q" round @click="send(q)">{{ q }}</el-button>
            </div>
          </div>
          <div v-for="(msg, i) in messages" :key="i" class="chat-msg" :class="msg.role">
            <el-avatar v-if="msg.role === 'ai'" :size="32" style="background:linear-gradient(135deg,#4f46e5,#a855f7);flex-shrink:0">🤖</el-avatar>
            <el-avatar v-else :size="32" style="background:#e5e7eb;color:#374151;flex-shrink:0">{{ me.slice(0,1) }}</el-avatar>
            <div class="bubble">
              <span v-if="msg.content">{{ msg.content }}</span>
              <span v-else class="flex"><i class="dot" /> 正在思考中…</span>
              <span v-if="msg.streaming" class="cursor">▍</span>
            </div>
          </div>
        </div>

        <div class="chat-input">
          <el-input v-model="input" :disabled="busy" type="textarea" :rows="2" resize="none"
                    placeholder="例如：帮我预约人工智能实验室明天 14:00 到 16:00"
                    @keydown.enter.exact.prevent="send()" />
          <div class="flex" style="justify-content:space-between;margin-top:10px">
            <span class="muted" style="font-size:12px">Enter 发送 · Shift+Enter 换行</span>
            <el-button type="primary" :loading="busy" @click="send()">发送 <el-icon><Promotion /></el-icon></el-button>
          </div>
        </div>
      </div>

      <div class="chat-side">
        <div class="flex" style="justify-content:space-between">
          <h3 style="margin:0;font-size:15px">执行过程</h3>
          <el-tag size="small" type="info">{{ steps.length }} 步</el-tag>
        </div>
        <p class="muted" style="font-size:12px;line-height:1.6">Agent 的意图识别、知识检索和工具调用过程会实时显示在这里。</p>
        <div v-if="!steps.length" style="text-align:center;padding:30px 0;color:#9ca3af;font-size:13px">等待提问…</div>
        <div v-for="(s, i) in steps" :key="i" class="step-item">
          <div class="name">{{ s.node }}</div>
          <div class="detail">{{ s.detail }}</div>
          <div class="time">{{ s.time }}</div>
        </div>
        <el-divider />
        <div class="muted" style="font-size:12px;line-height:1.8">
          <div>知识库文件：{{ knowledge.files?.length || 0 }} 个</div>
          <div>知识切片：{{ knowledge.chunks || 0 }} 条</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { chatApi } from '@/api'
import { useUserStore } from '@/stores/user'

const store = useUserStore()
const me = computed(() => store.userInfo.real_name || store.userInfo.username || '我')
const examples = ['实验室有哪些开放时间？', '预约规则是什么？', '列出所有设备', '帮我预约人工智能实验室明天 14:00 到 16:00']
const input = ref('')
const busy = ref(false)
const messages = ref([])
const steps = ref([])
const knowledge = ref({ files: [], chunks: 0 })
const bodyRef = ref()

function scrollBottom() {
  nextTick(() => { if (bodyRef.value) bodyRef.value.scrollTop = bodyRef.value.scrollHeight })
}
function clearChat() { messages.value = []; steps.value = [] }

async function send(text) {
  const question = (text || input.value).trim()
  if (!question || busy.value) return
  input.value = ''
  const history = messages.value.filter(m => m.content).map(m => ({ role: m.role === 'user' ? 'user' : 'assistant', content: m.content }))
  messages.value.push({ role: 'user', content: question })
  messages.value.push({ role: 'ai', content: '', streaming: true })
  const aiMsg = messages.value[messages.value.length - 1]
  steps.value = []
  busy.value = true
  scrollBottom()

  try {
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('lab_token')}` },
      body: JSON.stringify({ message: question, history, stream: true })
    })
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
    const reader = resp.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const parts = buffer.split('\n\n')
      buffer = parts.pop() || ''
      for (const part of parts) {
        let event = '', data = ''
        for (const line of part.split('\n')) {
          if (line.startsWith('event: ')) event = line.slice(7)
          else if (line.startsWith('data: ')) data = line.slice(6)
        }
        if (!data) continue
        let payload
        try { payload = JSON.parse(data) } catch { continue }
        if (event === 'step') steps.value.push(payload)
        else if (event === 'token') { aiMsg.content += payload.content || ''; scrollBottom() }
        else if (event === 'done') { aiMsg.content = payload.answer || aiMsg.content; aiMsg.booking = payload.booking }
        else if (event === 'error') { aiMsg.content = `出错了：${payload.message}`; ElMessage.error(payload.message) }
      }
    }
  } catch (e) {
    aiMsg.content = `连接失败：${e.message}。请确认后端服务已启动。`
  } finally {
    aiMsg.streaming = false
    busy.value = false
    scrollBottom()
  }
}

onMounted(async () => { try { knowledge.value = await chatApi.knowledge() } catch { /* ignore */ } })
</script>

<style scoped>
.dot { width:7px;height:7px;border-radius:50%;background:var(--brand);animation:blink 1s infinite;margin-right:8px; }
.cursor { color: var(--brand); animation: blink .8s infinite; }
@keyframes blink { 50% { opacity: .25; } }
</style>
