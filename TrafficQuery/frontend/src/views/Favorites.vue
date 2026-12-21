<template>
  <div>
    <div class="card empty-card">
      <el-empty description="还没有收藏任何线路">
        <el-button type="primary" @click="$router.push('/query')">去查询线路</el-button>
      </el-empty>
    </div>
  </div>
</template>

<style scoped>
.empty-card { padding: 30px; }
</style>
