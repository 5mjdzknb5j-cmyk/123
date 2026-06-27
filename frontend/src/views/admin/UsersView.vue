<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'
import AddressSearch, { type AddressFields } from '@/components/AddressSearch.vue'
import ImageUploader from '@/components/ImageUploader.vue'

const users = ref<any[]>([])
const loading = ref(true)
const addressDialog = ref(false)
const selectedUser = ref<any>(null)
const addresses = ref<any[]>([])
const addressLoading = ref(false)
const addressFields = ref<AddressFields>({
  address: '',
  street_address: '',
  unit_number: '',
  suburb: '',
  postcode: '',
  state: 'NSW',
  country: 'Australia',
})
const addressForm = ref({
  label: '家',
  contact_name: '',
  contact_phone: '',
  contact_wechat: '',
  delivery_note: '',
  placement_image: '',
  is_default: false,
})
const addressErrors = ref<Record<string, string>>({})

const addressLabelOptions = [
  { label: '家', icon: 'fas fa-house' },
  { label: '公司', icon: 'fas fa-briefcase' },
  { label: '学校/宿舍', icon: 'fas fa-graduation-cap' },
  { label: '其他', icon: 'fas fa-location-dot' },
] as const

const notePresets = ['放门口', '放门口左侧', '不要按门铃', '到门口请发微信'] as const

function deliveryPhone(row: any) {
  const phone = String(row?.phone || '')
  return phone.startsWith('email_') ? '' : phone
}

function normalizePhoneForCheck(raw: string) {
  return raw.replace(/[\s-]/g, '')
}

function isValidContactPhone(raw: string) {
  return /^(\+?61|0)?4\d{8}$|^1[3-9]\d{9}$|^\+?861[3-9]\d{9}$/.test(normalizePhoneForCheck(raw))
}

async function fetch() {
  loading.value = true
  const res = await adminApi.getUsers()
  if (res.ok) users.value = res.data
  loading.value = false
}

onMounted(fetch)

async function openAddresses(row: any) {
  selectedUser.value = row
  addressDialog.value = true
  addressErrors.value = {}
  addressFields.value = {
    address: '',
    street_address: '',
    unit_number: '',
    suburb: row.suburb || '',
    postcode: '',
    state: 'NSW',
    country: 'Australia',
  }
  addressForm.value = {
    label: '家',
    contact_name: row.name || '',
    contact_phone: deliveryPhone(row),
    contact_wechat: row.wechat || '',
    delivery_note: '',
    placement_image: '',
    is_default: false,
  }
  await fetchAddresses()
}

async function fetchAddresses() {
  if (!selectedUser.value) return
  addressLoading.value = true
  const res = await adminApi.getUserAddresses(selectedUser.value.id)
  if (res.ok) addresses.value = res.data
  addressLoading.value = false
}

async function saveAddress() {
  if (!selectedUser.value) return
  const err: Record<string, string> = {}
  if (!addressForm.value.contact_name.trim()) err.contact_name = '请填写姓名'
  if (!addressForm.value.contact_phone.trim()) err.contact_phone = '请填写联系电话'
  else if (!isValidContactPhone(addressForm.value.contact_phone)) err.contact_phone = '手机号格式不正确'
  if (!addressForm.value.contact_wechat.trim()) err.contact_wechat = '请填写微信'
  addressErrors.value = err
  if (Object.keys(err).length) {
    ElMessage.warning('请补全姓名、联系电话和微信')
    return
  }
  if (!addressFields.value.address.trim()) {
    ElMessage.warning('请先搜索或粘贴完整配送地址')
    return
  }
  if (!addressFields.value.suburb.trim()) {
    ElMessage.warning('地址里需要包含 suburb，方便配送员确认区域')
    return
  }
  if (!/^\d{4}$/.test(String(addressFields.value.postcode || '').trim())) {
    ElMessage.warning('地址里需要包含 4 位 postcode')
    return
  }
  const res = await adminApi.createUserAddress(selectedUser.value.id, {
    ...addressForm.value,
    ...addressFields.value,
    label: addressForm.value.label.trim() || '常用地址',
  })
  if (res.ok) {
    ElMessage.success('地址已新增')
    addressFields.value = {
      address: '',
      street_address: '',
      unit_number: '',
      suburb: selectedUser.value.suburb || '',
      postcode: '',
      state: 'NSW',
      country: 'Australia',
    }
    addressForm.value.label = '家'
    addressForm.value.contact_name = selectedUser.value.name || ''
    addressForm.value.contact_phone = deliveryPhone(selectedUser.value)
    addressForm.value.contact_wechat = selectedUser.value.wechat || ''
    addressForm.value.delivery_note = ''
    addressForm.value.placement_image = ''
    addressForm.value.is_default = false
    await fetchAddresses()
  } else {
    ElMessage.error(res.msg || '保存失败')
  }
}

