<template>
  <div style="display: flex; flex-direction: column; height: 100%;">
    <!-- Header with toggle -->
    <div style="padding: 1rem; border-bottom: 1px solid #e5e7eb; display: flex; justify-content: space-between; align-items: center; background-color: #f9fafb;">
      <h2 style="font-size: 1.125rem; font-weight: 600; color: #111827;">⚙️ Settings</h2>
      <button 
        @click="$emit('toggle')"
        style="
          padding: 0.5rem 0.75rem;
          background-color: #ef4444;
          color: white;
          border: none;
          border-radius: 6px;
          cursor: pointer;
          font-size: 0.875rem;
          font-weight: 500;
          display: flex;
          align-items: center;
          gap: 0.25rem;
        "
        @mouseover="$event.target.style.backgroundColor='#dc2626'"
        @mouseout="$event.target.style.backgroundColor='#ef4444'"
        title="Fermer les paramètres"
      >
        ✕
      </button>
    </div>

    <!-- Tabs -->
    <div style="display: flex; border-bottom: 1px solid #e5e7eb; background-color: #f9fafb;">
      <button
        @click="activeTab = 'settings'"
        :style="{
          flex: 1,
          padding: '0.75rem',
          border: 'none',
          backgroundColor: activeTab === 'settings' ? 'white' : 'transparent',
          borderBottom: activeTab === 'settings' ? '2px solid #3b82f6' : '2px solid transparent',
          color: activeTab === 'settings' ? '#3b82f6' : '#6b7280',
          fontWeight: activeTab === 'settings' ? '600' : 'normal',
          cursor: 'pointer',
          fontSize: '0.875rem'
        }"
      >
        ⚙️ Config
      </button>
      <button
        @click="activeTab = 'help'"
        :style="{
          flex: 1,
          padding: '0.75rem',
          border: 'none',
          backgroundColor: activeTab === 'help' ? 'white' : 'transparent',
          borderBottom: activeTab === 'help' ? '2px solid #3b82f6' : '2px solid transparent',
          color: activeTab === 'help' ? '#3b82f6' : '#6b7280',
          fontWeight: activeTab === 'help' ? '600' : 'normal',
          cursor: 'pointer',
          fontSize: '0.875rem'
        }"
      >
        📖 Help
      </button>
    </div>

    <!-- Content -->
    <div style="flex: 1; overflow-y: auto; padding: 1rem;">
      <!-- Settings Tab -->
      <div v-if="activeTab === 'settings'" style="display: flex; flex-direction: column; gap: 1.5rem;">
        <div style="background-color: #fef3c7; padding: 0.75rem; border-radius: 6px; border: 1px solid #fbbf24;">
          <p style="font-size: 0.75rem; color: #92400e; margin-bottom: 0.5rem;">⚠️ Warning</p>
          <p style="font-size: 0.75rem; color: #78350f;">Changing these settings requires reloading all documents!</p>
        </div>

        <!-- Chunk Size -->
        <div>
          <label style="display: block; font-weight: 600; color: #374151; margin-bottom: 0.5rem; font-size: 0.875rem;">
            Chunk Size
          </label>
          <input
            v-model.number="chunkSize"
            type="number"
            min="100"
            max="5000"
            step="100"
            style="width: 100%; padding: 0.5rem; border: 1px solid #d1d5db; border-radius: 6px; font-size: 0.875rem;"
          />
          <p style="font-size: 0.75rem; color: #6b7280; margin-top: 0.25rem;">
            Current: {{ chunkSize }} characters
          </p>
          <div style="margin-top: 0.5rem; font-size: 0.75rem; color: #6b7280;">
            <p style="margin-bottom: 0.25rem;"><strong>Recommended values:</strong></p>
            <ul style="margin-left: 1rem; list-style: disc;">
              <li>500-800: Short documents, FAQ</li>
              <li>1000-1500: General use (balanced)</li>
              <li>2000-3000: Technical documents</li>
            </ul>
          </div>
        </div>

        <!-- Chunk Overlap -->
        <div>
          <label style="display: block; font-weight: 600; color: #374151; margin-bottom: 0.5rem; font-size: 0.875rem;">
            Chunk Overlap
          </label>
          <input
            v-model.number="chunkOverlap"
            type="number"
            min="0"
            :max="Math.floor(chunkSize * 0.5)"
            step="50"
            style="width: 100%; padding: 0.5rem; border: 1px solid #d1d5db; border-radius: 6px; font-size: 0.875rem;"
          />
          <p style="font-size: 0.75rem; color: #6b7280; margin-top: 0.25rem;">
            Current: {{ chunkOverlap }} characters ({{ ((chunkOverlap / chunkSize) * 100).toFixed(0) }}% of chunk size)
          </p>
          <div style="margin-top: 0.5rem; font-size: 0.75rem; color: #6b7280;">
            <p style="margin-bottom: 0.25rem;"><strong>Recommended:</strong></p>
            <ul style="margin-left: 1rem; list-style: disc;">
              <li>10-20% of chunk size</li>
              <li>Min: 50 characters</li>
              <li>Max: 50% of chunk size</li>
            </ul>
          </div>
        </div>

        <!-- Apply Button -->
        <button
          @click="applySettings"
          :disabled="!hasChanges"
          :style="{
            width: '100%',
            padding: '0.75rem',
            backgroundColor: hasChanges ? '#3b82f6' : '#d1d5db',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            fontWeight: 600,
            cursor: hasChanges ? 'pointer' : 'not-allowed',
            fontSize: '0.875rem'
          }"
          @mouseover="hasChanges ? $event.target.style.backgroundColor='#2563eb' : null"
          @mouseout="hasChanges ? $event.target.style.backgroundColor='#3b82f6' : null"
        >
          {{ hasChanges ? '💾 Apply Settings' : '✓ No Changes' }}
        </button>

        <div v-if="saveMessage" :style="{
          padding: '0.5rem',
          borderRadius: '4px',
          fontSize: '0.75rem',
          backgroundColor: saveMessageType === 'success' ? '#d1fae5' : '#fee2e2',
          color: saveMessageType === 'success' ? '#065f46' : '#991b1b'
        }">
          {{ saveMessage }}
        </div>

        <!-- Reload Documents Section -->
        <div style="
          margin-top: 1.5rem;
          padding: 1rem;
          background-color: #dbeafe;
          border-radius: 6px;
          border: 1px solid #3b82f6;
        ">
          <h3 style="margin: 0 0 0.5rem 0; font-size: 0.875rem; color: #1e40af; font-weight: 600;">
            🔄 Reload All Documents
          </h3>
          <p style="margin: 0 0 0.75rem 0; font-size: 0.75rem; color: #1e3a8a; line-height: 1.5;">
            Supprime et recharge automatiquement tous les documents avec les nouveaux paramètres de chunk.
          </p>
          <button 
            @click="reloadAllDocuments"
            :disabled="isReloading"
            style="
              width: 100%;
              padding: 0.75rem;
              background-color: #3b82f6;
              color: white;
              border: none;
              border-radius: 6px;
              cursor: pointer;
              font-weight: 600;
              font-size: 0.875rem;
              transition: background-color 0.2s;
            "
            :style="isReloading ? { opacity: '0.5', cursor: 'not-allowed' } : {}"
            @mouseover="e => !isReloading ? e.target.style.backgroundColor = '#2563eb' : null"
            @mouseout="e => !isReloading ? e.target.style.backgroundColor = '#3b82f6' : null"
          >
            {{ isReloading ? '⏳ Rechargement en cours...' : '🔄 Reload All Documents' }}
          </button>
        </div>

        <!-- Clear Documents Section -->
        <div style="
          margin-top: 1rem;
          padding: 1rem;
          background-color: #fef3c7;
          border-radius: 6px;
          border: 1px solid #f59e0b;
        ">
          <h3 style="margin: 0 0 0.5rem 0; font-size: 0.875rem; color: #92400e; font-weight: 600;">
            ⚠️ Clear All Documents
          </h3>
          <p style="margin: 0 0 0.75rem 0; font-size: 0.75rem; color: #78350f; line-height: 1.5;">
            Supprime tous les documents de façon permanente (nécessite re-téléchargement manuel).
          </p>
          <button 
            @click="clearAllDocuments"
            style="
              width: 100%;
              padding: 0.75rem;
              background-color: #dc2626;
              color: white;
              border: none;
              border-radius: 6px;
              cursor: pointer;
              font-weight: 600;
              font-size: 0.875rem;
              transition: background-color 0.2s;
            "
            @mouseover="e => e.target.style.backgroundColor = '#b91c1c'"
            @mouseout="e => e.target.style.backgroundColor = '#dc2626'"
          >
            🗑️ Clear All Documents
          </button>
        </div>
      </div>

      <!-- Help Tab -->
      <div v-if="activeTab === 'help'" style="font-size: 0.875rem; color: #374151; line-height: 1.6;">
        <h3 style="font-weight: 600; color: #111827; margin-bottom: 1rem; font-size: 1rem;">📚 Understanding RAG Configuration</h3>
        
        <!-- Chunk Size -->
        <div style="margin-bottom: 1.5rem; padding: 1rem; background-color: #f0f9ff; border-left: 3px solid #3b82f6; border-radius: 4px;">
          <h4 style="font-weight: 600; color: #1e40af; margin-bottom: 0.5rem;">🔹 Chunk Size</h4>
          <p style="margin-bottom: 0.5rem;"><strong>What is it?</strong></p>
          <p style="margin-bottom: 0.75rem;">The maximum number of characters in each text segment stored in the database.</p>
          
          <p style="margin-bottom: 0.5rem;"><strong>Impact:</strong></p>
          <ul style="margin-left: 1rem; list-style: disc; margin-bottom: 0.75rem;">
            <li style="margin-bottom: 0.25rem;"><strong>Smaller (500-800):</strong>
              <ul style="margin-left: 1rem; margin-top: 0.25rem;">
                <li>✅ More precise search results</li>
                <li>✅ Better for FAQ and short answers</li>
                <li>❌ Risk of losing context</li>
                <li>❌ More chunks = more storage</li>
              </ul>
            </li>
            <li style="margin-bottom: 0.25rem;"><strong>Larger (2000-3000):</strong>
              <ul style="margin-left: 1rem; margin-top: 0.25rem;">
                <li>✅ More complete context</li>
                <li>✅ Better for complex documents</li>
                <li>❌ Less precise matches</li>
                <li>❌ More irrelevant information</li>
              </ul>
            </li>
          </ul>
        </div>

        <!-- Chunk Overlap -->
        <div style="margin-bottom: 1.5rem; padding: 1rem; background-color: #f0fdf4; border-left: 3px solid #10b981; border-radius: 4px;">
          <h4 style="font-weight: 600; color: #047857; margin-bottom: 0.5rem;">🔹 Chunk Overlap</h4>
          <p style="margin-bottom: 0.5rem;"><strong>What is it?</strong></p>
          <p style="margin-bottom: 0.75rem;">The number of characters shared between consecutive chunks to maintain continuity.</p>
          
          <p style="margin-bottom: 0.5rem;"><strong>Why use it?</strong></p>
          <p style="margin-bottom: 0.75rem;">Prevents important information from being cut between two chunks.</p>
          
          <p style="margin-bottom: 0.5rem;"><strong>Impact:</strong></p>
          <ul style="margin-left: 1rem; list-style: disc; margin-bottom: 0.75rem;">
            <li style="margin-bottom: 0.25rem;"><strong>Low overlap (0-50):</strong>
              <ul style="margin-left: 1rem; margin-top: 0.25rem;">
                <li>✅ Less redundancy</li>
                <li>✅ Smaller database</li>
                <li>❌ Risk of losing context at boundaries</li>
              </ul>
            </li>
            <li style="margin-bottom: 0.25rem;"><strong>High overlap (300-500):</strong>
              <ul style="margin-left: 1rem; margin-top: 0.25rem;">
                <li>✅ Better continuity</li>
                <li>✅ Less information loss</li>
                <li>❌ More redundancy</li>
                <li>❌ Larger database</li>
              </ul>
            </li>
          </ul>
        </div>

        <!-- Best Practices -->
        <div style="padding: 1rem; background-color: #fef3c7; border-left: 3px solid #f59e0b; border-radius: 4px;">
          <h4 style="font-weight: 600; color: #92400e; margin-bottom: 0.5rem;">💡 Best Practices</h4>
          <ul style="margin-left: 1rem; list-style: disc;">
            <li style="margin-bottom: 0.25rem;">Start with default values (1000/200)</li>
            <li style="margin-bottom: 0.25rem;">Overlap should be 10-20% of chunk size</li>
            <li style="margin-bottom: 0.25rem;">Test with sample queries after changes</li>
            <li style="margin-bottom: 0.25rem;">Larger chunks for technical docs</li>
            <li style="margin-bottom: 0.25rem;">Smaller chunks for Q&A systems</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const activeTab = ref('settings')
