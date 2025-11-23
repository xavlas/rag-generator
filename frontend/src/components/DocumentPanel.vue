<template>
  <div style="display: flex; flex-direction: column; height: 100%;">
    <!-- Upload Section -->
    <div style="padding: 1rem; border-bottom: 1px solid #e5e7eb;">
      <h2 style="font-size: 1rem; font-weight: 600; color: #111827; margin-bottom: 0.75rem;">📤 Upload</h2>
      
      <div 
        @click="$refs.fileInput.click()"
        @dragover.prevent="isDragging = true"
        @dragleave="isDragging = false"
        @drop.prevent="handleDrop"
        :style="{
          border: isDragging ? '2px dashed #3b82f6' : '2px dashed #d1d5db',
          borderRadius: '8px',
          padding: '1rem',
          textAlign: 'center',
          cursor: 'pointer',
          backgroundColor: isDragging ? '#eff6ff' : 'transparent',
          transition: 'all 0.2s'
        }">
        <input
          type="file"
          ref="fileInput"
          accept=".pdf,.txt"
          multiple
          @change="handleFileSelect"
          style="display: none;"
        />
        
        <div v-if="!isUploading" style="display: flex; flex-direction: column; align-items: center; gap: 0.5rem;">
          <span style="font-size: 1.5rem;">📁</span>
          <span style="font-size: 0.875rem; color: #6b7280;">Click or drag files</span>
          <span style="font-size: 0.75rem; color: #9ca3af;">PDF or TXT</span>
        </div>

        <div v-else style="display: flex; flex-direction: column; align-items: center; gap: 0.5rem;">
          <div style="width: 24px; height: 24px; border: 2px solid #3b82f6; border-top-color: transparent; border-radius: 50%; animation: spin 1s linear infinite;"></div>
          <span style="font-size: 0.875rem; color: #6b7280;">Uploading...</span>
        </div>
      </div>

      <div v-if="uploadMessage" :style="{
        marginTop: '0.5rem',
        padding: '0.5rem',
        borderRadius: '4px',
        fontSize: '0.875rem',
        backgroundColor: uploadMessageType === 'success' ? '#d1fae5' : '#fee2e2',
        color: uploadMessageType === 'success' ? '#065f46' : '#991b1b'
      }">
        {{ uploadMessage }}
      </div>
    </div>

    <!-- Documents List Section -->
    <div style="padding: 1rem; flex: 1; overflow-y: auto;">
      <h2 style="font-size: 1rem; font-weight: 600; color: #111827; margin-bottom: 0.75rem;">📄 Documents ({{ ragStore.documentCount }})</h2>
      
      <div v-if="ragStore.isLoading" style="text-align: center; color: #6b7280; padding: 2rem 0;">
        <div style="width: 32px; height: 32px; border: 2px solid #9ca3af; border-top-color: transparent; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto;"></div>
        <p style="margin-top: 0.5rem; font-size: 0.875rem;">Loading...</p>
      </div>

      <div v-else-if="ragStore.documents.length === 0" style="text-align: center; color: #6b7280; padding: 2rem 0;">
        <p style="font-size: 0.875rem;">No documents yet</p>
        <p style="font-size: 0.75rem; margin-top: 0.25rem;">Upload documents to start</p>
      </div>

      <div v-else style="display: flex; flex-direction: column; gap: 0.5rem;">
        <div v-for="doc in ragStore.documents" :key="doc.doc_id" 
             :style="{
               padding: '0.75rem',
               backgroundColor: '#f9fafb',
               borderRadius: '8px',
               border: '1px solid #e5e7eb'
             }">
          <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.5rem; margin-bottom: 0.5rem;">
            <p style="font-weight: 500; color: #111827; font-size: 0.875rem; flex: 1; word-break: break-word;">{{ doc.filename }}</p>
            <button
              @click="deleteDoc(doc.doc_id)"
              style="padding: 0.25rem 0.5rem; background-color: #ef4444; color: white; border-radius: 4px; font-size: 0.75rem; border: none; cursor: pointer; white-space: nowrap;"
              @mouseover="$event.target.style.backgroundColor='#dc2626'"
              @mouseout="$event.target.style.backgroundColor='#ef4444'"
              title="Delete document"
            >
              ✕ Delete
            </button>
          </div>
          <p style="font-size: 0.75rem; color: #6b7280;">📦 {{ doc.chunk_count }} chunks</p>
        </div>
      </div>
    </div>

    <!-- Stats Section -->
    <div style="padding: 0.75rem; border-top: 1px solid #e5e7eb; background-color: #eff6ff;">
      <div style="font-size: 0.875rem; color: #374151;">
        <p style="margin-bottom: 0.25rem;">
          <span style="font-weight: 600;">LLM:</span> {{ ragStore.stats?.llm_provider || 'Loading...' }}
        </p>
        <p style="margin-bottom: 0.25rem;">
          <span style="font-weight: 600;">Chunks:</span> {{ ragStore.stats?.total_chunks || '0' }}
        </p>
        <p>
          <span style="font-weight: 600;">DB Size:</span> {{ ragStore.stats?.database_size || '0 B' }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRAGStore } from '../stores/rag'

const ragStore = useRAGStore()
const fileInput = ref(null)
const isDragging = ref(false)
const isUploading = ref(false)
const uploadMessage = ref('')
const uploadMessageType = ref('success')

const handleFileSelect = async (event) => {
  const files = Array.from(event.target.files)
  await uploadFiles(files)
}

const handleDrop = async (event) => {
  isDragging.value = false
  const files = Array.from(event.dataTransfer.files).filter(f => f.type === 'application/pdf')
  
  if (files.length !== event.dataTransfer.files.length) {
    uploadMessage.value = 'Only PDF files are supported'
    uploadMessageType.value = 'error'
    return
  }
  
  await uploadFiles(files)
}

const uploadFiles = async (files) => {
  if (files.length === 0) return

  isUploading.value = true
  let successful = 0
  let failed = 0

  for (const file of files) {
    try {
      await ragStore.uploadDocument(file)
      successful++
    } catch (error) {
      failed++
    }
  }

  uploadMessage.value = `Uploaded ${successful} file${successful > 1 ? 's' : ''}${failed > 0 ? ` (${failed} failed)` : ''}`
  uploadMessageType.value = failed > 0 ? 'error' : 'success'
  isUploading.value = false

  setTimeout(() => {
    uploadMessage.value = ''
  }, 5000)
}

const deleteDoc = async (docId) => {
  if (confirm('Are you sure you want to delete this document?')) {
    try {
      await ragStore.deleteDocument(docId)
    } catch (error) {
      console.error('Error deleting document:', error)
    }
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric'
  })
}
</script>
