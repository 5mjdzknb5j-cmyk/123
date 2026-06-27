<template>
  <div class="address-search">
    <template v-if="usePlaces">
      <div class="search-wrapper">
        <input
          id="address-search-input"
          ref="searchInputRef"
          v-model="query"
          type="text"
          class="form-input"
          placeholder="搜索完整地址，例如 62 Queen St, Parramatta"
          autocomplete="off"
          @input="onInput"
          @focus="showDropdown = suggestions.length > 0"
          @keydown.down.prevent="highlightNext"
          @keydown.up.prevent="highlightPrev"
          @keydown.enter.prevent="selectHighlighted"
          @keydown.escape="closeDropdown"
        />
        <div v-if="loading" class="search-spinner" />
        <ul v-if="showDropdown && suggestions.length" ref="dropdownRef" class="suggestions-dropdown">
          <li
            v-for="(s, i) in suggestions"
            :key="i"
            :class="['suggestion-item', { highlighted: i === highlightedIndex }]"
            @mousedown.prevent="selectSuggestion(s)"
            @mouseenter="highlightedIndex = i"
          >
            <span class="suggestion-main">{{ s.mainText }}</span>
            <span class="suggestion-secondary">{{ s.secondaryText }}</span>
          </li>
        </ul>
        <div v-else-if="showDropdown && query.length >= 3 && !loading" class="no-results">
          无搜索结果
        </div>
      </div>
    </template>
    <template v-else>
      <input
        id="address-manual-line"
        v-model="manualAddress"
        type="text"
        class="form-input"
        placeholder="搜索或粘贴完整地址，例如 62 Queen St, Parramatta NSW 2150"
        autocomplete="street-address"
        @input="emitManual"
      />
    </template>

    <div v-if="addressSummary" class="address-summary">
      <div>
        <span class="summary-label">完整地址</span>
        <b>{{ addressSummary.address }}</b>
      </div>
      <div v-if="addressSummary.area">
        <span class="summary-label">已识别</span>
        <b>{{ addressSummary.area }}</b>
      </div>
    </div>

    <p class="address-hint">
      {{ usePlaces ? '选择搜索结果后会自动带出 suburb 和 postcode。' : '输入完整地址即可，系统会自动识别 suburb 和 postcode。' }}
    </p>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { publicApi } from '@/api/public'

export interface AddressFields {
  suburb: string
  address: string
  street_address: string
  unit_number: string
  postcode: string
  state: string
  country: string
}

interface Suggestion {
  mainText: string
  secondaryText: string
  placeId: string
  _raw: any
}

let bootstrapDone = false

function ensureGoogleMapsBootstrap(apiKey: string) {
  if (bootstrapDone) return
  bootstrapDone = true

  const g = (window as any)
  const google = g.google || (g.google = {} as any)
  const maps = google.maps || (google.maps = {} as any)
  const libs = new Set<string>()
  const params = new URLSearchParams()

  let resolver: ((v?: unknown) => void) | null = null
  const readyPromise = new Promise((resolve) => { resolver = resolve })

  if (!maps.importLibrary) {
    maps.importLibrary = (name: string, ...args: unknown[]) => {
      libs.add(name)
      return readyPromise.then(() => maps.importLibrary(name, ...args))
    }

    params.set('key', apiKey)
    params.set('v', 'weekly')
    params.set('libraries', '')
    params.set('callback', 'google.maps.__ib__')

    maps.__ib__ = () => {
      if (resolver) resolver()
    }

    const script = document.createElement('script')
    script.async = true
    script.src = `https://maps.googleapis.com/maps/api/js?${params.toString()}`
    script.onerror = () => console.error('[AddressSearch] Failed to load Google Maps script')
    document.head.appendChild(script)
  }
}

const props = defineProps<{ modelValue: AddressFields }>()
const emit = defineEmits<{ 'update:modelValue': [value: AddressFields] }>()

const placesApiKey = ref((import.meta.env.VITE_GOOGLE_PLACES_API_KEY as string | undefined)?.trim() || '')
const placesUnavailable = ref(false)
const usePlaces = computed(() => Boolean(placesApiKey.value) && !placesUnavailable.value)

const searchInputRef = ref<HTMLInputElement | null>(null)
const dropdownRef = ref<HTMLElement | null>(null)
const query = ref(props.modelValue.address)
const suggestions = ref<Suggestion[]>([])
const showDropdown = ref(false)
const highlightedIndex = ref(-1)
const loading = ref(false)

const manualAddress = ref(props.modelValue.address)
const addressSummary = computed(() => {
  const fields = usePlaces.value ? props.modelValue : parseManualAddress(manualAddress.value)
  const address = fields.address?.trim()
  if (!address) return null
  return {
    address,
    area: [fields.suburb, fields.state, fields.postcode].filter(Boolean).join(' '),
  }
})

let placesLib: any = null
let sessionToken: any = null
let debounceTimer: ReturnType<typeof setTimeout> | null = null