async function setDefaultAddress(row: any) {
  if (!selectedUser.value) return
  const res = await adminApi.updateUserAddress(selectedUser.value.id, row.id, { is_default: true })
  if (res.ok) {
    ElMessage.success('已设为默认地址')
    fetchAddresses()
  }
}

async function deleteAddress(row: any) {
  if (!selectedUser.value) return
  await ElMessageBox.confirm('确认删除这个常用地址？', '删除地址', { type: 'warning' })
  const res = await adminApi.deleteUserAddress(selectedUser.value.id, row.id)
  if (res.ok) {
    ElMessage.success('已删除')
    fetchAddresses()
  }
}

function setAddressLabel(label: string) {
  addressForm.value.label = label
}

function iconForLabel(label?: string) {
  const normalized = label === '学校' ? '学校/宿舍' : label
  return addressLabelOptions.find((item) => item.label === normalized)?.icon || 'fas fa-location-dot'
}

function applyNotePreset(note: string) {
  addressForm.value.delivery_note = note
}

function clearAddressError(key: string) {
  delete addressErrors.value[key]
}
</script>

<template>
  <div>
    <div class="page-head">
      <h2>用户管理</h2>
      <p>这里可以给客户补充常用地址，前台下单会自动读取。</p>
    </div>
    <el-table :data="users" v-loading="loading" stripe size="small">
      <el-table-column prop="name" label="姓名" width="100" />
      <el-table-column prop="phone" label="手机" width="120" />
      <el-table-column prop="wechat" label="微信" width="120" />
      <el-table-column prop="suburb" label="区域" width="100" />
      <el-table-column prop="total_orders" label="订单数" width="80" />
      <el-table-column label="总消费" width="100"><template #default="{ row }">${{ row.total_spent }}</template></el-table-column>
      <el-table-column prop="address" label="地址" />
      <el-table-column label="操作" width="110" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="openAddresses(row)">常用地址</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog
      v-model="addressDialog"
      :title="selectedUser ? `${selectedUser.name} · 常用地址` : '常用地址'"
      width="760"
      :close-on-click-modal="false"
    >
      <div class="addr-manager">
        <div class="addr-manager-head">
          <div>
            <strong>已保存地址</strong>
            <span>和前台配送地址同一套数据，默认地址会自动带入下单。</span>
          </div>
          <b>{{ addresses.length }} 个</b>
        </div>

        <div v-if="addressLoading" class="addr-loading">加载地址中...</div>
        <div v-else-if="!addresses.length" class="addr-empty">暂无常用地址，可以在下方新增。</div>
        <div v-else class="addr-card-list">
          <div v-for="row in addresses" :key="row.id" class="addr-card" :class="{ default: row.is_default }">
            <button
              class="addr-default-check"
              type="button"
              :aria-label="row.is_default ? '默认地址' : '设为默认地址'"
              @click="!row.is_default && setDefaultAddress(row)"
            >
              <i class="fas fa-check"></i>
            </button>
            <div class="addr-card-main">
              <div class="addr-card-top">
                <span class="addr-label-pill">
                  <i :class="iconForLabel(row.label)"></i>
                  {{ row.label || '地址' }}
                </span>
                <span v-if="row.placement_image" class="photo-pill"><i class="fas fa-image"></i> 有照片</span>
              </div>
              <strong>{{ row.address }}</strong>
              <small>{{ [row.unit_number && `Unit ${row.unit_number}`, row.suburb, row.state, row.postcode].filter(Boolean).join(' · ') }}</small>
              <em>{{ [row.contact_name, row.contact_phone, row.contact_wechat && `微信：${row.contact_wechat}`].filter(Boolean).join(' · ') || '联系人跟随客户资料' }}</em>
              <p v-if="row.delivery_note">备注：{{ row.delivery_note }}</p>
            </div>
            <button class="addr-delete-btn" type="button" @click="deleteAddress(row)">
              删除
            </button>
          </div>
        </div>
      </div>

      <div class="addr-form">
        <h3>新增地址</h3>
        <div class="address-type-grid">
          <button
            v-for="item in addressLabelOptions"
            :key="item.label"
            type="button"
            class="address-type-btn"
            :class="{ active: addressForm.label === item.label }"
            @click="setAddressLabel(item.label)"
          >
            <i :class="item.icon"></i>
            <span>{{ item.label }}</span>
          </button>
        </div>
        <el-input v-model="addressForm.label" placeholder="也可以自定义名称，例如 健身房" />
        <div class="admin-contact-grid">
          <label>
            <el-input v-model="addressForm.contact_name" placeholder="姓名 *" @input="clearAddressError('contact_name')" />
            <span v-if="addressErrors.contact_name" class="field-error">{{ addressErrors.contact_name }}</span>
          </label>
          <label>
            <el-input v-model="addressForm.contact_phone" placeholder="联系电话 *" @input="clearAddressError('contact_phone')" />
            <span v-if="addressErrors.contact_phone" class="field-error">{{ addressErrors.contact_phone }}</span>
          </label>
          <label>
            <el-input v-model="addressForm.contact_wechat" placeholder="微信号或昵称 *" @input="clearAddressError('contact_wechat')" />
            <span v-if="addressErrors.contact_wechat" class="field-error">{{ addressErrors.contact_wechat }}</span>
          </label>
        </div>
        <AddressSearch v-model="addressFields" />
        <el-input v-model="addressForm.delivery_note" type="textarea" :rows="2" placeholder="默认配送备注，如放门口 / 不按门铃" />
        <div class="preset-chips">
          <button v-for="note in notePresets" :key="note" type="button" @click="applyNotePreset(note)">
            {{ note }}
          </button>
        </div>
        <ImageUploader v-model="addressForm.placement_image" placeholder="上传这个地址的门口/放置位置照片" />
        <button
          type="button"
          class="default-toggle"
          :class="{ active: addressForm.is_default }"
          @click="addressForm.is_default = !addressForm.is_default"
        >
          <span class="toggle-dot"><i class="fas fa-check"></i></span>
          <span>设为默认地址</span>
        </button>
      </div>
      <template #footer>
        <div class="dialog-actions">
          <button class="dialog-btn ghost" type="button" @click="addressDialog = false">关闭</button>
          <button class="dialog-btn primary" type="button" @click="saveAddress">新增地址</button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page-head {
  margin-bottom: 18px;
}

