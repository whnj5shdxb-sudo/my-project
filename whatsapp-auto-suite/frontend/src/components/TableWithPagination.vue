<template>
  <div>
    <el-table :data="tableData" stripe border>
      <el-table-column prop="id" label="ID" sortable />
      <el-table-column prop="name" label="姓名" />
      <el-table-column prop="status" label="状态" />
    </el-table>
    <el-pagination layout="prev, pager, next" :total="total" @current-change="handlePageChange" />
  </div>
</template>

<script>
export default {
  name: 'TableWithPagination',
  props: ['tableData', 'total'],
  methods: {
    handlePageChange(page) {
      this.$emit('page-change', page)
    }
  }
}
</script>
