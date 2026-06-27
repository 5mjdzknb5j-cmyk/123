<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { userAuthApi } from '@/api/userAuth'
import { useContactActions } from '@/composables/useContactActions'
import { logoutConfirmOptions } from '@/utils/feedback'
import CapsuleNav from '@/components/CapsuleNav.vue'
import SiteFooter from '@/components/SiteFooter.vue'
import ImageUploader from '@/components/ImageUploader.vue'
import AddressSearch, { type AddressFields } from '@/components/AddressSearch.vue'

const userStore = useUserStore()
const router = useRouter()
const { showAppToast } = useContactActions()

const form = ref({
  name: '',
  email: '',
  wechat: '',
})
const phone = ref('')
const saving = ref(false)
const profileOpen = ref(false)
const displayPhone = computed(() => safeProfilePhone(phone.value) || '未绑定手机号')

const addresses = ref<any[]>([])
const showAddrForm = ref(false)
const editingAddrId = ref<number | null>(null)
const requiredAddrFields = ref<Record<string, string>>({})

const addrFields = ref<AddressFields>({
  suburb: '',
  address: '',
  street_address: '',
  unit_number: '',
  postcode: '',
  state: 'NSW',
  country: 'Australia',
})

const addrForm = ref({
  label: '',
  contact_name: '',
  contact_phone: '',
  contact_wechat: '',
  delivery_note: '',
  placement_image: '',
  is_default: false,
})

const addressLabelOptions = [
  { label: '家', icon: 'fas fa-house' },
  { label: '公司', icon: 'fas fa-briefcase' },
  { label: '学校/宿舍', icon: 'fas fa-graduation-cap' },
  { label: '其他', icon: 'fas fa-location-dot' },
] as const

const notePresets = ['放门口', '放门口左侧', '不要按门铃', '到门口请发微信'] as const

onMounted(async () => {
  await userStore.fetchProfile()
  if (userStore.userInfo) {
    phone.value = safeProfilePhone(userStore.userInfo.phone)
    form.value.name = userStore.userInfo.name || ''
    form.value.email = userStore.userInfo.email || ''
    form.value.wechat = (userStore.userInfo as any).wechat || ''
  }
  await fetchAddresses()
})

async function save() {
  saving.value = true
  try {
    const res = await userAuthApi.updateProfile(form.value)
    if (res.ok) {
      userStore.userInfo = res.data
      ElMessage.success('资料已保存')
    } else {
      ElMessage.error(res.msg || '保存失败')
    }
  } finally {
    saving.value = false
  }
}

async function fetchAddresses() {
  const res = await userAuthApi.getAddresses()
  if (res.ok) addresses.value = res.data
}

function safeProfilePhone(raw?: string | null) {
  const value = String(raw || '').trim()
  if (!value || value.startsWith('email_') || value.includes('@')) return ''
  return value
}

function profilePhoneForAddress() {
  return safeProfilePhone(phone.value)
}

function iconForLabel(label?: string) {
  const normalized = label === '学校' ? '学校/宿舍' : label
  return addressLabelOptions.find((item) => item.label === normalized)?.icon || 'fas fa-location-dot'
}

function contactLine(a: any) {
  const wechat = a.contact_wechat || form.value.wechat
  return [
    a.contact_name || form.value.name || '',
    a.contact_phone || profilePhoneForAddress(),
    wechat ? `微信：${wechat}` : '',
  ].filter(Boolean).join(' · ')
}

function resetAddressFields(value?: any) {
  addrFields.value = {
    suburb: value?.suburb || '',
    address: value?.address || '',
    street_address: value?.street_address || '',
    unit_number: value?.unit_number || '',
    postcode: value?.postcode || '',
    state: value?.state || 'NSW',
    country: value?.country || 'Australia',
  }
}

