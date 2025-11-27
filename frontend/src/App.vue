<template>
  <div id="app" class="min-h-screen bg-gray-900 text-white">
    <!-- 顶部导航栏 -->
    <div class="fixed top-0 left-0 right-0 z-50 bg-gray-800 border-b border-gray-700">
      <div class="flex items-center justify-between px-4 py-3">
        <!-- 左侧区域 -->
        <div class="flex items-center space-x-3">
           <button
              @click="chatStore.toggleSidebar"
              class="p-1.5 text-gray-400 hover:text-white transition-colors hidden md:block"
              title="折叠侧边栏"
            >
              <font-awesome-icon :icon="chatStore.sidebarCollapsed ? 'chevron-right' : 'chevron-left'" class="text-sm" />
            </button>
            
            <div class="flex items-center space-x-2">
              <router-link to="/" class="flex items-center space-x-2">
                <div class="w-6 h-6 bg-gradient-to-r from-blue-500 to-purple-600 rounded flex items-center justify-center">
                  <font-awesome-icon icon="brain" class="text-white text-sm" />
                </div>
                <h1 class="text-lg font-semibold text-white">心理咨询机器人</h1>
              </router-link>
            </div>
        </div>

        <!-- 右侧区域 -->
        <div class="flex items-center space-x-2">
           <div v-if="userStore.isLoggedIn" class="flex items-center space-x-1">
              <span class="text-gray-300 text-sm hidden sm:block">{{ userStore.userInfo?.username || userStore.userInfo?.email }}</span>
              <button 
                @click="showProfile = true"
                class="p-1.5 text-gray-400 hover:text-white transition-colors"
                title="用户资料"
              >
                <font-awesome-icon icon="user" class="text-sm" />
              </button>
              <button 
                @click="userStore.logout()"
                class="p-1.5 text-gray-400 hover:text-white transition-colors"
                title="退出登录"
              >
                <font-awesome-icon icon="sign-out-alt" class="text-sm" />
              </button>
            </div>
            <div v-else>
              <router-link
                to="/login"
                class="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded text-sm transition-colors"
              >
                登录
              </router-link>
            </div>
        </div>
      </div>
    </div>
    
    <!-- 路由视图 -->
    <router-view />

    <!-- 模态框 (Profile) -->
    <ProfileView v-if="showProfile" @close="showProfile = false" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from './stores/user'
import { useChatStore } from './stores/chat'
import ProfileView from './views/ProfileView.vue'

const userStore = useUserStore()
const chatStore = useChatStore()
const showProfile = ref(false)

onMounted(() => {
  userStore.initialize()
})
</script>
