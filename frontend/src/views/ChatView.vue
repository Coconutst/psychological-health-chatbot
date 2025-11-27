<template>
  <div class="flex h-screen bg-gray-900">
    <!-- Sidebar -->
    <div
      class="fixed left-0 top-16 bottom-0 z-30 flex-shrink-0 hidden md:block transition-all duration-300 ease-in-out bg-gray-800"
      :class="chatStore.sidebarCollapsed ? 'w-0' : 'w-60'"
    >
      <div
        class="h-full overflow-hidden transition-all duration-300 ease-in-out"
        :class="chatStore.sidebarCollapsed ? 'w-0 opacity-0' : 'w-60 opacity-100'"
      >
        <Sidebar
          :conversations="chatStore.conversations"
          :current-conversation-id="chatStore.currentConversationId"
          :is-logged-in="userStore.isLoggedIn"
          :is-collapsed="chatStore.sidebarCollapsed"
          @new-conversation="handleNewConversation"
          @select-conversation="handleSelectConversation"
          @delete-conversation="handleDeleteConversation"
          @title-updated="handleTitleUpdated"
        />
      </div>
    </div>

    <!-- Main Chat Area -->
    <div
      class="flex-1 flex flex-col pt-16 h-full transition-all duration-300 ease-in-out"
      :class="chatStore.sidebarCollapsed ? 'md:ml-0' : 'md:ml-60'"
    >
      <ChatArea
        :conversation-id="chatStore.currentConversationId"
        :messages="chatStore.currentMessages"
        :is-loading="chatStore.isLoading"
        :is-logged-in="userStore.isLoggedIn"
        :sidebar-collapsed="chatStore.sidebarCollapsed"
        @send-message="handleSendMessage"
        @clear-chat="handleClearChat"
        @export-chat="handleExportChat"
        @feedback-updated="handleFeedbackUpdated"
      />
    </div>
  </div>
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useChatStore } from '../stores/chat'
import Sidebar from '../components/Sidebar.vue'
import ChatArea from '../components/ChatArea.vue'
import api from '../api/index.js'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const chatStore = useChatStore()

// 初始化
onMounted(async () => {
  if (userStore.isLoggedIn) {
    await chatStore.loadConversations()

    // 如果路由有ID，选中该对话
    if (route.params.id) {
      await chatStore.selectConversation(route.params.id)
    } else if (chatStore.conversations.length > 0 && !chatStore.currentConversationId) {
      // 否则选中第一个
      await chatStore.selectConversation(chatStore.conversations[0].conversation_id)
    }
  }
})

// 监听路由参数变化
watch(() => route.params.id, async (newId) => {
  if (newId && newId !== chatStore.currentConversationId) {
    await chatStore.selectConversation(newId)
  }
})

const handleNewConversation = async () => {
  await chatStore.createNewConversation()
  if (chatStore.currentConversationId) {
    router.push(`/chat/${chatStore.currentConversationId}`)
  }
}

const handleSelectConversation = (id) => {
  router.push(`/chat/${id}`)
}

const handleDeleteConversation = async (id) => {
  // Logic from App.vue
  try {
    const response = await api.deleteConversation(id)
    if (response.success) {
      chatStore.conversations = chatStore.conversations.filter(c => c.conversation_id !== id)
      if (chatStore.currentConversationId === id) {
        if (chatStore.conversations.length > 0) {
          handleSelectConversation(chatStore.conversations[0].conversation_id)
        } else {
          chatStore.currentConversationId = null
          chatStore.currentMessages = []
          router.push('/')
        }
      }
    }
  } catch (error) {
    console.error('Failed to delete conversation:', error)
  }
}

const handleSendMessage = async (content) => {
  // Logic from App.vue (simplified)
  // If not logged in, handle temp chat (omitted for brevity, can check userStore)
  if (!userStore.isLoggedIn) {
      // Handle guest chat logic
      const userMessage = {
          id: Date.now(),
          role: 'user',
          content: content,
          timestamp: new Date().toISOString()
      }
      chatStore.addMessage(userMessage)

      const aiMessage = {
          id: Date.now() + 1,
          role: 'assistant',
          content: '请登录以保存您的对话记录。',
          timestamp: new Date().toISOString()
      }
      chatStore.addMessage(aiMessage)
      return
  }

  if (!chatStore.currentConversationId) {
    await chatStore.createNewConversation()
    router.push(`/chat/${chatStore.currentConversationId}`)
  }

  chatStore.isLoading = true

  const userMessage = {
    id: Date.now(),
    role: 'user',
    content: content,
    timestamp: new Date().toISOString()
  }
  chatStore.addMessage(userMessage)

  const aiMessage = {
    id: Date.now() + 1,
    role: 'assistant',
    content: '',
    timestamp: new Date().toISOString()
  }
  chatStore.addMessage(aiMessage)

  try {
    await api.streamChat(
      content,
      chatStore.currentConversationId,
      (data) => {
        if (data.content) {
          aiMessage.content += data.content
        }
      },
      () => console.log('Message sent'),
      (error) => {
        aiMessage.content += '\n[错误: 发送失败]'
        console.error(error)
      }
    )
  } finally {
    chatStore.isLoading = false
  }
}

const handleClearChat = () => chatStore.clearMessages()

const handleExportChat = () => {
    // Export logic
    if (chatStore.currentMessages.length === 0) return

    const content = chatStore.currentMessages
    .map(msg => `${msg.role === 'user' ? '用户' : 'AI'}: ${msg.content}`)
    .join('\n\n')

    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `chat-${new Date().toISOString().slice(0, 10)}.txt`
    a.click()
    URL.revokeObjectURL(url)
}

const handleFeedbackUpdated = async (messageId, feedback) => {
    // Logic
}

const handleTitleUpdated = async () => {
    await chatStore.loadConversations()
}
</script>