function openNewAddr() {
  editingAddrId.value = null
  requiredAddrFields.value = {}
  resetAddressFields()
  addrForm.value = {
    label: '家',
    contact_name: form.value.name || '',
    contact_phone: profilePhoneForAddress(),
    contact_wechat: form.value.wechat || '',
    delivery_note: '',
    placement_image: '',
    is_default: true,
  }
  showAddrForm.value = true
}

function openEditAddr(a: any) {
  editingAddrId.value = a.id
  requiredAddrFields.value = {}
  resetAddressFields(a)
  addrForm.value = {
    label: a.label || '家',
    contact_name: a.contact_name || form.value.name || '',
    contact_phone: a.contact_phone || profilePhoneForAddress(),
    contact_wechat: a.contact_wechat || form.value.wechat || '',
    delivery_note: a.delivery_note || '',
    placement_image: a.placement_image || '',
    is_default: !!a.is_default,
  }
  showAddrForm.value = true
}

function setAddrLabel(label: string) {
  addrForm.value.label = label
}

function applyNotePreset(note: string) {
  addrForm.value.delivery_note = note
}

function clearAddrError(key: string) {
  delete requiredAddrFields.value[key]
}

function normalizePhoneForCheck(raw: string) {
  return raw.replace(/[\s-]/g, '')
}

function isValidContactPhone(raw: string) {
  return /^(\+?61|0)?4\d{8}$|^1[3-9]\d{9}$|^\+?861[3-9]\d{9}$/.test(normalizePhoneForCheck(raw))
}

function validateAddressForm() {
  const err: Record<string, string> = {}
  if (!addrForm.value.contact_name.trim()) err.contact_name = '请填写姓名'
  if (!addrForm.value.contact_phone.trim()) err.contact_phone = '请填写联系电话'
  else if (!isValidContactPhone(addrForm.value.contact_phone)) err.contact_phone = '手机号格式不正确'
  if (!addrForm.value.contact_wechat.trim()) err.contact_wechat = '请填写微信'
  requiredAddrFields.value = err
  if (Object.keys(err).length) {
    ElMessage.warning('请补全姓名、联系电话和微信')
    return false
  }
  if (!addrFields.value.address?.trim()) {
    ElMessage.warning('请先搜索或粘贴完整配送地址')
    return false
  }
  if (!addrFields.value.suburb?.trim()) {
    ElMessage.warning('地址里需要包含 suburb，方便配送员确认区域')
    return false
  }
  if (!/^\d{4}$/.test(String(addrFields.value.postcode || '').trim())) {
    ElMessage.warning('地址里需要包含 4 位 postcode')
    return false
  }
  return true
}

async function saveAddr() {
  if (!validateAddressForm()) return
  const payload = {
    ...addrForm.value,
    ...addrFields.value,
    label: addrForm.value.label.trim() || '常用地址',
  }
  const res = editingAddrId.value
    ? await userAuthApi.updateAddress(editingAddrId.value, payload)
    : await userAuthApi.createAddress(payload)
  if (!res.ok) {
    ElMessage.error(res.msg || '保存失败')
    return
  }
  showAddrForm.value = false
  await fetchAddresses()
  await userStore.fetchProfile()
  if (userStore.userInfo) {
    phone.value = safeProfilePhone(userStore.userInfo.phone) || phone.value
    form.value.name = userStore.userInfo.name || form.value.name
    form.value.wechat = (userStore.userInfo as any).wechat || form.value.wechat
  }
  ElMessage.success(editingAddrId.value ? '地址已更新' : '地址已保存')
}

async function deleteAddr(id: number) {
  await ElMessageBox.confirm('确认删除此地址？', '删除地址')
  const res = await userAuthApi.deleteAddress(id)
  if (res.ok) {
    await fetchAddresses()
    ElMessage.success('已删除')
  }
}

async function setDefault(id: number) {
  const res = await userAuthApi.setDefaultAddress(id)
  if (res.ok) {
    await fetchAddresses()
    ElMessage.success('已设为默认')
  }
}