watch(() => props.modelValue, (v) => {
  if (!usePlaces.value) {
    manualAddress.value = v.address
  } else if (v.address && v.address !== query.value) {
    query.value = v.address
  }
}, { deep: true })

watch(usePlaces, (enabled) => {
  if (enabled && manualAddress.value && !query.value) {
    query.value = manualAddress.value
  }
})

function emitManual() {
  emit('update:modelValue', parseManualAddress(manualAddress.value))
}

function parseManualAddress(raw: string): AddressFields {
  const address = raw.trim().replace(/，/g, ',')
  const postcode = address.match(/\b(2\d{3})\b/)?.[1] ?? props.modelValue.postcode ?? ''
  const state = (address.match(/\b(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)\b/i)?.[1] ?? props.modelValue.state ?? 'NSW').toUpperCase()
  const parts = address.split(',').map(p => p.trim()).filter(Boolean)
  let suburb = props.modelValue.suburb || ''
  let streetAddress = parts[0] || address

  if (parts.length >= 2) {
    const last = parts[parts.length - 1] || ''
    const beforeLast = parts[parts.length - 2] || ''
    const matchLast = last.match(/^(.+?)\s+(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)?\s*\d{4}\b/i)
    suburb = (matchLast?.[1] || beforeLast).replace(/\b(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)\b/ig, '').replace(/\d{4}/g, '').trim()
  } else {
    const matchInline = address.match(/,\s*([^,]+?)\s+(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)?\s*\d{4}\b/i)
    if (matchInline?.[1]) suburb = matchInline[1].trim()
    if (!suburb) {
      const beforeState = address.split(/\b(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)\b/i)[0]?.trim() || ''
      const tokens = beforeState.split(/\s+/).filter(Boolean)
      const streetTypes = new Set(['st', 'street', 'rd', 'road', 'ave', 'avenue', 'dr', 'drive', 'ln', 'lane', 'pde', 'parade', 'ct', 'court', 'cres', 'hwy', 'highway', 'pl', 'place', 'way'])
      let idx = -1
      tokens.forEach((token, index) => {
        if (streetTypes.has(token.toLowerCase().replace(/[^\w]/g, ''))) idx = index
      })
      if (idx >= 0 && idx < tokens.length - 1) {
        suburb = tokens.slice(idx + 1).join(' ')
        streetAddress = tokens.slice(0, idx + 1).join(' ')
      }
    }
  }

  return {
    ...props.modelValue,
    address,
    street_address: streetAddress,
    suburb,
    postcode,
    state,
    country: props.modelValue.country || 'Australia',
  }
}

function closeDropdown() {
  showDropdown.value = false
  highlightedIndex.value = -1
}

function highlightNext() {
  if (highlightedIndex.value < suggestions.value.length - 1) highlightedIndex.value++
}

function highlightPrev() {
  if (highlightedIndex.value > 0) highlightedIndex.value--
}

function selectHighlighted() {
  const s = suggestions.value[highlightedIndex.value]
  if (s) selectSuggestion(s)
}

function onInput() {
  if (debounceTimer) clearTimeout(debounceTimer)
  if (query.value.length < 3) {
    suggestions.value = []
    showDropdown.value = false
    return
  }
  loading.value = true
  debounceTimer = setTimeout(() => fetchSuggestions(query.value), 300)
}

async function fetchSuggestions(input: string) {
  if (!placesLib) {
    loading.value = false
    return
  }

  try {
    if (!sessionToken) {
      sessionToken = new placesLib.AutocompleteSessionToken()
    }

    const request = {
      input,
      sessionToken,
      includedRegionCodes: ['au'],
      language: 'en-AU',
    }

    const { suggestions: raw } = await placesLib.AutocompleteSuggestion.fetchAutocompleteSuggestions(request)

    suggestions.value = raw
      .filter((s: any) => s.placePrediction)
      .map((s: any) => ({
        mainText: s.placePrediction.mainText?.text ?? s.placePrediction.text?.text ?? '',
        secondaryText: s.placePrediction.secondaryText?.text ?? '',
        placeId: s.placePrediction.placeId ?? '',
        _raw: s.placePrediction,
      }))

    showDropdown.value = true
    highlightedIndex.value = -1
  } catch (err) {
    console.error('[AddressSearch] fetchSuggestions error:', err)
    suggestions.value = []
    placesUnavailable.value = true
    manualAddress.value = query.value
    emitManual()
  } finally {
    loading.value = false
  }
}

async function selectSuggestion(s: Suggestion) {
  closeDropdown()
  query.value = [s.mainText, s.secondaryText].filter(Boolean).join(', ')
  loading.value = true

  try {
    const place = s._raw.toPlace()
    await place.fetchFields({
      fields: ['formattedAddress', 'addressComponents'],
    })

    sessionToken = null

    const fields = parsePlaceNew(place)
    query.value = fields.address
    emit('update:modelValue', fields)
  } catch (err) {
    console.error('[AddressSearch] fetchFields error:', err)
    const parsed = parseManualAddress(query.value)
    emit('update:modelValue', {
      ...parsed,
      suburb: parsed.suburb || s.secondaryText.split(',')[0]?.trim() || '',
    })
  } finally {
    loading.value = false
  }
}

