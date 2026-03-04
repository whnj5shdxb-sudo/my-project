<template>
  <div class="page-container">
    <div class="page-header">
      <h2>数据筛选</h2>
    </div>

    <el-card shadow="never" class="top-card">
      <div class="top-row">
        <div class="top-left">
          <div class="label">设置手机号:</div>
          <el-radio-group v-model="sourceType">
            <el-radio value="custom">自定义生成</el-radio>
            <el-radio value="reference">全局号码生成参考</el-radio>
            <el-radio value="import">导入手机号码</el-radio>
          </el-radio-group>
          <el-checkbox v-model="filterDuplicates" style="margin-left: 16px">过滤重复</el-checkbox>
        </div>

        <div class="top-right">
          <div class="progress-text" v-if="filteringTotal > 0">已完成 {{ filteringDone }}/{{ filteringTotal }}</div>

          <el-select v-model="checkProvider" style="width: 170px">
            <el-option label="本地筛选(模拟)" value="local" />
            <el-option label="云检测(EKYCPro)" value="ekyc" />
          </el-select>
          <el-input
            v-if="checkProvider === 'ekyc'"
            v-model="ekyc.userId"
            style="width: 160px"
            placeholder="user_id"
          />
          <el-select v-if="checkProvider === 'ekyc'" v-model="ekyc.taskType" style="width: 260px">
            <el-option label="ws(是否WA)" value="ws" />
            <el-option label="ws_active(活跃/商业/签名)" value="ws_active" />
            <el-option label="tg(Telegram检测)" value="tg" />
            <el-option label="tg_activate(Telegram在线天数)" value="tg_activate" />
            <el-option label="fb_simple(Facebook检测)" value="fb_simple" />
            <el-option label="ins_simple(Instagram检测)" value="ins_simple" />
          </el-select>

          <el-button type="primary" @click="handleGenerateClick" :loading="generating">
            {{ sourceType === 'import' ? '应用导入' : '生成' }}
          </el-button>
          <el-button type="primary" plain @click="startFiltering" :loading="checking" :disabled="isFiltering">
            开始筛选
          </el-button>
          <el-button type="danger" plain @click="stopFiltering" :disabled="!isFiltering">停止</el-button>
        </div>
      </div>

      <div class="sub-row" v-if="sourceType === 'custom'">
        <div class="inline-field">
          <div class="field-label">国家代码</div>
          <el-input v-model="gen.countryCode" style="width: 120px" />
        </div>
        <div class="inline-field">
          <div class="field-label">号段/前缀</div>
          <el-input v-model="gen.areaCode" style="width: 180px" />
        </div>
        <div class="inline-field">
          <div class="field-label">规则</div>
          <el-select v-model="gen.mode" style="width: 120px">
            <el-option label="随机" value="random" />
            <el-option label="顺序" value="sequential" />
          </el-select>
        </div>
        <div class="inline-field">
          <div class="field-label">Digits</div>
          <el-input-number v-model="gen.length" :min="4" :max="18" style="width: 140px" />
        </div>
        <div class="inline-field">
          <div class="field-label">Total</div>
          <el-input-number v-model="gen.count" :min="1" :max="200000" style="width: 160px" />
        </div>
        <div class="inline-field" v-if="gen.mode === 'sequential'">
          <div class="field-label">Start</div>
          <el-input-number v-model="gen.start" :min="0" :max="999999999" style="width: 160px" />
        </div>
        <div class="inline-field" v-if="gen.mode === 'sequential'">
          <div class="field-label">Step</div>
          <el-input-number v-model="gen.step" :min="1" :max="1000000" style="width: 120px" />
        </div>
        <div class="inline-field" v-if="gen.mode !== 'sequential'">
          <div class="field-label">Seed</div>
          <el-input v-model="gen.seed" style="width: 200px" placeholder="可选" />
        </div>
      </div>

      <div class="sub-row" v-else-if="sourceType === 'reference'">
        <div class="inline-field">
          <div class="field-label">国家</div>
          <el-select v-model="refSel.countryCode" filterable style="width: 260px" @change="onRefCountryChange">
            <el-option
              v-for="c in reference.countries"
              :key="c.code"
              :label="`${c.name} (+${c.code})`"
              :value="c.code"
            />
          </el-select>
        </div>
        <div class="inline-field">
          <div class="field-label">城市/类型</div>
          <el-select v-model="refSel.cityName" filterable style="width: 220px" @change="onRefCityChange">
            <el-option v-for="x in refCities" :key="x.name" :label="x.name" :value="x.name" />
          </el-select>
        </div>
        <div class="inline-field">
          <div class="field-label">地区代码</div>
          <el-select v-model="refSel.areaCode" filterable style="width: 220px" @change="onRefAreaChange">
            <el-option
              v-for="a in refAreaCodes"
              :key="`${a.area_code}-${a.operator}`"
              :label="`${a.area_code || '(无)'} ${a.operator ? '(' + a.operator + ')' : ''}`"
              :value="a.area_code"
            />
          </el-select>
        </div>
        <div class="inline-field">
          <div class="field-label">号段范围</div>
          <el-select v-model="refSel.rangeKey" filterable style="width: 300px">
            <el-option v-for="r in refRanges" :key="r.key" :label="r.label" :value="r.key" />
          </el-select>
        </div>
        <div class="inline-field">
          <div class="field-label">每号段生成</div>
          <el-input-number v-model="refSel.perSegmentCount" :min="1" :max="200000" style="width: 160px" />
        </div>
        <div class="inline-field">
          <div class="field-label">规则</div>
          <el-select v-model="refSel.mode" style="width: 120px">
            <el-option label="随机" value="random" />
            <el-option label="顺序" value="sequential" />
          </el-select>
        </div>
        <div class="inline-field" v-if="refSel.mode === 'sequential'">
          <div class="field-label">Step</div>
          <el-input-number v-model="refSel.step" :min="1" :max="1000000" style="width: 120px" />
        </div>
        <div class="inline-field">
          <el-button plain @click="addRange" :disabled="!refSel.rangeKey">添加</el-button>
          <el-button plain type="danger" @click="clearRanges" :disabled="ranges.length === 0">清空</el-button>
        </div>

        <div class="range-list" v-if="ranges.length">
          <el-table :data="ranges" size="small" style="width: 100%">
            <el-table-column prop="country_code" label="国家码" width="90" />
            <el-table-column prop="area_code" label="地区码" width="90" />
            <el-table-column prop="operator" label="运营商" min-width="140" show-overflow-tooltip />
            <el-table-column label="起始" width="110"><template #default="{ row }">{{ row.start }}</template></el-table-column>
            <el-table-column label="终止" width="110"><template #default="{ row }">{{ row.end }}</template></el-table-column>
            <el-table-column label="操作" width="90" align="center">
              <template #default="{ $index }">
                <el-button link type="danger" @click="removeRange($index)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>

      <div class="sub-row" v-else>
        <el-input v-model="importText" type="textarea" :rows="3" placeholder="一行一个号码（支持带 + 或纯数字）" />
        <div style="width: 240px">
          <el-upload drag :action="dummyUploadUrl" :auto-upload="false" :show-file-list="false" :on-change="handleImportFile">
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖拽 .txt 或点击上传</div>
          </el-upload>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="table-card">
      <el-table :data="pagedRows" stripe style="width: 100%" v-loading="checking" @selection-change="onSelection">
        <el-table-column type="selection" width="55" />
        <el-table-column label="ID" width="80" align="center">
          <template #default="{ $index }">{{ (page - 1) * pageSize + $index + 1 }}</template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" min-width="170" />
        <el-table-column label="是否开通WA" width="120" align="center">
          <template #default="{ row }">
            <span class="yn" :class="row.wa_enabled ? 'yes' : 'no'">{{ row.wa_enabled ? '是' : '否' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Facebook" width="110" align="center">
          <template #default="{ row }">
            <span class="yn" :class="row.fb_enabled ? 'yes' : 'no'">{{ row.fb_enabled ? '是' : '否' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Instagram" width="110" align="center">
          <template #default="{ row }">
            <span class="yn" :class="row.ins_enabled ? 'yes' : 'no'">{{ row.ins_enabled ? '是' : '否' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Telegram" width="110" align="center">
          <template #default="{ row }">
            <span class="yn" :class="row.tg_enabled ? 'yes' : 'no'">{{ row.tg_enabled ? '是' : '否' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="telegram_days" label="TG活跃天数" width="120" align="center" />
        <el-table-column prop="whatsapp_days" label="活跃天数" width="110" align="center" />
        <el-table-column label="商业号" width="110" align="center">
          <template #default="{ row }">
            <span class="yn" :class="row.whatsapp_business === 'yes' ? 'yes' : 'no'">{{ row.whatsapp_business === 'yes' ? '是' : '否' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="signature" label="签名" min-width="180" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="120" align="center" />
      </el-table>

      <div class="pagination-footer">
        <div class="total-text">共 {{ filteredRows.length }} 条（号码池 {{ numbers.length }}）</div>
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :page-sizes="[20, 50, 100, 200]" :total="filteredRows.length" layout="sizes, prev, pager, next, jumper" />
      </div>
    </el-card>

    <el-card shadow="never" class="bottom-card">
      <div class="bottom-row">
        <div class="bottom-left">
          <div class="bottom-title">按条件查询:</div>
          <div class="bottom-field">
            <div class="bottom-label">是否开通WA</div>
            <el-select v-model="rules.onlyRegistered" style="width: 120px">
              <el-option label="不限" :value="false" />
              <el-option label="是" :value="true" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">商业号</div>
            <el-select v-model="rules.business" style="width: 120px">
              <el-option label="不限" value="all" />
              <el-option label="是" value="yes" />
              <el-option label="否" value="no" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">Facebook</div>
            <el-select v-model="rules.facebook" style="width: 120px">
              <el-option label="不限" value="all" />
              <el-option label="是" value="yes" />
              <el-option label="否" value="no" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">Instagram</div>
            <el-select v-model="rules.instagram" style="width: 120px">
              <el-option label="不限" value="all" />
              <el-option label="是" value="yes" />
              <el-option label="否" value="no" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">Telegram</div>
            <el-select v-model="rules.telegram" style="width: 120px">
              <el-option label="不限" value="all" />
              <el-option label="是" value="yes" />
              <el-option label="否" value="no" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">活跃天数</div>
            <el-select v-model="rules.days" clearable style="width: 120px" placeholder="不限">
              <el-option label="1" value="1" />
              <el-option label="7" value="7" />
              <el-option label="30" value="30" />
              <el-option label="N/A" value="N/A" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">关键字</div>
            <el-input v-model="rules.keyword" style="width: 180px" clearable />
          </div>
          <div class="bottom-field">
            <div class="bottom-label">筛选速度</div>
            <el-input-number v-model="rules.chunkSize" :min="10" :max="5000" style="width: 140px" />
          </div>
          <div class="bottom-field">
            <div class="bottom-label">间隔(ms)</div>
            <el-input-number v-model="rules.intervalMs" :min="0" :max="10000" style="width: 140px" />
          </div>
        </div>

        <div class="bottom-right">
          <div class="bottom-field">
            <div class="bottom-label">导出格式</div>
            <el-select v-model="exportFmt" style="width: 120px">
              <el-option label=".txt" value="txt" />
              <el-option label=".xls" value="xls" />
              <el-option label=".xlsx" value="xlsx" />
              <el-option label=".vcf" value="vcf" />
            </el-select>
          </div>
          <div class="bottom-field">
            <div class="bottom-label">号码带+</div>
            <el-switch v-model="exportPlus" />
          </div>
          <el-button type="primary" @click="applyFilters">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
          <el-button type="primary" plain @click="handleExport">导出列表号码</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import http from '@/plugins/http'
import * as XLSX from 'xlsx'

type SourceType = 'custom' | 'reference' | 'import'

const dummyUploadUrl = '#'
const sourceType = ref<SourceType>('custom')
const filterDuplicates = ref(true)

const gen = reactive({
  countryCode: '852',
  areaCode: '971143',
  mode: 'sequential',
  length: 8,
  count: 1000,
  start: 0,
  step: 1,
  seed: '',
})

const importText = ref('')
const numbers = ref<string[]>([])

const generating = ref(false)
const checking = ref(false)
const isFiltering = ref(false)
const stopFlag = ref(false)
const filteringDone = ref(0)
const filteringTotal = ref(0)

const rows = ref<any[]>([])
const selected = ref<any[]>([])

const checkProvider = ref<'local' | 'ekyc'>('local')
const ekyc = reactive({
  userId: 'test',
  taskId: '',
  taskType: 'ws' as 'ws' | 'ws_active' | 'tg' | 'tg_activate' | 'fb_simple' | 'ins_simple',
})

const rules = reactive({
  onlyRegistered: true,
  business: 'all',
  facebook: 'all',
  instagram: 'all',
  telegram: 'all',
  days: '',
  keyword: '',
  chunkSize: 1000,
  intervalMs: 200,
})

const appliedRules = ref(JSON.stringify(rules))
const applyFilters = () => {
  appliedRules.value = JSON.stringify(rules)
  page.value = 1
}
const resetFilters = () => {
  rules.onlyRegistered = true
  rules.business = 'all'
  rules.facebook = 'all'
  rules.instagram = 'all'
  rules.telegram = 'all'
  rules.days = ''
  rules.keyword = ''
  rules.chunkSize = 1000
  rules.intervalMs = 200
  applyFilters()
}

const exportFmt = ref<'txt' | 'xls' | 'xlsx' | 'vcf'>('txt')
const exportPlus = ref(true)
const page = ref(1)
const pageSize = ref(50)

const reference = reactive<any>({ countries: [] })
const refSel = reactive({
  countryCode: '',
  cityName: '',
  areaCode: '',
  rangeKey: '',
  perSegmentCount: 1000,
  mode: 'random',
  step: 1,
})
const ranges = ref<any[]>([])

const refCities = computed(() => {
  const c = (reference.countries as any[]).find((x) => x.code === refSel.countryCode)
  return c?.cities || []
})
const refAreaCodes = computed(() => {
  const city = (refCities.value as any[]).find((x) => x.name === refSel.cityName)
  return city?.area_codes || []
})
const refRanges = computed(() => {
  const a = (refAreaCodes.value as any[]).find((x) => String(x.area_code || '') === String(refSel.areaCode || ''))
  const list = a?.ranges || []
  return list.map((r: any, idx: number) => ({
    key: `${idx}`,
    label: `${a?.operator ? a.operator + ' ' : ''}${r.start}-${r.end}`,
    operator: a?.operator || '',
    start: r.start,
    end: r.end,
  }))
})

const normPhone = (s: string) => {
  const t = (s || '').trim()
  if (!t) return ''
  if (t.startsWith('+')) return '+' + t.slice(1).replace(/\D/g, '')
  return t.replace(/\D/g, '')
}
const uniq = (arr: string[]) => {
  const seen = new Set<string>()
  const out: string[] = []
  for (const x of arr) {
    const n = normPhone(x)
    if (!n) continue
    if (seen.has(n)) continue
    seen.add(n)
    out.push(n)
  }
  return out
}

const handleImportFile = (file: any) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    importText.value = (e.target?.result as string) || ''
    ElMessage.success('已读取文件内容')
  }
  reader.readAsText(file.raw)
}

const handleApplyImport = async () => {
  generating.value = true
  try {
    let list = importText.value.split(/\r?\n/g).map((x) => x.trim()).filter(Boolean)
    if (filterDuplicates.value) list = uniq(list)
    numbers.value = list
    page.value = 1
    ElMessage.success(`导入 ${numbers.value.length} 条号码`)
  } finally {
    generating.value = false
  }
}

const handleGenerateCustom = async () => {
  generating.value = true
  try {
    const payload: any = { country_code: gen.countryCode, area_code: gen.areaCode, mode: gen.mode, length: gen.length, count: gen.count }
    if (gen.mode === 'sequential') {
      payload.start = gen.start
      payload.step = gen.step
    } else if (gen.seed) {
      payload.seed = gen.seed
    }
    const res = await http.post('/data-filter/generate', payload)
    const items = res.data?.items ?? []
    let list = items.map((it: any) => it.phone).filter(Boolean)
    if (filterDuplicates.value) list = uniq(list)
    numbers.value = list
    page.value = 1
    ElMessage.success(`生成 ${numbers.value.length} 条号码`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.error || '生成失败')
  } finally {
    generating.value = false
  }
}

const handleGenerateReference = async () => {
  if (!ranges.value.length) return ElMessage.warning('请先添加号段范围到列表')
  generating.value = true
  try {
    const per = Math.max(1, refSel.perSegmentCount || 1)
    const payload: any = {
      mode: refSel.mode,
      step: refSel.step,
      per_segment_count: per,
      count: per * ranges.value.length,
      ranges: ranges.value.map((r: any) => ({ country_code: r.country_code, area_code: r.area_code, start: r.start, end: r.end })),
    }
    const res = await http.post('/data-filter/generate', payload)
    const items = res.data?.items ?? []
    let list = items.map((it: any) => it.phone).filter(Boolean)
    if (filterDuplicates.value) list = uniq(list)
    numbers.value = list
    page.value = 1
    ElMessage.success(`生成 ${numbers.value.length} 条号码`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.error || '生成失败')
  } finally {
    generating.value = false
  }
}

const handleGenerateClick = async () => {
  if (sourceType.value === 'import') return handleApplyImport()
  if (sourceType.value === 'reference') return handleGenerateReference()
  return handleGenerateCustom()
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))

const buildEkycText = () => numbers.value.map((p) => (String(p || '').trim().startsWith('+') ? String(p).trim() : `+${String(p).trim()}`)).join('\n')

const parseCsvText = (text: string) => {
  const lines = text.split(/\r?\n/g).filter((l) => l.trim())
  if (!lines.length) return []
  const header = lines[0].split(',').map((x) => x.trim())
  return lines.slice(1).map((line) => {
    const cols = line.split(',')
    const row: any = {}
    for (let i = 0; i < header.length; i++) row[header[i]] = (cols[i] ?? '').trim()
    return row
  })
}

const isYes = (value: any) => {
  const t = String(value ?? '').trim().toLowerCase()
  return t === 'yes' || t === 'true' || t === '1' || t === '是'
}

const mapEkycRows = (arr: any[]) => {
  rows.value = arr.map((r) => {
    const wa = String(r.whatsapp || r.WhatsApp || '').toLowerCase()
    const business = String(r.whatsapp_business || r.WhatsAppBusiness || '').toLowerCase()
    const days = String(r.whatsapp_days || r.WhatsAppDays || '').trim()
    const waEnabled = isYes(wa) || isYes(business) || (days && days.toLowerCase() !== 'n/a')
    const facebook = String(r.facebook || r.Facebook || '').toLowerCase()
    return {
      phone: r.Number || r.number || r.Phone || r.phone || '',
      wa_enabled: waEnabled,
      fb_enabled: isYes(facebook),
      ins_enabled: isYes(r.instagram || r.Instagram || r.ins),
      tg_enabled: isYes(r.telegram || r.Telegram || r.tg),
      telegram_days: String(r.telegram_days || r.TelegramDays || r.tg_days || '').trim(),
      whatsapp_days: days,
      whatsapp_business: business,
      signature: r.signature || r.Signature || '',
      status: facebook === 'ban' ? 'Banned' : 'Completed',
    }
  })
}

const parseEkycFile = async (blob: Blob) => {
  const type = (blob.type || '').toLowerCase()
  if (type.includes('text') || type.includes('csv')) {
    mapEkycRows(parseCsvText(await blob.text()))
    return
  }
  const buf = await blob.arrayBuffer()
  const wb = XLSX.read(buf, { type: 'array' })
  const ws = wb.Sheets[wb.SheetNames[0]]
  mapEkycRows(XLSX.utils.sheet_to_json(ws, { defval: '' }) as any[])
}

const runEkyc = async () => {
  rows.value = []
  ekyc.taskId = ''
  const fd = new FormData()
  fd.append('user_id', ekyc.userId)
  fd.append('task_type', ekyc.taskType)
  fd.append('file', new Blob([buildEkycText()], { type: 'text/plain;charset=utf-8' }), 'input.txt')

  const created = await http.post('/ekyc/tasks', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
  ekyc.taskId = created.data?.task_id
  if (!ekyc.taskId) throw new Error('no task_id')

  while (!stopFlag.value) {
    const st = await http.get(`/ekyc/tasks/${ekyc.taskId}`, {
      params: { user_id: ekyc.userId, task_type: ekyc.taskType },
    })
    const data = st.data || {}
    filteringTotal.value = Number(data.total || filteringTotal.value || numbers.value.length)
    filteringDone.value = Number(data.success || 0) + Number(data.failure || 0)
    if (String(data.status || '') === 'exported') {
      const res = await http.get(`/ekyc/tasks/${ekyc.taskId}/download`, {
        responseType: 'blob',
        params: { extract: 1, task_type: ekyc.taskType, user_id: ekyc.userId },
      })
      await parseEkycFile(res.data as Blob)
      return
    }
    await sleep(Math.max(300, rules.intervalMs || 200))
  }
}

const startFiltering = async () => {
  if (!numbers.value.length) return ElMessage.warning('请先生成或导入号码')
  stopFlag.value = false
  isFiltering.value = true
  checking.value = true
  filteringDone.value = 0
  filteringTotal.value = numbers.value.length
  try {
    if (checkProvider.value === 'ekyc') await runEkyc()
    else {
      rows.value = []
      const size = Math.min(Math.max(10, rules.chunkSize), 5000)
      for (let i = 0; i < numbers.value.length; i += size) {
        if (stopFlag.value) break
        const chunk = numbers.value.slice(i, i + size)
        const res = await http.post('/data-filter/check', { phones: chunk })
        const items = res.data?.items ?? []
        if (Array.isArray(items)) rows.value.push(...items)
        filteringDone.value = Math.min(numbers.value.length, i + chunk.length)
        if (rules.intervalMs > 0) await sleep(rules.intervalMs)
      }
    }
    page.value = 1
    applyFilters()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.error || e?.message || '筛选失败')
  } finally {
    checking.value = false
    isFiltering.value = false
  }
}

const stopFiltering = () => (stopFlag.value = true)
const onSelection = (val: any[]) => (selected.value = val || [])

const filteredRows = computed(() => {
  const snap = JSON.parse(appliedRules.value || '{}')
  let data = rows.value.slice()
  if (snap.onlyRegistered) data = data.filter((x) => !!x.wa_enabled)
  if (snap.keyword) {
    const kw = String(snap.keyword || '').trim()
    data = data.filter((x) => String(x.phone || '').includes(kw) || String(x.signature || '').includes(kw))
  }
  if (snap.business && snap.business !== 'all') data = data.filter((x) => String(x.whatsapp_business || '') === String(snap.business))
  if (snap.facebook && snap.facebook !== 'all') data = data.filter((x) => (!!x.fb_enabled) === (snap.facebook === 'yes'))
  if (snap.instagram && snap.instagram !== 'all') data = data.filter((x) => (!!x.ins_enabled) === (snap.instagram === 'yes'))
  if (snap.telegram && snap.telegram !== 'all') data = data.filter((x) => (!!x.tg_enabled) === (snap.telegram === 'yes'))
  if (snap.days) data = data.filter((x) => String(x.whatsapp_days || '') === String(snap.days))
  return data
})
const pagedRows = computed(() => filteredRows.value.slice((page.value - 1) * pageSize.value, (page.value - 1) * pageSize.value + pageSize.value))

const downloadBlob = (blob: Blob, filename: string) => {
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}
const buildPhones = (items: any[]) => {
  const list = items.map((x) => String(x.phone || '')).filter(Boolean)
  return exportPlus.value ? list.map((p) => (p.startsWith('+') ? p : `+${p}`)) : list.map((p) => (p.startsWith('+') ? p.slice(1) : p))
}
const exportTxt = (items: any[]) => downloadBlob(new Blob([buildPhones(items).join('\n')], { type: 'text/plain;charset=utf-8' }), 'filter_result.txt')
const exportVcf = (items: any[]) => {
  const phones = buildPhones(items)
  const cards = phones.map((p, i) => ['BEGIN:VCARD', 'VERSION:3.0', `FN:WA${i + 1}`, `TEL;TYPE=CELL:${p.startsWith('+') ? p : `+${p}`}`, 'END:VCARD'].join('\n'))
  downloadBlob(new Blob([cards.join('\n')], { type: 'text/vcard;charset=utf-8' }), 'filter_result.vcf')
}
const exportXlsx = (items: any[]) => {
  const data = items.map((x) => ({
    phone: exportPlus.value ? (String(x.phone || '').startsWith('+') ? x.phone : `+${x.phone}`) : String(x.phone || '').replace(/^\+/, ''),
    wa_enabled: !!x.wa_enabled,
    fb_enabled: !!x.fb_enabled,
    ins_enabled: !!x.ins_enabled,
    tg_enabled: !!x.tg_enabled,
    telegram_days: x.telegram_days || '',
    whatsapp_days: x.whatsapp_days || '',
    whatsapp_business: x.whatsapp_business || '',
    signature: x.signature || '',
  }))
  const ws = XLSX.utils.json_to_sheet(data)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, 'Result')
  const out = XLSX.write(wb, { type: 'array', bookType: 'xlsx' })
  downloadBlob(new Blob([out], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), 'filter_result.xlsx')
}
const exportXls = (items: any[]) => exportXlsx(items)
const handleExport = () => {
  const src = selected.value.length ? selected.value : filteredRows.value
  if (!src.length) return ElMessage.warning('没有可导出的数据')
  if (exportFmt.value === 'txt') exportTxt(src)
  else if (exportFmt.value === 'vcf') exportVcf(src)
  else if (exportFmt.value === 'xls') exportXls(src)
  else exportXlsx(src)
}

const onRefCountryChange = () => { refSel.cityName = ''; refSel.areaCode = ''; refSel.rangeKey = '' }
const onRefCityChange = () => { refSel.areaCode = ''; refSel.rangeKey = '' }
const onRefAreaChange = () => { refSel.rangeKey = '' }
const addRange = () => {
  const c = reference.countries.find((x: any) => x.code === refSel.countryCode)
  const city = refCities.value.find((x: any) => x.name === refSel.cityName)
  const a = refAreaCodes.value.find((x: any) => String(x.area_code || '') === String(refSel.areaCode || ''))
  const r = refRanges.value.find((x: any) => x.key === refSel.rangeKey)
  if (!c || !city || !a || !r) return
  ranges.value.push({ country_code: c.code, area_code: a.area_code || '', operator: a.operator || '', start: r.start, end: r.end })
}
const clearRanges = () => (ranges.value = [])
const removeRange = (idx: number) => ranges.value.splice(idx, 1)

onMounted(async () => {
  try {
    const res = await http.get('/data-filter/reference')
    reference.countries = res.data?.countries || []
    if (reference.countries.length) {
      refSel.countryCode = reference.countries[0].code
      refSel.cityName = reference.countries[0]?.cities?.[0]?.name || ''
      const ac = reference.countries[0]?.cities?.[0]?.area_codes?.[0]?.area_code
      refSel.areaCode = ac ?? ''
      refSel.rangeKey = '0'
    }
  } finally {
    applyFilters()
  }
})
</script>

<style scoped>
.page-container { padding: 24px; background-color: #f5f7fa; min-height: calc(100vh - 64px); }
.page-header { margin-bottom: 12px; }
.page-header h2 { margin: 0; font-size: 20px; font-weight: 600; color: #1f2937; }
.top-card, .table-card, .bottom-card { border-radius: 8px; border: 1px solid #e5e7eb; margin-bottom: 12px; }
.top-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.top-left, .top-right { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; }
.label { font-weight: 600; color: #374151; }
.progress-text { color: #6b7280; font-size: 13px; }
.sub-row { margin-top: 12px; display: flex; align-items: flex-end; gap: 12px; flex-wrap: wrap; }
.inline-field { display: flex; flex-direction: column; gap: 6px; }
.field-label { font-size: 12px; color: #6b7280; }
.range-list { margin-top: 12px; width: 100%; }
.pagination-footer { margin-top: 12px; display: flex; justify-content: space-between; align-items: center; }
.total-text { font-size: 14px; color: #6b7280; }
.yn.yes { color: #2563eb; }
.yn.no { color: #6b7280; }
.bottom-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.bottom-left, .bottom-right { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; }
.bottom-title { font-weight: 600; color: #374151; }
.bottom-field { display: flex; align-items: center; gap: 6px; }
.bottom-label { font-size: 12px; color: #6b7280; white-space: nowrap; }
</style>