async function logout() {
  try {
    await ElMessageBox.confirm('确认退出当前账号？', '退出登录', logoutConfirmOptions)
  } catch {
    return
  }
  userStore.logout()
  showAppToast('已退出登录', 'success')
  router.push('/')
}
</script>

<template>
  <div class="my-profile-page">
    <CapsuleNav @order="$router.push('/')" @login="$router.push('/')" />
    <div class="page">
      <div class="container">
        <div class="page-header-row">
          <router-link to="/" class="back-home"><i class="fas fa-arrow-left" /> 返回首页</router-link>
          <span class="brand-mark">我的饭师傅</span>
        </div>

        <div class="account-hero">
          <div>
            <p>我的饭师傅</p>
            <h1>配送地址</h1>
            <span>{{ form.name || '未填写姓名' }} · {{ displayPhone }} · {{ form.wechat || '未填写微信' }}</span>
          </div>
          <button class="logout-btn" type="button" @click="logout">
            <i class="fas fa-arrow-right-from-bracket"></i>
            退出登录
          </button>
        </div>

        <div class="section-heading">
          <div>
            <h2>常用配送地址</h2>
            <p>勾选一个默认地址。下单时会自动带入联系人、电话、微信和放置照片。</p>
          </div>
          <button class="add-addr-inline" type="button" @click="openNewAddr">
            <i class="fas fa-plus" /> 新增
          </button>
        </div>

        <div class="form-card address-card-list">
          <div v-if="!addresses.length" class="empty-hint">暂无保存的地址。新增后，下次下单会自动记住。</div>
          <div v-for="a in addresses" :key="a.id" class="addr-item" :class="{ default: a.is_default }">
            <button
              class="default-selector"
              :class="{ checked: a.is_default }"
              type="button"
              :aria-label="a.is_default ? '当前默认配送地址' : '设为默认配送地址'"
              @click="!a.is_default && setDefault(a.id)"
            >
              <i class="fas fa-check"></i>
            </button>
            <div class="addr-info">
              <div class="addr-line">
                <span v-if="a.label" class="addr-label">
                  <i :class="iconForLabel(a.label)"></i>
                  {{ a.label }}
                </span>
                <span v-if="a.is_default" class="default-badge">下单默认使用</span>
              </div>
              <strong class="addr-text">{{ a.address }}</strong>
              <div v-if="contactLine(a)" class="addr-contact">{{ contactLine(a) }}</div>
              <div class="addr-meta">
                <span v-if="a.unit_number">Unit {{ a.unit_number }}</span>
                <span v-if="a.suburb">{{ a.suburb }}</span>
                <span v-if="a.postcode">{{ a.postcode }}</span>
                <span v-if="a.delivery_note">放置位置：{{ a.delivery_note }}</span>
                <span v-if="a.placement_image">已保存放置照片</span>
              </div>
            </div>
            <div class="addr-actions">
              <button class="link-btn" type="button" @click="openEditAddr(a)">编辑</button>
              <button class="link-btn danger" type="button" @click="deleteAddr(a.id)">删除</button>
            </div>
          </div>
          <button class="add-addr-btn" type="button" @click="openNewAddr">
            <i class="fas fa-plus" /> 添加一个常用配送地址
          </button>
        </div>

        <el-dialog
          v-model="showAddrForm"
          :title="editingAddrId ? '编辑配送地址' : '新增配送地址'"
          width="520"
          class="address-dialog"
        >
          <div class="form-group">
            <label>地址类型</label>
            <div class="address-type-grid">
              <button
                v-for="item in addressLabelOptions"
                :key="item.label"
                type="button"
                class="address-type-btn"
                :class="{ active: addrForm.label === item.label }"
                @click="setAddrLabel(item.label)"
              >
                <i :class="item.icon"></i>
                <span>{{ item.label }}</span>
              </button>
            </div>
            <input v-model="addrForm.label" class="form-input compact-input" placeholder="也可以自定义名称，例如 健身房" />
          </div>

          <div class="form-group">
            <label>配送联系人</label>
            <div class="contact-grid">
              <div>
                <input
                  v-model="addrForm.contact_name"
                  class="form-input"
                  :class="{ 'input-error': requiredAddrFields.contact_name }"
                  autocomplete="name"
                  placeholder="姓名 *"
                  @input="clearAddrError('contact_name')"
                />
                <span v-if="requiredAddrFields.contact_name" class="field-error">{{ requiredAddrFields.contact_name }}</span>
              </div>
              <div>
                <input
                  v-model="addrForm.contact_phone"
                  class="form-input"
                  :class="{ 'input-error': requiredAddrFields.contact_phone }"
                  autocomplete="tel"
                  inputmode="tel"
                  placeholder="联系电话 *"
                  @input="clearAddrError('contact_phone')"
                />
                <span v-if="requiredAddrFields.contact_phone" class="field-error">{{ requiredAddrFields.contact_phone }}</span>
              </div>
            </div>
            <input
              v-model="addrForm.contact_wechat"
              class="form-input compact-input"
              :class="{ 'input-error': requiredAddrFields.contact_wechat }"
              autocomplete="off"
              placeholder="微信号或微信昵称 *"
              @input="clearAddrError('contact_wechat')"
            />
            <span v-if="requiredAddrFields.contact_wechat" class="field-error">{{ requiredAddrFields.contact_wechat }}</span>
          </div>

          <div class="form-group">
            <label>完整地址 *</label>
            <AddressSearch v-model="addrFields" />
          </div>

          <div class="form-group">
            <label>放置位置</label>
            <textarea v-model="addrForm.delivery_note" class="form-input textarea" rows="2" placeholder="如：门口左侧、前台、信箱旁" />
            <div class="preset-chips">
              <button v-for="note in notePresets" :key="note" type="button" @click="applyNotePreset(note)">
                {{ note }}
              </button>
            </div>
          </div>

          <div class="form-group">
            <label>放置位置照片</label>
            <ImageUploader v-model="addrForm.placement_image" placeholder="上传这个地址的门口/放置位置照片" />
          </div>

          <button
            type="button"
            class="default-toggle"
            :class="{ active: addrForm.is_default }"
            @click="addrForm.is_default = !addrForm.is_default"
          >
            <span class="toggle-dot"><i class="fas fa-check"></i></span>
            <span>下次下单默认使用这个配送档案</span>
          </button>

          <template #footer>
            <div class="dialog-actions">
              <button class="dialog-btn ghost" type="button" @click="showAddrForm = false">取消</button>
              <button class="dialog-btn primary" type="button" @click="saveAddr">保存</button>
            </div>
          </template>
        </el-dialog>

        <div class="profile-panel" :class="{ open: profileOpen }">
          <button class="profile-toggle" type="button" @click="profileOpen = !profileOpen">
            <span>
              <b>基本资料</b>
              <small>姓名、手机号、邮箱、微信昵称</small>
            </span>
            <i class="fas fa-chevron-down"></i>
          </button>
          <div v-if="profileOpen" class="profile-body">
            <div class="form-group">
              <label>姓名</label>
              <input v-model="form.name" class="form-input" placeholder="您的姓名" />
            </div>
            <div class="form-group">
              <label>手机号</label>
              <input :value="displayPhone" disabled class="form-input disabled" />
            </div>
            <div class="form-group">
              <label>邮箱</label>
              <input v-model="form.email" type="email" class="form-input disabled" disabled placeholder="邮箱" />
            </div>
            <div class="form-group">
              <label>微信昵称</label>
              <input v-model="form.wechat" class="form-input" placeholder="微信号或微信昵称" />
            </div>
            <button class="save-btn" :disabled="saving" @click="save">
              {{ saving ? '保存中...' : '保存基本资料' }}
            </button>
          </div>
        </div>
      </div>
    </div>
    <SiteFooter />
  </div>
