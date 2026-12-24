import { defineStore } from 'pinia'
import { authApi } from '@/api'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('lab_token') || '',
    userInfo: (() => {
      try { return JSON.parse(localStorage.getItem('lab_user') || '{}') } catch { return {} }
    })()
  }),
  actions: {
    async login(data) {
      const res = await authApi.login(data)
      this.setUser(res.token, res.user)
      return res
    },
    async register(data) {
      return await authApi.register(data)
    },
    setUser(token, user) {
      this.token = token
      this.userInfo = user || {}
      localStorage.setItem('lab_token', token)
      localStorage.setItem('lab_user', JSON.stringify(user || {}))
    },
    updateUser(user) {
      this.userInfo = { ...this.userInfo, ...user }
      localStorage.setItem('lab_user', JSON.stringify(this.userInfo))
    },
    async fetchProfile() {
      const user = await authApi.me()
      this.updateUser(user)
      return user
    },
    logout() {
      this.token = ''
      this.userInfo = {}
      localStorage.removeItem('lab_token')
      localStorage.removeItem('lab_user')
    }
  }
})
