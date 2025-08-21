import { create } from 'zustand'
import useAuthStore from './authStore'

const useMeetingStore = create((set, get) => ({
  // State
  meetings: [],
  currentMeeting: null,
  uploadProgress: 0,
  isUploading: false,
  isLoading: false,
  error: null,

  // Actions
  setMeetings: (meetings) => set({ meetings }),
  
  setCurrentMeeting: (meeting) => set({ currentMeeting: meeting }),
  
  setUploadProgress: (progress) => set({ uploadProgress: progress }),
  
  setUploading: (isUploading) => set({ isUploading }),
  
  setLoading: (isLoading) => set({ isLoading }),
  
  setError: (error) => set({ error }),

  uploadFile: async (file) => {
    const token = useAuthStore.getState().token
    if (!token) {
      throw new Error('No authentication token')
    }

    set({ isUploading: true, uploadProgress: 0, error: null })

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('http://localhost:8000/api/upload/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Upload failed')
      }

      const data = await response.json()
      
      set({ 
        isUploading: false,
        uploadProgress: 100,
        currentMeeting: data,
        error: null
      })

      // Start polling for status
      get().pollAnalysisStatus(data.id)
      
      return data
    } catch (error) {
      set({ 
        isUploading: false,
        uploadProgress: 0,
        error: error.message
      })
      throw error
    }
  },

  pollAnalysisStatus: async (analysisId) => {
    const token = useAuthStore.getState().token
    if (!token) return

    const poll = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/meetings/status/${analysisId}`, {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        })

        if (!response.ok) {
          throw new Error('Failed to check status')
        }

        const data = await response.json()
        
        // Update current meeting with latest status
        set({ currentMeeting: data })

        if (data.status === 'completed') {
          // Fetch full results
          await get().fetchMeetingResults(analysisId)
        } else if (data.status === 'failed') {
          set({ error: 'Analysis failed. Please try again.' })
        } else if (data.status === 'processing' || data.status === 'pending') {
          // Continue polling
          setTimeout(poll, 2000) // Poll every 2 seconds
        }
      } catch (error) {
        console.error('Polling error:', error)
        set({ error: 'Failed to check analysis status' })
      }
    }

    poll()
  },

  fetchMeetingResults: async (analysisId) => {
    const token = useAuthStore.getState().token
    if (!token) return

    try {
      const response = await fetch(`http://localhost:8000/api/meetings/results/${analysisId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error('Failed to fetch results')
      }

      const data = await response.json()
      set({ currentMeeting: data })
      
      return data
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  fetchMeetings: async (page = 1, pageSize = 10) => {
    const token = useAuthStore.getState().token
    if (!token) return

    set({ isLoading: true, error: null })

    try {
      const response = await fetch(
        `http://localhost:8000/api/meetings/?page=${page}&page_size=${pageSize}`, 
        {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        }
      )

      if (!response.ok) {
        throw new Error('Failed to fetch meetings')
      }

      const data = await response.json()
      set({ 
        meetings: data.analyses,
        isLoading: false,
        error: null
      })
      
      return data
    } catch (error) {
      set({ 
        isLoading: false,
        error: error.message
      })
      throw error
    }
  },

  deleteMeeting: async (analysisId) => {
    const token = useAuthStore.getState().token
    if (!token) return

    try {
      const response = await fetch(`http://localhost:8000/api/meetings/${analysisId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error('Failed to delete meeting')
      }

      // Remove from local state
      const { meetings } = get()
      set({ 
        meetings: meetings.filter(meeting => meeting.id !== analysisId),
        currentMeeting: get().currentMeeting?.id === analysisId ? null : get().currentMeeting
      })
      
      return true
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  clearError: () => set({ error: null }),
  
  clearCurrentMeeting: () => set({ currentMeeting: null }),
}))

export default useMeetingStore