const chunkSize = ref(1000)
const chunkOverlap = ref(200)
const initialChunkSize = ref(1000)
const initialChunkOverlap = ref(200)
const saveMessage = ref('')
const saveMessageType = ref('success')
const isReloading = ref(false)

const hasChanges = computed(() => {
  return chunkSize.value !== initialChunkSize.value || 
         chunkOverlap.value !== initialChunkOverlap.value
})

onMounted(async () => {
  // Load current settings from backend
  try {
    const response = await axios.get('http://localhost:8000/api/config')
    chunkSize.value = response.data.chunk_size || 1000
    chunkOverlap.value = response.data.chunk_overlap || 200
    initialChunkSize.value = chunkSize.value
    initialChunkOverlap.value = chunkOverlap.value
  } catch (error) {
    console.error('Failed to load config:', error)
  }
})

const applySettings = async () => {
  try {
    await axios.post('http://localhost:8000/api/config', {
      chunk_size: chunkSize.value,
      chunk_overlap: chunkOverlap.value
    })
    
    initialChunkSize.value = chunkSize.value
    initialChunkOverlap.value = chunkOverlap.value
    
    saveMessage.value = '✓ Settings saved! Restart required for new documents.'
    saveMessageType.value = 'success'
    
    setTimeout(() => {
      saveMessage.value = ''
    }, 5000)
  } catch (error) {
    saveMessage.value = '✗ Failed to save settings'
    saveMessageType.value = 'error'
    console.error('Failed to save config:', error)
  }
}

