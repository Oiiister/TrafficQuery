import { defineStore } from 'pinia'
import * as authApi from '../api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: null,
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    isAdmin: (state) => state.user?.role === 1,
  },
  actions: {
    async login(payload) {
      const { data } = await authApi.login(payload)
      this.token = data.access_token
      this.user = data.user
      localStorage.setItem('token', this.token)
      return data
    },
    async register(payload) {
      const { data } = await authApi.register(payload)
      return data
    },
    async fetchMe() {
      const { data } = await authApi.me()
      this.user = data
      return data
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
    },
  },
})
