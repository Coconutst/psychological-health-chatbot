import { defineStore } from 'pinia'
import api from '../api/index.js'

export const useChatStore = defineStore('chat', {
  state: () => ({
    conversations: [],
    currentConversationId: null,
    currentMessages: [],
    isLoading: false,
    sidebarCollapsed: false
  }),

  actions: {
    async loadConversations() {
      try {
        const response = await api.getConversations()
        if (response.success) {
          this.conversations = response.data
        }
      } catch (error) {
        console.error('Failed to load conversations:', error)
      }
    },

    async loadMessages(conversationId) {
      if (!conversationId) return
      if (conversationId.startsWith('temp_')) {
        this.currentMessages = []
        return
      }

      this.isLoading = true
      try {
        const response = await api.getMessages(conversationId)
        if (response.success) {
          this.currentMessages = response.data
        }
      } catch (error) {
        console.error('Failed to load messages:', error)
      } finally {
        this.isLoading = false
      }
    },

    async selectConversation(conversationId) {
      this.currentConversationId = conversationId
      await this.loadMessages(conversationId)
    },

    async createNewConversation() {
      try {
        const response = await api.createConversation()
        if (response.success) {
          this.conversations.unshift(response.data)
          this.currentConversationId = response.data.conversation_id
          this.currentMessages = []
          return response.data.conversation_id
        }
      } catch (error) {
        console.error('Failed to create conversation:', error)
      }
    },

    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
    },

    addMessage(message) {
      this.currentMessages.push(message)
    },

    clearMessages() {
      this.currentMessages = []
    }
  }
})
