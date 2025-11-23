import axios from 'axios'

const API_BASE = '/api'

const client = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const documentService = {
  async uploadDocument(file) {
    const formData = new FormData()
    formData.append('file', file)
    
    return client.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  async listDocuments() {
    return client.get('/documents/list')
  },

  async deleteDocument(docId) {
    return client.delete(`/documents/${docId}`)
  },

  async getStats() {
    return client.get('/stats')
  }
}

export const queryService = {
  async query(text, topK = 3) {
    return client.post('/query', {
      query: text,
      top_k: topK
    })
  }
}

export default client
