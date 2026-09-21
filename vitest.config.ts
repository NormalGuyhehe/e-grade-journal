import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'happy-dom', // Эмуляция браузера
    globals: true, // Чтобы не импортировать describe, it, expect
    include: ['src/ts/**/*.test.ts'],
  },
});