.page-head h2 {
  margin: 0 0 6px;
}

.page-head p {
  margin: 0;
  font-size: 13px;
  color: #64748b;
}

.addr-manager {
  display: grid;
  gap: 12px;
}

.addr-manager-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  border-radius: 16px;
  border: 1px solid rgba(226, 232, 240, 0.95);
  background: rgba(255,255,255,0.92);
}

.addr-manager-head strong {
  display: block;
  font-size: 16px;
  font-weight: 900;
  color: #111827;
}

.addr-manager-head span {
  display: block;
  margin-top: 3px;
  color: #64748b;
  font-size: 12px;
  font-weight: 700;
}

.addr-manager-head b {
  flex: 0 0 auto;
  min-height: 30px;
  padding: 6px 11px;
  border-radius: 999px;
  background: #eff6ff;
  color: #2563eb;
  font-size: 12px;
  font-weight: 900;
}

.addr-loading,
.addr-empty {
  padding: 24px;
  border-radius: 20px;
  border: 1px dashed #dbe3ef;
  background: #f8fafc;
  color: #64748b;
  text-align: center;
  font-size: 13px;
  font-weight: 800;
}

.addr-card-list {
  display: grid;
  gap: 10px;
}

.addr-card {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  padding: 14px;
  border: 1px solid rgba(228, 231, 238, 0.88);
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 1px 2px rgba(15,23,42,0.04);
}

.addr-card.default {
  border-color: rgba(37, 99, 235, 0.26);
  background: #f8fbff;
}

.addr-default-check {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 999px;
  border: 1px solid #dbe3ef;
  background: #f8fafc;
  color: transparent;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}

