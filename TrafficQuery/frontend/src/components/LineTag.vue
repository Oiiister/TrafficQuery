<template>
  <span class="line-tag" :style="{ background: color + '1a', color }">{{ name }}</span>
</template>

<script setup>
defineProps({
  name: { type: String, required: true },
  color: { type: String, default: '#1677ff' },
})
</script>
