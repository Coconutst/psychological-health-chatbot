<template>
  <div class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
    <div class="bg-gray-800 rounded-lg p-6 w-full max-w-md mx-auto relative">
      <button @click="$emit('close')" class="absolute top-4 right-4 text-gray-400 hover:text-white">
        <font-awesome-icon icon="times" />
      </button>

      <UserProfile :user-info="userStore.userInfo" @close="$emit('close')" />
    </div>
  </div>
</template>

<script setup>
import { useUserStore } from '../stores/user'
import UserProfile from '../components/UserProfile.vue'

const userStore = useUserStore()
defineEmits(['close'])
</script>