.addr-card.default .addr-default-check {
  background: #2563eb;
  border-color: #2563eb;
  color: #fff;
}

.addr-default-check:active {
  transform: scale(0.94);
}

.addr-card-main {
  min-width: 0;
  display: grid;
  gap: 4px;
}

.addr-card-top {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.addr-card-main strong {
  color: #111827;
  font-size: 14px;
  line-height: 1.4;
  font-weight: 900;
}

.addr-card-main small,
.addr-card-main em,
.addr-card-main p {
  margin: 0;
  color: #64748b;
  font-size: 12px;
  line-height: 1.45;
  font-style: normal;
  font-weight: 700;
}

.addr-card-main em {
  color: #334155;
}

.photo-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 8px;
  border-radius: 999px;
  background: #ecfdf5;
  color: #16845b;
  font-size: 12px;
  font-weight: 800;
}

.addr-delete-btn {
  border: 0;
  border-radius: 999px;
  padding: 8px 10px;
  background: #fef0f0;
  color: #f56c6c;
  font-size: 12px;
  font-weight: 900;
}

.addr-main {
  font-weight: 700;
  color: #111827;
}

.addr-sub {
  margin-top: 2px;
  font-size: 12px;
  color: #64748b;
}

.addr-contact {
  margin-top: 3px;
  font-size: 12px;
  color: #334155;
  font-weight: 650;
}

.addr-note {
  margin-top: 4px;
  font-size: 12px;
  color: #475569;
  font-weight: 650;
}

.addr-label-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 8px;
  border-radius: 999px;
  background: #eff6ff;
  color: #2563eb;
  font-size: 12px;
  font-weight: 800;
}

.muted {
  color: #94a3b8;
  font-size: 12px;
}

.addr-form {
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.addr-form h3 {
  margin: 0;
  font-size: 15px;
}

.address-type-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}

.address-type-btn {
  min-height: 64px;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  background: #fff;
  color: #64748b;
  display: grid;
  place-items: center;
  gap: 6px;
  padding: 9px 8px;
  font-size: 13px;
  font-weight: 800;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}

.address-type-btn.active {
  color: #2563eb;
  background: #eff6ff;
  border-color: rgba(37, 99, 235, 0.24);
}

.address-type-btn:active {
  transform: scale(0.98);
}

.admin-contact-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.admin-contact-grid label {
  display: grid;
  gap: 4px;
}

.field-error {
  color: #dc2626;
  font-size: 12px;
  font-weight: 700;
}

.preset-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: -4px;
}

.preset-chips button {
  padding: 7px 10px;
  border-radius: 999px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  color: #475569;
  font-size: 12px;
  font-weight: 800;
}

.default-toggle {
  width: 100%;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 11px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  background: #fff;
  color: #475569;
  font-size: 13px;
  font-weight: 800;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}

.default-toggle.active {
  background: #eff6ff;
  border-color: rgba(37, 99, 235, 0.24);
  color: #2563eb;
}

.default-toggle:active {
  transform: scale(0.985);
}

.toggle-dot {
  width: 22px;
  height: 22px;
  display: inline-grid;
  place-items: center;
  border-radius: 999px;
  background: #f1f5f9;
  color: transparent;
}

.default-toggle.active .toggle-dot {
  background: #2563eb;
  color: #fff;
}

.dialog-actions {
  display: grid;
  grid-template-columns: 1fr 1.2fr;
  gap: 10px;
  width: 100%;
}

.dialog-btn {
  border: 0;
  border-radius: 999px;
  padding: 12px 16px;
  font-size: 14px;
  font-weight: 900;
  transition: transform var(--motion-fast) var(--ease-out), background var(--motion-fast), box-shadow var(--motion-fast);
}

.dialog-btn.ghost {
  background: #f1f5f9;
  color: #475569;
}

.dialog-btn.primary {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 10px 22px rgba(37, 99, 235, 0.16);
}

.dialog-btn:active {
  transform: scale(0.98);
}

@media (max-width: 760px) {
  .admin-contact-grid,
  .dialog-actions {
    grid-template-columns: 1fr;
  }

  .addr-card {
    grid-template-columns: 34px minmax(0, 1fr);
  }

  .addr-delete-btn {
    grid-column: 1 / -1;
  }
}
</style>
