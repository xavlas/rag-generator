<template>
  <div style="display: flex; flex-direction: column; height: 100%;">
    <!-- Query Input Section - Top -->
    <div style="padding: 1rem; border-bottom: 1px solid #e5e7eb;">
      <h2 style="font-size: 1rem; font-weight: 600; color: #111827; margin-bottom: 0.75rem;">🔍 Ask Question</h2>
      
      <form @submit.prevent="submitQuery" style="display: flex; flex-direction: column; gap: 0.75rem;">
        <textarea
          v-model="queryText"
          placeholder="Ask a question about your documents..."
          style="width: 100%; padding: 0.75rem; border: 1px solid #d1d5db; border-radius: 8px; resize: none; font-size: 0.875rem; font-family: inherit;"
          rows="3"
        ></textarea>

        <div style="display: flex; gap: 0.75rem; align-items: flex-end;">
          <div style="flex: 1;">
            <label style="font-size: 0.875rem; color: #374151; font-weight: 500; display: block; margin-bottom: 0.25rem;">Results</label>
            <select v-model.number="topK" style="width: 100%; padding: 0.5rem 0.75rem; border: 1px solid #d1d5db; border-radius: 8px; font-size: 0.875rem; font-family: inherit;">
              <option value="1">1</option>
              <option value="3">3</option>
              <option value="5">5</option>
              <option value="10">10</option>
            </select>
          </div>
          <button
            type="submit"
            :disabled="!queryText.trim() || isQuerying || ragStore.documentCount === 0"
            :style="{
              padding: '0.5rem 1.5rem',
              backgroundColor: (!queryText.trim() || isQuerying || ragStore.documentCount === 0) ? '#d1d5db' : '#2563eb',
              color: 'white',
              fontWeight: 500,
              borderRadius: '8px',
              border: 'none',
              cursor: (!queryText.trim() || isQuerying || ragStore.documentCount === 0) ? 'not-allowed' : 'pointer',
              fontSize: '0.875rem',
              whiteSpace: 'nowrap'
            }"
            @mouseover="!queryText.trim() || isQuerying || ragStore.documentCount === 0 ? null : $event.target.style.backgroundColor='#1d4ed8'"
            @mouseout="!queryText.trim() || isQuerying || ragStore.documentCount === 0 ? null : $event.target.style.backgroundColor='#2563eb'"
          >
            <span v-if="isQuerying">Searching...</span>
            <span v-else>🔍 Ask</span>
          </button>
        </div>

        <p v-if="ragStore.documentCount === 0" style="font-size: 0.875rem; color: #d97706; background-color: #fef3c7; padding: 0.5rem; border-radius: 4px;">
          ⚠️ Upload documents first
        </p>
      </form>
    </div>

    <!-- Results Section - Scrollable -->
    <div style="flex: 1; overflow-y: auto; padding: 1rem;">
      <div v-if="!lastQuery && ragStore.documentCount > 0" style="display: flex; align-items: center; justify-content: center; height: 100%; text-align: center;">
        <div>
          <p style="font-size: 3rem; margin-bottom: 1rem;">💬</p>
          <p style="color: #6b7280;">Ask a question to get started</p>
          <p style="font-size: 0.875rem; color: #9ca3af; margin-top: 0.5rem;">Your answers will appear here</p>
        </div>
      </div>

      <div v-else-if="isQuerying" style="display: flex; align-items: center; justify-content: center; height: 100%;">
        <div style="text-align: center;">
          <div style="width: 48px; height: 48px; border: 3px solid #3b82f6; border-top-color: transparent; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto;"></div>
          <p style="margin-top: 1rem; color: #6b7280;">Searching...</p>
        </div>
      </div>

      <div v-else-if="queryResult" style="display: flex; flex-direction: column; gap: 1rem;">
        <!-- Answer -->
        <div style="background-color: #eff6ff; padding: 1rem; border-radius: 8px; border: 1px solid #bfdbfe;">
          <h3 style="font-weight: 600; color: #111827; margin-bottom: 0.5rem; font-size: 0.875rem;">💡 Answer</h3>
          <p style="font-size: 0.875rem; color: #1f2937; white-space: pre-wrap; line-height: 1.5;">{{ queryResult.answer }}</p>
        </div>

        <!-- Sources -->
        <div v-if="queryResult.sources.length > 0">
          <h3 style="font-weight: 600; color: #111827; margin-bottom: 0.75rem; font-size: 0.875rem;">📎 Sources ({{ queryResult.sources.length }})</h3>
          <div style="display: flex; flex-direction: column; gap: 0.75rem;">
            <div v-for="(source, i) in queryResult.sources" :key="i" 
                 style="padding: 0.75rem; background-color: #f9fafb; border-radius: 8px; border: 1px solid #e5e7eb;">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.5rem; margin-bottom: 0.5rem;">
                <span style="font-weight: 500; color: #111827; font-size: 0.875rem; word-break: break-word; flex: 1;">{{ source.filename }}</span>
                <span style="background-color: #dbeafe; color: #1e40af; padding: 0.25rem 0.5rem; border-radius: 9999px; font-size: 0.75rem; font-weight: 600; white-space: nowrap;">
                  {{ (source.relevance * 100).toFixed(0) }}%
                </span>
              </div>
              <p style="color: #374151; font-size: 0.875rem; line-height: 1.5;">{{ source.excerpt }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-if="queryError" style="padding: 1rem; background-color: #fee2e2; border: 1px solid #fecaca; color: #991b1b; border-radius: 8px;">
        <p style="font-weight: 600; margin-bottom: 0.25rem;">❌ Error</p>
        <p style="font-size: 0.875rem;">{{ queryError }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRAGStore } from '../stores/rag'

const ragStore = useRAGStore()
const queryText = ref('')
const topK = ref(3)
const isQuerying = ref(false)
const lastQuery = ref(null)
const queryResult = ref(null)
const queryError = ref(null)

const submitQuery = async () => {
  if (!queryText.value.trim() || ragStore.documentCount === 0) return

  isQuerying.value = true
  queryError.value = null
  lastQuery.value = queryText.value

  try {
    const result = await ragStore.queryRAG(queryText.value, topK.value)
    queryResult.value = result
  } catch (error) {
    queryError.value = error || 'Error querying the knowledge base'
  } finally {
    isQuerying.value = false
  }
}
</script>