const reloadAllDocuments = async () => {
  if (!confirm('🔄 Recharger tous les documents avec les nouveaux paramètres?\n\nCela supprimera et rechargera automatiquement tous vos documents.')) {
    return
  }
  
  try {
    isReloading.value = true
    saveMessage.value = ''
    
    const response = await axios.post('http://localhost:8000/api/documents/reload')
    
    saveMessage.value = `✓ ${response.data.documents_reloaded} documents rechargés avec succès!`
    saveMessageType.value = 'success'
    
    // Refresh the page to update document list
    setTimeout(() => {
      window.location.reload()
    }, 2000)
  } catch (error) {
    saveMessage.value = '✗ Erreur lors du rechargement: ' + (error.response?.data?.detail || error.message)
    saveMessageType.value = 'error'
    console.error('Failed to reload documents:', error)
  } finally {
    isReloading.value = false
  }
}

const clearAllDocuments = async () => {
  if (!confirm('⚠️ Êtes-vous sûr de vouloir supprimer TOUS les documents?\n\nCette action supprimera également les fichiers uploadés. Vous devrez re-télécharger vos documents après.')) {
    return
  }
  
  try {
    await axios.delete('http://localhost:8000/api/documents')
    
    saveMessage.value = '✓ All documents cleared! You can now upload documents with new settings.'
    saveMessageType.value = 'success'
    
    // Refresh the page to update document list
    setTimeout(() => {
      window.location.reload()
    }, 2000)
  } catch (error) {
    saveMessage.value = '✗ Failed to clear documents'
    saveMessageType.value = 'error'
    console.error('Failed to clear documents:', error)
  }
}
</script>
