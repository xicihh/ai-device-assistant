<template>
  <div class="chat-container">
    <div class="chat-header">设备智能运维助手</div>
    
    <div class="message-list" ref="msgList">
      <div v-for="(msg, idx) in messages" :key="idx" :class="['message', msg.role]">
        <div class="bubble">
          <span v-html="msg.content"></span>
          <div v-if="msg.sources" class="sources">
            <span v-for="(s, i) in msg.sources" :key="i" class="source-tag">
              [{{i+1}}] {{s.source}}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 失败回退表单 -->
    <el-form v-if="showFallbackForm" label-width="80px" class="fallback-form">
      <el-form-item label="查询类型">
        <el-select v-model="form.type">
          <el-option label="设备状态" value="device" />
          <el-option label="区域告警" value="alert" />
          <el-option label="时段简报" value="report" />
        </el-select>
      </el-form-item>
      <el-form-item label="参数">
        <el-input v-model="form.param" placeholder="如 DEV001 / 机房A" />
      </el-form-item>
      <el-button type="primary" @click="submitForm">提交查询</el-button>
    </el-form>

    <div class="input-bar">
      <el-input v-model="inputText" placeholder="输入问题，如：DEV001现在状态怎么样" @keyup.enter="send" />
      <el-button type="primary" @click="send">发送</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import axios from 'axios'

const messages = ref([])
const inputText = ref('')
const showFallbackForm = ref(false)
const form = ref({ type: 'device', param: '' })
const msgList = ref(null)

const scrollBottom = () => {
  nextTick(() => {
    msgList.value.scrollTop = msgList.value.scrollHeight
  })
}

const send = async () => {
  if (!inputText.value.trim()) return
  const text = inputText.value
  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  
  // 占位AI消息
  const aiMsg = { role: 'assistant', content: '', sources: [] }
  messages.value.push(aiMsg)
  
  const es = new EventSource(`http://localhost:8000/api/chat/stream?query=${encodeURIComponent(text)}`)
  
  es.onmessage = (e) => {
    const data = JSON.parse(e.data)
    if (data.done) {
      aiMsg.sources = data.sources || []
      es.close()
      // 演示：如果识别失败可展示回退表单
      // showFallbackForm.value = true
      return
    }
    aiMsg.content += data.content
    scrollBottom()
  }
  
  es.onerror = () => {
    es.close()
    showFallbackForm.value = true
  }
}

const submitForm = () => {
  // 表单提交逻辑，直接调用对应接口
  showFallbackForm.value = false
}
</script>

<style scoped>
.chat-container { width: 800px; margin: 20px auto; height: 90vh; display: flex; flex-direction: column; border: 1px solid #eee; border-radius: 8px; }
.chat-header { padding: 16px; border-bottom: 1px solid #eee; font-size: 18px; font-weight: bold; }
.message-list { flex: 1; overflow-y: auto; padding: 20px; }
.message { margin-bottom: 16px; }
.message.user { text-align: right; }
.bubble { display: inline-block; max-width: 70%; padding: 12px 16px; border-radius: 8px; background: #f5f5f5; }
.message.user .bubble { background: #409eff; color: white; }
.sources { margin-top: 8px; font-size: 12px; color: #999; }
.source-tag { margin-right: 8px; }
.input-bar { display: flex; gap: 8px; padding: 12px; border-top: 1px solid #eee; }
.fallback-form { padding: 12px; background: #fff7e6; border-top: 1px solid #ffd591; }
</style>
