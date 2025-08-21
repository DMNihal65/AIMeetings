import { create } from 'zustand'
import { persist } from 'zustand/middleware'

const useAuthStore = create(
  persist(
    (set, get) => ({
      // State
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      // Actions
      setUser: (user) => set({ user, isAuthenticated: !!user }),
      
      setToken: (token) => set({ token }),
      
      setLoading: (isLoading) => set({ isLoading }),
      
      setError: (error) => set({ error }),
      
      login: async (email, password) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('http://localhost:8000/api/auth/login', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password }),
          })

          if (!response.ok) {
            const errorData = await response.json()
            throw new Error(errorData.detail || 'Login failed')
          }

          const data = await response.json()
          
          set({ 
            token: data.access_token,
            isAuthenticated: true,
            isLoading: false,
            error: null
          })

          // Fetch user info
          await get().fetchUserInfo()
          
          return { success: true }
        } catch (error) {
          set({ 
            isLoading: false, 
            error: error.message,
            isAuthenticated: false,
            token: null,
            user: null
          })
          return { success: false, error: error.message }
        }
      },

      signup: async (email, password) => {
        set({ isLoading: true, error: null })
        try {
          const response = await fetch('http://localhost:8000/api/auth/signup', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password }),
          })

          if (!response.ok) {
            const errorData = await response.json()
            throw new Error(errorData.detail || 'Signup failed')
          }

          const data = await response.json()
          
          set({ 
            token: data.access_token,
            isAuthenticated: true,
            isLoading: false,
            error: null
          })

          // Fetch user info
          await get().fetchUserInfo()
          
          return { success: true }
        } catch (error) {
          set({ 
            isLoading: false, 
            error: error.message,
            isAuthenticated: false,
            token: null,
            user: null
          })
          return { success: false, error: error.message }
        }
      },

      fetchUserInfo: async () => {
        const { token } = get()
        if (!token) return

        try {
          const response = await fetch('http://localhost:8000/api/auth/me', {
            headers: {
              'Authorization': `Bearer ${token}`,
            },
          })

          if (!response.ok) {
            throw new Error('Failed to fetch user info')
          }

          const userData = await response.json()
          set({ user: userData })
        } catch (error) {
          console.error('Failed to fetch user info:', error)
          // Don't set error here as it's not critical
        }
      },

      logout: () => {
        set({
          user: null,
          token: null,
          isAuthenticated: false,
          isLoading: false,
          error: null,
        })
      },

      clearError: () => set({ error: null }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ 
        token: state.token,
        user: state.user,
        isAuthenticated: state.isAuthenticated 
      }),
    }
  )
)

export default useAuthStore
