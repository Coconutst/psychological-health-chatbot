import { defineStore } from 'pinia'
import api from '../api/index.js'
import { getCookie, setCookie, removeCookie } from '../utils/cookie.js'

export const useUserStore = defineStore('user', {
  state: () => ({
    userInfo: null,
    isLoggedIn: false,
    token: null
  }),

  actions: {
    initialize() {
      const token = getCookie('token')
      const userInfoCookie = getCookie('userInfo')

      if (token && userInfoCookie && userInfoCookie !== 'undefined') {
        try {
          this.token = token
          this.userInfo = JSON.parse(userInfoCookie)
          this.isLoggedIn = true
        } catch (error) {
          console.error('Failed to parse user info:', error)
          this.logout()
        }
      }
    },

    async login(username, password) {
      // 这里调用 api.login (需要确认 api 是否有这个方法，原 App.vue 是用 LoginComponent 处理)
      // 假设 LoginComponent 处理了 API 调用并返回结果
      // 这里我们主要处理状态更新
    },

    setUserData(userData, token) {
      this.userInfo = userData
      this.isLoggedIn = true
      this.token = token
      // Cookies are usually set by the caller or api/index.js, but we can ensure it here if needed
    },

    logout() {
      this.token = null
      this.userInfo = null
      this.isLoggedIn = false
      removeCookie('token')
      removeCookie('userInfo')
    }
  }
})
