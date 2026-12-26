<!-- -->
<!--deepseek-ai/DeepSeek-R1-->
<template>
  <div class="chat-container">
    <!-- 历史对话记录列表 -->
    <div class="history-sidebar">
      <div class="history-header">
        <h3>对话历史</h3>
        <button @click="createNewChat" class="new-chat-btn">
          <i class="plus-icon">+</i> 新对话
        </button>
      </div>
      <div class="history-list">
        <div
          v-for="(chat, index) in chatHistoryList"
          :key=""
          :class="['history-item', selectedChatId === chat.id ? 'active' : '']"
          @click="loadChat(chat.id)"
        >
          <span class="chat-title">{{ chat.title || '未命名对话' }}</span>
          <span class="chat-date">{{ formatDate(chat.timestamp) }}</span>
          <button
            class="delete-chat-btn"
            @click.stop="deleteChat(chat.id)"
          >
            🗑️
          </button>
        </div>
      </div>
    </div>

    <!-- 聊天主界面 -->
    <div class="chat-main">
      <div class="chat-history" ref="chatHistoryRef">
        <div
          v-for="(message, index) in currentChatMessages"
          :key="index"
          :class="['message-wrapper', message.role === 'user' ? 'user-message' : 'ai-message']"
        >
          <div class="message-content">
            <div class="message-header">
              <strong>{{ message.role === 'user' ? 'You' : 'AI Assistant' }}</strong>
            </div>
            <div class="message-body markdown-body" v-html="formatMessage(message.content)"></div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="chat-input-container">
        <textarea
          v-model="userInput"
          class="chat-input"
          placeholder="输入消息 (支持 Markdown)"
          @keyup.enter.exact="sendMessage"
          :disabled="isLoading"
        ></textarea>
        <button
          class="send-button"
          @click="sendMessage"
          :disabled="isLoading || !userInput.trim()"
        >
          {{ isLoading ? '发送中...' : '发送' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue';
import { marked } from 'marked';
import DOMPurify from 'dompurify';
import { v4 as uuidv4 } from 'uuid';

// Marked配置
marked.setOptions({
  gfm: true,
  breaks: true,
});

// 本地存储管理
const STORAGE_KEY = '';

// 状态管理
const chatHistoryList = ref([]);
const selectedChatId = ref(null);
const currentChatMessages = ref([]);
const userInput = ref('');
const isLoading = ref(false);
const chatHistoryRef = ref(null);

// 加载历史记录
const loadChatHistory = () => {
  const stored = localStorage.getItem(STORAGE_KEY);
  chatHistoryList.value = stored ? JSON.parse(stored) : [];

  // 如果没有聊天记录，创建一个新的
  if (chatHistoryList.value.length === 0) {
    createNewChat();
  } else {
    // 默认选择最近的对话
    selectedChatId.value = chatHistoryList.value[0].id;
    loadChat(selectedChatId.value);
  }
};

// 创建新对话
const createNewChat = () => {
  const newChat = {
    id: uuidv4(),
    title: `新对话 ${chatHistoryList.value.length + 1}`,
    messages: [],
    timestamp: Date.now()
  };

  chatHistoryList.value.unshift(newChat);
  saveChatHistory();

  selectedChatId.value = newChat.id;
  currentChatMessages.value = [];
};

// 加载指定对话
const loadChat = (chatId) => {
  selectedChatId.value = chatId;
  const chat = chatHistoryList.value.find(c => c.id === chatId);
  currentChatMessages.value = chat ? chat.messages : [];

  // 滚动到底部
  nextTick(() => scrollToBottom());
};

// 删除对话
const deleteChat = (chatId) => {
  const index = chatHistoryList.value.findIndex(c => c.id === chatId);

  if (index !== -1) {
    chatHistoryList.value.splice(index, 1);

    // 如果删除的是当前对话，选择另一个或创建新对话
    if (selectedChatId.value === chatId) {
      if (chatHistoryList.value.length > 0) {
        selectedChatId.value = chatHistoryList.value[0].id;
        loadChat(selectedChatId.value);
      } else {
        createNewChat();
      }
    }

    saveChatHistory();
  }
};

// 保存聊天历史
const saveChatHistory = () => {
  // 更新当前对话的消息
  const currentChatIndex = chatHistoryList.value.findIndex(
    c => c.id === selectedChatId.value
  );

  if (currentChatIndex !== -1) {
    chatHistoryList.value[currentChatIndex].messages = currentChatMessages.value;
    chatHistoryList.value[currentChatIndex].timestamp = Date.now();
  }

  localStorage.setItem(STORAGE_KEY, JSON.stringify(chatHistoryList.value));
};

// 发送消息
const sendMessage = async () => {
  if (!userInput.value.trim() || isLoading.value) return;

  const userMessage = {
    role: 'user',
    content: userInput.value.trim()
  };

  currentChatMessages.value.push(userMessage);
  userInput.value = '';
  isLoading.value = true;

  await nextTick();
  scrollToBottom();

  try {
    const options = {
      method: 'POST',
      headers: {
        Authorization: '',
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: "Qwen/QwQ-32B",
        // deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B
        messages: currentChatMessages.value,
        stream: false,
        max_tokens:2048,
        temperature: 0.7
      })
    };

    const response = await fetch('https://api.siliconflow.cn/v1/chat/completions', options);
    const data = await response.json();

    if (data?.choices?.[0]?.message?.content) {
      const aiResponse = {
        role: 'assistant',
        content: data.choices[0].message.content
      };

      currentChatMessages.value.push(aiResponse);

      // 自动更新对话标题（仅在第一条消息时）
      const currentChat = chatHistoryList.value.find(c => c.id === selectedChatId.value);
      if (currentChat && (!currentChat.title || currentChat.title.startsWith('新对话'))) {
        currentChat.title = aiResponse.content.slice(0, 20) + '...';
      }
    }
  } catch (error) {
    console.error('API request failed:', error);
    currentChatMessages.value.push({
      role: 'assistant',
      content: '抱歉，请求发生错误。'
    });
  } finally {
    isLoading.value = false;

    // 保存当前对话
    saveChatHistory();

    await nextTick();
    scrollToBottom();
  }
};

// 格式化消息
const formatMessage = (content) => {
  return DOMPurify.sanitize(marked.parse(content));
};

// 滚动到底部
const scrollToBottom = () => {
  if (chatHistoryRef.value) {
    chatHistoryRef.value.scrollTop = chatHistoryRef.value.scrollHeight;
  }
};

// 格式化日期
const formatDate = (timestamp) => {
  const date = new Date(timestamp);
  return date.toLocaleString();
};

// 组件挂载时加载历史记录
onMounted(() => {
  loadChatHistory();
});
</script>

<style scoped>
.chat-container {
  display: flex;
  height: 100vh;
  background-color: #f0f2f5;
}

.history-sidebar {
  width: 300px;
  background-color: #ffffff;
  border-right: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #e0e0e0;
}

.new-chat-btn {
  background-color: #4CAF50;
  color: white;
  border: none;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
}

.history-list {
  flex-grow: 1;
  overflow-y: auto;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 15px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background-color 0.2s;
}

.history-item:hover {
  background-color: #f5f5f5;
}

.history-item.active {
  background-color: #e6f3ff;
}

.chat-title {
  flex-grow: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chat-date {
  font-size: 0.8em;
  color: #888;
  margin-left: 10px;
}

.delete-chat-btn {
  background: none;
  border: none;
  cursor: pointer;
  opacity: 0.5;
  transition: opacity 0.2s;
}

.delete-chat-btn:hover {
  opacity: 1;
}

.chat-main {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-history {
  flex-grow: 1;
  overflow-y: auto;
  padding: 20px;
}

.message-wrapper {
  display: flex;
  margin-bottom: 8px;
}

.user-message {
  justify-content: flex-end;
}

.ai-message {
  justify-content: flex-start;
}

.message-content {
  max-width: 80%;
  padding: 12px 16px;
  border-radius: 12px;
  overflow-wrap: break-word;
}

.user-message .message-content {
  background-color: #e3f2fd;
  color: #0d47a1;
  border-radius: 12px 12px 0 12px;
}

.ai-message .message-content {
  background-color: #ffffff;
  color: #333333;
  border: 1px solid #e0e0e0;
  border-radius: 12px 12px 12px 0;
}

.message-header {
  margin-bottom: 4px;
  font-size: 0.85rem;
  opacity: 0.8;
}

.message-body {
  line-height: 1.5;
}

/* Enhanced Markdown styling */
.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3),
.markdown-body :deep(h4),
.markdown-body :deep(h5),
.markdown-body :deep(h6) {
  margin-top: 12px;
  margin-bottom: 8px;
  font-weight: 600;
  line-height: 1.25;
}

.markdown-body :deep(h1) {
  font-size: 1.5em;
  border-bottom: 1px solid #eaecef;
  padding-bottom: 0.3em;
}

.markdown-body :deep(h2) {
  font-size: 1.3em;
  border-bottom: 1px solid #eaecef;
  padding-bottom: 0.3em;
}

.markdown-body :deep(h3) {
  font-size: 1.15em;
}

.markdown-body :deep(h4) {
  font-size: 1em;
}

.markdown-body :deep(p) {
  margin: 0 0 8px 0;
}

.markdown-body :deep(a) {
  color: #0366d6;
  text-decoration: none;
}

.markdown-body :deep(a:hover) {
  text-decoration: underline;
}

.markdown-body :deep(code) {
  background-color: rgba(27, 31, 35, 0.05);
  padding: 0.2em 0.4em;
  border-radius: 3px;
  font-family: SFMono-Regular, Consolas, "Liberation Mono", Menlo, monospace;
  font-size: 85%;
}

.markdown-body :deep(pre) {
  background-color: #f6f8fa;
  padding: 16px;
  border-radius: 6px;
  overflow: auto;
  margin: 8px 0;
}

.markdown-body :deep(pre code) {
  background-color: transparent;
  padding: 0;
  margin: 0;
  font-size: 85%;
  line-height: 1.45;
  white-space: pre;
  word-break: normal;
  word-wrap: normal;
  display: block;
}

.markdown-body :deep(blockquote) {
  margin: 8px 0;
  padding: 0 1em;
  color: #6a737d;
  border-left: 0.25em solid #dfe2e5;
}

.markdown-body :deep(img) {
  max-width: 100%;
  box-sizing: content-box;
  background-color: #fff;
}

.markdown-body :deep(table) {
  border-collapse: collapse;
  border-spacing: 0;
  margin: 12px 0;
  width: 100%;
  overflow: auto;
  display: block;
}

.markdown-body :deep(table tr) {
  background-color: #fff;
  border-top: 1px solid #c6cbd1;
}

.markdown-body :deep(table tr:nth-child(2n)) {
  background-color: #f6f8fa;
}

.markdown-body :deep(table th),
.markdown-body :deep(table td) {
  padding: 6px 13px;
  border: 1px solid #dfe2e5;
}

.markdown-body :deep(table th) {
  font-weight: 600;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 2em;
  margin: 8px 0;
}

.markdown-body :deep(li) {
  margin: 4px 0;
}

.markdown-body :deep(hr) {
  height: 0.25em;
  padding: 0;
  margin: 24px 0;
  background-color: #e1e4e8;
  border: 0;
}

/* End of Markdown styling */

.chat-input-container {
  display: flex;
  padding: 16px;
  background-color: #ffffff;
  border-top: 1px solid #e0e0e0;
}

.chat-input {
  flex: 1;
  min-height: 40px;
  max-height: 120px;
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 20px;
  resize: none;
  font-family: inherit;
  font-size: 14px;
  line-height: 1.4;
  outline: none;
  transition: border-color 0.3s;
}

.chat-input:focus {
  border-color: #2196f3;
}

.send-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 40px;
  margin-left: 8px;
  background-color: #1976d2;
  color: white;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.send-button:hover:not(:disabled) {
  background-color: #1565c0;
}

.send-button:disabled {
  background-color: #b0bec5;
  cursor: not-allowed;
}

.loading-icon {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
</style>
