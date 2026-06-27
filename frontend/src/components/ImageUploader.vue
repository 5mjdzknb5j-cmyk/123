<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import client from '@/api/client'

const props = defineProps<{
  modelValue?: string
  placeholder?: string
}>()
const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const uploading = ref(false)
const dragOver = ref(false)

async function handleFile(file: File) {
  if (!file.type.startsWith('image/')) return
  if (file.size > 5 * 1024 * 1024) {
    ElMessage.warning('图片不能超过 5MB')
    return
  }
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('file', file)
    const { data } = await client.post('/api/upload', fd)
    if (data.ok) {
      emit('update:modelValue', data.data.url)
    } else {
      ElMessage.error(data.msg || '图片上传失败')
    }
  } catch (error) {
    ElMessage.error('图片上传失败，请稍后再试')
  } finally {
    uploading.value = false
  }
}

function onDrop(e: DragEvent) {
  dragOver.value = false
  const file = e.dataTransfer?.files[0]
  if (file) handleFile(file)
}

function onFileChange(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) handleFile(file)
}

function remove() {
  emit('update:modelValue', '')
}
</script>

<template>
  <div class="uploader">
    <div v-if="modelValue" class="preview">
      <img :src="modelValue" alt="uploaded" />
      <button class="remove-btn" @click="remove" title="移除">&times;</button>
    </div>
    <div
      v-else
      class="drop-zone"
      :class="{ dragover: dragOver, uploading }"
      @dragover.prevent="dragOver = true"
      @dragleave="dragOver = false"
      @drop.prevent="onDrop"
      @click="($refs.fileInput as HTMLInputElement).click()"
    >
      <input ref="fileInput" type="file" accept="image/*" hidden @change="onFileChange" />
      <div v-if="uploading" class="upload-hint">上传中...</div>
      <div v-else class="upload-hint">
        <i class="fas fa-cloud-upload-alt" style="font-size: 24px; margin-bottom: 6px;" />
        <span>{{ placeholder || '上传门口照片 / 地址截图' }}</span>
        <span class="upload-helper">支持拍照或从相册选择</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.uploader { width: 100%; }
.drop-zone {
  border: 2px dashed var(--gray-300); border-radius: var(--radius-md);
  padding: 24px; text-align: center; cursor: pointer;
  transition: border-color var(--motion-fast), background var(--motion-fast);
  background: var(--gray-50);
}
.drop-zone:hover, .drop-zone.dragover { border-color: var(--primary); background: rgba(0, 0, 0, 0.04); }
.drop-zone.uploading { opacity: 0.6; pointer-events: none; }
.upload-hint { display: flex; flex-direction: column; align-items: center; gap: 4px; color: var(--gray-400); font-size: 13px; }
.upload-helper { font-size: 12px; color: var(--gray-400); opacity: 0.85; }
.preview { position: relative; display: inline-block; }
.preview img { max-width: 200px; max-height: 160px; border-radius: var(--radius-md); object-fit: cover; }
.remove-btn {
  position: absolute; top: -8px; right: -8px; width: 24px; height: 24px;
  border-radius: 50%; background: #dc2626; color: #fff; border: 2px solid #fff;
  font-size: 14px; line-height: 1; cursor: pointer; display: flex;
  align-items: center; justify-content: center;
}
</style>