</template>

<style scoped>
.page { padding-top: 100px; min-height: 80vh; background: var(--gray-50); }
.container { max-width: 640px; margin: 0 auto; padding: 0 20px 60px; }
.page-header-row {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  margin-bottom: 12px; flex-wrap: wrap;
}
.back-home {
  font-size: 13px; color: var(--primary); text-decoration: none; display: inline-flex;
  align-items: center; gap: 6px;
}
.brand-mark { font-size: 13px; font-weight: 600; color: var(--gray-600); }
h1 { font-size: 28px; margin: 0; letter-spacing: 0; }
h2 { font-size: 21px; margin: 0; letter-spacing: 0; }
.account-hero {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 16px;
  margin-bottom: 24px; padding: 22px;
  border: 1px solid rgba(228,231,238,0.86); border-radius: 24px;
  background: rgba(255,255,255,0.92); box-shadow: var(--shadow-sm);
  backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
}
.account-hero p {
  margin: 0 0 6px; color: var(--brand); font-size: 13px; font-weight: 660;
}
.account-hero h1 { margin-bottom: 8px; }
.account-hero span {
  display: block; color: var(--text-secondary); font-size: 13px; font-weight: 700; line-height: 1.45;
}
.logout-btn {
  display: inline-flex; align-items: center; gap: 7px; padding: 10px 13px;
  border: 1px solid rgba(239,68,68,0.16); border-radius: 999px;
  background: rgba(255,255,255,0.76); color: #dc2626;
  font-size: 13px; font-weight: 660; white-space: nowrap;
  transition: transform var(--motion-fast) var(--ease-out), background var(--motion-fast), border-color var(--motion-fast);
}
.logout-btn:hover { background: #fff1f2; border-color: rgba(239,68,68,0.24); }
.logout-btn:active { transform: scale(0.97); }
.form-card {
  background: rgba(255,255,255,0.92); border-radius: 24px; padding: 28px;
  box-shadow: var(--shadow-sm); border: 1px solid rgba(228,231,238,0.86);
  backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
}
.form-group { margin-bottom: 18px; }
.form-group label { display: block; font-size: 13px; font-weight: 620; margin-bottom: 7px; color: var(--gray-700); }
.form-input {
  width: 100%; padding: 13px 15px; border: 1px solid var(--gray-200);
  border-radius: 14px; font-size: 15px; outline: none;
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast), background var(--motion-fast);
  box-sizing: border-box; font-family: inherit;
}
.form-input:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(10, 132, 255, 0.12); }
.form-input.disabled { background: var(--gray-50); color: var(--gray-500); cursor: not-allowed; }
.form-input.input-error { border-color: rgba(220,38,38,0.72); background: rgba(254,242,242,0.82); }
.field-error { display: block; margin-top: 5px; color: #dc2626; font-size: 12px; font-weight: 620; }
.compact-input { margin-top: 10px; }
.textarea { resize: vertical; min-height: 80px; }
.save-btn {
  width: 100%; padding: 15px; border: none; border-radius: 16px;
  background: var(--brand); color: #fff; font-size: 16px; font-weight: 660;
  cursor: pointer; transition: transform var(--motion-fast) var(--ease-out), background var(--motion-fast), box-shadow var(--motion-fast); margin-top: 8px;
  box-shadow: 0 12px 24px rgba(0, 113, 227,0.22);
}
.save-btn:active { transform: scale(0.985); }
.save-btn:disabled { opacity: 0.6; cursor: not-allowed; }
.section-heading {
  display: flex; justify-content: space-between; align-items: flex-end; gap: 14px; margin: 32px 0 14px;
}
.section-heading p {
  margin: 6px 0 0; color: var(--text-secondary); font-size: 13px; line-height: 1.45; font-weight: 650;
}
.add-addr-inline {
  display: inline-flex; align-items: center; gap: 6px; padding: 9px 13px;
  border-radius: 999px; background: var(--brand-tint); color: var(--brand);
  font-size: 13px; font-weight: 660; white-space: nowrap;
}
.address-card-list { padding: 18px; }
.empty-hint { color: var(--gray-500); font-size: 14px; text-align: center; padding: 20px 12px; font-weight: 700; }
.addr-item {
  display: flex; justify-content: space-between; align-items: flex-start; padding: 16px;
  border: 1px solid var(--gray-100); border-radius: 18px; gap: 14px; background: #fff;
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.addr-item + .addr-item { margin-top: 10px; }
.addr-item.default {
  border-color: rgba(124,58,237,0.18);
  background:
    radial-gradient(circle at 8% 0%, rgba(168,85,247,0.10), transparent 34%),
    linear-gradient(180deg, #fff, rgba(245,243,255,0.60));
  box-shadow:
    0 14px 30px rgba(88,28,135,0.06),
    inset 0 1px 0 rgba(255,255,255,0.82);
}
.default-selector {
  width: 26px; height: 26px; border-radius: 999px; border: 1px solid var(--gray-200);
  background: #fff; color: transparent; display: inline-grid; place-items: center; flex-shrink: 0; margin-top: 2px;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.default-selector.checked {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  border-color: rgba(124,58,237,0.56);
  color: #fff;
  box-shadow: 0 8px 18px rgba(124,58,237,0.18);
}
.default-selector:not(.checked):hover {
  border-color: rgba(124,58,237,0.30);
  background: rgba(245,243,255,0.78);
  color: #6d28d9;
}
.default-selector:active { transform: scale(0.94); }
.addr-info { display: flex; flex-direction: column; gap: 5px; flex: 1; min-width: 0; }
.addr-line { display: flex; align-items: center; gap: 8px; min-width: 0; flex-wrap: wrap; }
.default-badge {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  color: #fff; font-size: 11px; padding: 4px 8px; border-radius: 999px; flex-shrink: 0; font-weight: 660;
  box-shadow: 0 8px 18px rgba(124,58,237,0.16);
}
.addr-label {
  display: inline-flex; align-items: center; gap: 5px; font-weight: 660; font-size: 12px; flex-shrink: 0;
  color: var(--gray-700); background: var(--gray-100); border-radius: 999px; padding: 4px 8px;
}
.addr-text { display: block; font-size: 15px; color: var(--text); line-height: 1.45; overflow-wrap: anywhere; }
.addr-contact { color: var(--gray-700); font-size: 12.5px; line-height: 1.45; font-weight: 620; }
.addr-meta { display: flex; flex-wrap: wrap; gap: 6px; color: var(--gray-400); font-size: 12px; }
.addr-meta span { padding: 4px 8px; background: var(--gray-50); border-radius: 999px; color: var(--gray-600); font-weight: 700; }
.addr-actions { display: flex; gap: 8px; flex-shrink: 0; margin-left: 8px; flex-wrap: wrap; justify-content: flex-end; }
.link-btn {
  background: var(--gray-50); border: 1px solid var(--gray-100); color: var(--gray-700); font-size: 12px;
  cursor: pointer; padding: 7px 9px; white-space: nowrap; border-radius: 999px; font-weight: 640;
}
.link-btn.danger { color: #dc2626; }
.add-addr-btn {
  width: 100%; padding: 13px; border: 1px dashed var(--gray-300); border-radius: 16px;
  background: rgba(247,248,251,0.66); color: var(--gray-600); font-size: 14px; font-weight: 660;
  cursor: pointer; margin-top: 12px; transition: border-color var(--motion-fast), color var(--motion-fast), background var(--motion-fast);
}
.add-addr-btn:hover { border-color: var(--primary); color: var(--primary); }
.contact-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.address-type-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }
.address-type-btn {
  min-height: 68px; border: 1px solid var(--gray-200); border-radius: 16px; background: #fff; color: var(--gray-600);
  display: grid; place-items: center; gap: 6px; padding: 10px 8px; font-size: 13px; font-weight: 660;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.address-type-btn i { font-size: 17px; }
.address-type-btn.active {
  color: #6d28d9;
  background:
    linear-gradient(135deg, rgba(255,255,255,0.92), rgba(245,243,255,0.92));
  border-color: rgba(124,58,237,0.22);
}
.address-type-btn:active { transform: scale(0.97); }
.preset-chips { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 9px; }
.preset-chips button {
  padding: 7px 10px; border-radius: 999px; background: var(--gray-50); border: 1px solid var(--gray-100);
  color: var(--gray-700); font-size: 12px; font-weight: 640;
}
.default-toggle {
  width: 100%; display: flex; align-items: center; gap: 10px; padding: 12px 13px;
  border: 1px solid var(--gray-200); border-radius: 16px; background: #fff; color: var(--gray-700);
  font-size: 13px; font-weight: 660; text-align: left;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.default-toggle.active {
  background:
    linear-gradient(135deg, rgba(255,255,255,0.92), rgba(245,243,255,0.92));
  border-color: rgba(124,58,237,0.22);
  color: #5b21b6;
}
.default-toggle:active { transform: scale(0.985); }
.toggle-dot {
  width: 24px; height: 24px; display: inline-grid; place-items: center; border-radius: 999px;
  background: var(--gray-100); color: transparent; flex-shrink: 0;
}
.default-toggle.active .toggle-dot {
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  color: #fff;
}
.dialog-actions { display: grid; grid-template-columns: 1fr 1.2fr; gap: 10px; width: 100%; }
.dialog-btn {
  border: 0; border-radius: 999px; padding: 13px 16px; font-size: 14px; font-weight: 680;
  transition: transform var(--motion-fast) var(--ease-out), background var(--motion-fast), box-shadow var(--motion-fast);
}
.dialog-btn.ghost { background: var(--gray-100); color: var(--gray-700); }
.dialog-btn.primary { background: var(--brand); color: #fff; box-shadow: 0 12px 24px rgba(0, 113, 227,0.22); }
.dialog-btn:active { transform: scale(0.98); }
.profile-panel {
  margin-top: 18px; border: 1px solid rgba(228,231,238,0.86); border-radius: 20px;
  background: rgba(255,255,255,0.86); overflow: hidden;
}
.profile-toggle {
  width: 100%; display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 16px 18px; background: transparent; color: var(--text); text-align: left;
}
.profile-toggle span { display: grid; gap: 3px; }
.profile-toggle b { font-size: 15px; font-weight: 680; }
.profile-toggle small { color: var(--text-secondary); font-size: 12px; font-weight: 700; }
.profile-toggle i { color: var(--text-secondary); transition: transform var(--motion-fast) var(--ease-out); }
.profile-panel.open .profile-toggle i { transform: rotate(180deg); }
.profile-body { padding: 0 18px 18px; }
:global(.address-dialog .el-dialog) { border-radius: 24px; overflow: hidden; }
:global(.address-dialog .el-dialog__header) { padding: 22px 24px 10px; }
:global(.address-dialog .el-dialog__title) { font-weight: 660; }
:global(.address-dialog .el-dialog__body) { padding: 10px 24px 0; }
:global(.address-dialog .el-dialog__footer) { padding: 16px 24px 22px; }
@media (max-width: 640px) {
  .page { padding-top: 80px; }
  .container { padding: 0 16px 40px; }
  h1 { font-size: 24px; }
  .account-hero { flex-direction: column; padding: 18px; }
  .logout-btn { width: 100%; justify-content: center; }
  .form-card { padding: 20px 16px; }
  .address-card-list { padding: 12px; }
  .section-heading { align-items: flex-start; }
  .addr-item { position: relative; flex-direction: column; align-items: stretch; gap: 8px; padding-left: 52px; }
  .default-selector { position: absolute; left: 16px; top: 16px; }
  .addr-actions { margin-left: 0; justify-content: flex-start; }
  .address-type-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .contact-grid,
  .dialog-actions { grid-template-columns: 1fr; }
  :global(.address-dialog) { --el-dialog-width: calc(100vw - 24px) !important; }
}
</style>
