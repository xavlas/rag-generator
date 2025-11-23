import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { documentService, queryService } from '../services/api'

export const useRAGStore = defineStore('rag', () => {
  const documents = ref([])
  const stats = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  const documentCount = computed(() => documents.value.length)

  async function loadDocuments() {
    isLoading.value = true
    try {
      const response = await documentService.listDocuments()
      documents.value = response.data.documents
      error.value = null
    } catch (err) {
      error.value = err.response?.data?.detail || 'Error loading documents'
    } finally {
      isLoading.value = false
    }
  }

  async function uploadDocument(file) {
    isLoading.value = true
    try {
      const response = await documentService.uploadDocument(file)
      await loadDocuments()
      await loadStats()
      error.value = null
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Error uploading document'
      throw error.value
    } finally {
      isLoading.value = false
    }
  }

  async function deleteDocument(docId) {
    isLoading.value = true
    try {
      await documentService.deleteDocument(docId)
      await loadDocuments()
      await loadStats()
      error.value = null
    } catch (err) {
      error.value = err.response?.data?.detail || 'Error deleting document'
      throw error.value
    } finally {
      isLoading.value = false
    }
  }

  async function loadStats() {
    try {
      const response = await documentService.getStats()
      stats.value = response.data
      error.value = null
    } catch (err) {
      error.value = err.response?.data?.detail || 'Error loading stats'
    }
  }

  async function queryRAG(query, topK = 3) {
    isLoading.value = true
    try {
      const response = await queryService.query(query, topK)
      error.value = null
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Error querying RAG'
      throw error.value
    } finally {
      isLoading.value = false
    }
  }

  return {
    documents,
    stats,
    isLoading,
    error,
    documentCount,
    loadDocuments,
    uploadDocument,
    deleteDocument,
    loadStats,
    queryRAG
  }
})
