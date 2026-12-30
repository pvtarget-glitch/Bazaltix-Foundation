<template>
  <button class="bz-button" type="button" :class="{ 'bz-primary': primary }">
    <slot />
  </button>
</template>

<script setup lang="ts">
defineProps<{ primary?: boolean }>()
</script>
