<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'

const data = ref<any>(null)
const loading = ref(true)

onMounted(async () => {
  const res = await adminApi.getFinance()
  if (res.ok) data.value = res.data
  loading.value = false
})
</script>

<template>
  <div class="finance-page" v-loading="loading">
    <div class="page-head">
      <div>
        <h2>财务统计</h2>
        <p>只统计已确认收款、有效兑换码和未取消订单。</p>
      </div>
    </div>
    <template v-if="data">
      <div class="finance-stat-grid">
        <div v-for="item in [
          { label: '已收款', value: '$' + (data.totals.revenue_paid || 0), accent: '#67C23A' },
          { label: 'Stripe 已收', value: '$' + (data.totals.stripe_paid || 0), accent: '#409EFF' },
          { label: '现金/兑换码已收', value: '$' + (data.totals.cash_paid || 0), accent: '#909399' },
          { label: '退款金额', value: '$' + (data.totals.refunded_amount || 0), accent: '#F56C6C' },
          { label: '待收现金', value: '$' + (data.totals.cash_due || 0), accent: '#E6A23C' },
          { label: '兑换码抵扣', value: '$' + (data.totals.redeem_offset || 0), accent: '#8B5CF6' },
          { label: '周卡收入', value: '$' + (data.totals.weekly_revenue || 0), accent: '#409EFF' },
          { label: '总折扣', value: '$' + (data.totals.total_discount || 0), accent: '#F56C6C' },
        ]" :key="item.label" class="finance-stat-card" :style="{ '--accent': item.accent }">
          <div class="finance-stat-label"><span class="finance-dot"></span>{{ item.label }}</div>
          <div class="finance-stat-value" :style="{ color: item.accent }">{{ item.value }}</div>
        </div>
      </div>

      <el-row :gutter="16">
        <el-col :span="12">
          <el-card header="按支付方式">
            <el-table :data="data.byMethod" size="small" stripe>
              <el-table-column prop="pay_method" label="方式" />
              <el-table-column prop="count" label="笔数" />
              <el-table-column label="金额"><template #default="{ row }">${{ row.amount }}</template></el-table-column>
            </el-table>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card header="待收现金清单">
            <el-table :data="data.cashDue" size="small" stripe>
              <el-table-column prop="order_no" label="订单" width="140" />
              <el-table-column prop="customer_name" label="客户" width="80" />
              <el-table-column label="金额" width="80"><template #default="{ row }">${{ row.amount }}</template></el-table-column>
              <el-table-column prop="suburb" label="区域" />
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<style scoped>
.finance-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-head h2 {
  margin: 0 0 6px;
}

.page-head p {
  margin: 0;
  font-size: 13px;
}

.finance-stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 2px;
}

@media (max-width: 1200px) {
  .finance-stat-grid { grid-template-columns: repeat(2, 1fr); }
}

.finance-stat-card {
  border: 1px solid var(--line);
  border-radius: var(--r-lg);
  padding: 18px;
  min-height: 88px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 18px;
  position: relative;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: var(--shadow-xs);
  overflow: hidden;
  transition: transform var(--motion) var(--ease-out), box-shadow var(--motion), border-color var(--motion);
}

.finance-stat-card::after {
  content: '';
  position: absolute;
  inset: 0;
  background: color-mix(in srgb, var(--accent) 4%, transparent);
  opacity: 0;
  pointer-events: none;
  transition: opacity var(--motion);
}

.finance-stat-card:hover {
  transform: translateY(-2px);
  border-color: var(--gray-300);
  box-shadow: var(--shadow-sm);
}

.finance-stat-card:hover::after { opacity: 1; }

.finance-stat-value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0;
  position: relative;
  z-index: 1;
}

.finance-stat-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
  position: relative;
  z-index: 1;
}

.finance-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent) 12%, transparent);
}
</style>
