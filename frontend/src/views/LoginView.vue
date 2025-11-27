<template>
  <div class="flex items-center justify-center min-h-screen bg-gray-900">
    <div class="w-full max-w-md p-6 bg-gray-800 rounded-lg shadow-xl">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-bold text-white">登录</h2>
        <router-link to="/" class="text-gray-400 hover:text-white transition-colors">
          <font-awesome-icon icon="times" />
        </router-link>
      </div>

      <LoginComponent @login-success="handleLoginSuccess" />
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import LoginComponent from '../components/LoginComponent.vue'

const router = useRouter()
const userStore = useUserStore()

const handleLoginSuccess = (userData) => {
  // Login component usually handles the API call and cookie setting
  // We just update the store and redirect
  // Note: userStore.initialize() might be needed or manual set
  userStore.setUserData(userData, getCookie('token'))
  router.push('/')
}

// Helper to get cookie since we are not importing it yet
function getCookie(name) {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(';').shift()
}
</script>
