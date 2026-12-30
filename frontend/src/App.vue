<template>
  <div class="chat-container">
    <div class="chat-header">设备智能运维助手</div>
    
    <div class="message-list" ref="msgList">
      <div 
        v-for="(msg, idx) in messages" 
        :key="idx" 
        :class="['message', msg.role]"
      >
        <div class="bubble">
          <!-- 用插值渲染，避免v-html的异常 -->
          <span>{{ msg.content }}</span>
          <div v-if="msg.sources && msg.sources.length" class="sources">
            <span v-for="(s, i) in msg.sources" :key="i" class="source-tag">
              [{{i+1}}] {{s.source}}
            </span>
          </div>
        </div>
      </div>
    </div>

    <div class="input-bar">
      <el-input 
        v-model="inputText" 
        placeholder="输入问题，如：DEV001现在状态怎么样" 
        @keyup.enter="send" 
      />
      <el-button type="primary" @click="send">发送</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'

const messages = ref([])
const inputText = ref('')
const msgList = ref(null)
let eventSource = null // 全局保存连接，避免重复创建

const scrollBottom = () => {
  nextTick(() => {
    if (msgList.value) {
      msgList.value.scrollTop = msgList.value.scrollHeight
    }
  })
}

const send = async () => {
  const text = inputText.value.trim()
  if (!text) return
  
  // 1. 添加用户消息
  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  
  // 2. 先插入空的AI消息占位，记录它的索引
  const aiMsgIndex = messages.value.length
  messages.value.push({
    role: 'assistant',
    content: '',
    sources: [],
    verifyPass: true
  })
  
  // 关闭上一个连接
  if (eventSource) {
    eventSource.close()
    eventSource = null
  }

  const streamUrl = `http://localhost:8000/api/chat/stream?query=${encodeURIComponent(text)}`
  eventSource = new EventSource(streamUrl)

  // 连接成功回调（调试用）
  eventSource.onopen = () => {
    console.log('SSE 连接已建立')
  }

  // 核心：接收消息（全小写onmessage，驼峰会失效！）
  eventSource.onmessage = (e) => {
    try {
      const data = JSON.parse(e.data)
      console.log('收到流式数据:', data) // 打开控制台就能看到

      if (data.done) {
        // 流式结束，回填来源和校验结果
        messages.value[aiMsgIndex].sources = data.sources || []
        messages.value[aiMsgIndex].verifyPass = data.verify_pass
        eventSource.close()
        eventSource = null
        return
      }

      // 关键：通过索引修改数组元素，强制触发响应式更新
      messages.value[aiMsgIndex].content += data.content
      scrollBottom()

    } catch (err) {
      console.error('解析失败:', err, '原始数据:', e.data)
    }
  }

  // 错误回调
  eventSource.onerror = (err) => {
    console.error('SSE 连接错误:', err)
    messages.value[aiMsgIndex].content += '\n\n⚠️ 连接异常，请重试'
    eventSource.close()
    eventSource = null
  }
}
</script>

<style scoped>
.chat-container {
  width: 800px;
  margin: 20px auto;
  height: 90vh;
  display: flex;
  flex-direction: column;
  border: 1px solid #eee;
  border-radius: 8px;
}
.chat-header {
  padding: 16px;
  border-bottom: 1px solid #eee;
  font-size: 18px;
  font-weight: bold;
  text-align: center;
}
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #fafafa;
}
.message {
  margin-bottom: 16px;
  display: flex;
}
.message.user {
  justify-content: flex-end;
}
.bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  background: #ffffff;
  border: 1px solid #ebeef5;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
}
.message.user .bubble {
  background: #409eff;
  color: white;
  border-color: #409eff;
}
.sources {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
  border-top: 1px solid #ebeef5;
  padding-top: 6px;
}
.source-tag {
  margin-right: 8px;
}
.input-bar {
  display: flex;
  gap: 8px;
  padding: 12px;
  border-top: 1px solid #eee;
  background: #fff;
}
</style>