function parsePlaceNew(place: any): AddressFields {
  const components: any[] = place.addressComponents ?? []

  const find = (...types: string[]) => {
    const c = components.find((comp: any) =>
      (comp.types ?? []).some((t: string) => types.includes(t)),
    )
    return c?.shortText ?? c?.short_name ?? c?.longText ?? c?.long_name ?? ''
  }

  const findLong = (...types: string[]) => {
    const c = components.find((comp: any) =>
      (comp.types ?? []).some((t: string) => types.includes(t)),
    )
    return c?.longText ?? c?.long_name ?? c?.shortText ?? c?.short_name ?? ''
  }

  const streetNumber = find('street_number')
  const route = findLong('route')
  const street_address = [streetNumber, route].filter(Boolean).join(' ').trim()

  const suburb =
    findLong('locality') ||
    findLong('sublocality') ||
    findLong('sublocality_level_1') ||
    findLong('sublocality_level_2')

  return {
    suburb,
    address: place.formattedAddress ?? '',
    street_address,
    unit_number: find('subpremise'),
    postcode: find('postal_code'),
    state: find('administrative_area_level_1'),
    country: findLong('country'),
  }
}

function onClickOutside(e: MouseEvent) {
  const target = e.target as Node
  if (!dropdownRef.value?.contains(target) && !searchInputRef.value?.contains(target)) {
    closeDropdown()
  }
}

onMounted(async () => {
  document.addEventListener('mousedown', onClickOutside)

  if (!placesApiKey.value) {
    try {
      const res = await publicApi.getConfig()
      placesApiKey.value = res.ok ? (res.data?.google_places_api_key || '').trim() : ''
    } catch {
      placesApiKey.value = ''
    }
  }

  if (!placesApiKey.value) return

  try {
    ensureGoogleMapsBootstrap(placesApiKey.value)

    const g = (window as any).google
    placesLib = await g.maps.importLibrary('places')

    if (!placesLib?.AutocompleteSuggestion) {
      console.error('[AddressSearch] AutocompleteSuggestion not available — ensure "Places API (New)" is enabled in Google Cloud Console')
      placesUnavailable.value = true
      return
    }

  } catch (err) {
    console.error('[AddressSearch] init failed:', err)
    placesUnavailable.value = true
  }
})

onBeforeUnmount(() => {
  document.removeEventListener('mousedown', onClickOutside)
  if (debounceTimer) clearTimeout(debounceTimer)
})
</script>

<style scoped>
.address-search {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.search-wrapper {
  position: relative;
}

.manual-fields {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.field-label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 6px;
  color: var(--gray-600);
}

.form-input {
  width: 100%;
  padding: 12px 14px;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius-sm);
  font-size: 14px;
  color: var(--gray-700);
  background: #fff;
  box-sizing: border-box;
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast);
}

.form-input::placeholder {
  color: var(--gray-400);
}

.form-input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(10, 132, 255, 0.12);
}

.search-spinner {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  width: 16px;
  height: 16px;
  border: 2px solid var(--gray-200);
  border-top-color: var(--gray-600);
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: translateY(-50%) rotate(360deg); }
}

.suggestions-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 1000;
  background: #fff;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius-sm);
  margin-top: 4px;
  padding: 4px 0;
  list-style: none;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  max-height: 260px;
  overflow-y: auto;
}

.suggestion-item {
  padding: 10px 14px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 2px;
  transition: background 0.1s;
}

.suggestion-item:hover,
.suggestion-item.highlighted {
  background: var(--gray-50, #f9fafb);
}

.suggestion-main {
  font-size: 14px;
  color: var(--gray-800);
  font-weight: 500;
}

.suggestion-secondary {
  font-size: 12px;
  color: var(--gray-500);
}

.no-results {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 1000;
  background: #fff;
  border: 1px solid var(--gray-200);
  border-radius: var(--radius-sm);
  margin-top: 4px;
  padding: 12px 14px;
  font-size: 13px;
  color: var(--gray-500);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.address-hint {
  margin: 0;
  font-size: 12px;
  color: var(--gray-500);
  line-height: 1.5;
}

.address-summary {
  display: grid;
  gap: 7px;
  padding: 11px 12px;
  border: 1px solid rgba(10, 132, 255, 0.14);
  background: linear-gradient(135deg, rgba(10, 132, 255, 0.055), rgba(52, 199, 89, 0.05));
  border-radius: 14px;
}

.address-summary div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 12.5px;
}

.address-summary b {
  color: var(--gray-800);
  font-weight: 700;
  text-align: right;
}

.summary-label {
  color: var(--gray-500);
  white-space: nowrap;
}
</style>
