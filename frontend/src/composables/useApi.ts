import { ref } from 'vue'
import api from '../api/client'

export function useApi<T>(url: string) {
  const data = ref<T | null>(null) as { value: T | null }
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetch(params?: Record<string, unknown>) {
    loading.value = true
    error.value = null
    try {
      const res = await api.get(url, { params })
      data.value = res.data
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } }; message?: string }
      error.value = err.response?.data?.detail || err.message || 'Unknown error'
    } finally {
      loading.value = false
    }
  }

  return { data, loading, error, fetch }
}
