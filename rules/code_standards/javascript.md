# Rule: JavaScript Code Standards

## Vue.js 3 Composition API

This project uses Vue.js 3 with Composition API as the standard.

## Naming Conventions

- **Components**: `PascalCase` (e.g., `UserProfile.vue`, `OrderList.vue`)
- **Composables**: `camelCase`, prefix `use` (e.g., `useAuth.js`, `useResourceTable.js`)
- **Variables**: `camelCase` (e.g., `userName`, `orderTotal`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `API_BASE_URL`, `MAX_RETRIES`)
- **Functions**: `camelCase`, descriptive (e.g., `fetchUserData()`, `calculateTotal()`)

## Vue.js Best Practices

### Component Structure
```vue
<script setup>
// 1. Imports
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

// 2. Props & Emits
const props = defineProps({...})
const emit = defineEmits([...])

// 3. Composables
const router = useRouter()

// 4. Reactive State
const state = ref(...)

// 5. Computed Properties
const computed = computed(...)

// 6. Methods
function method() {...}

// 7. Lifecycle Hooks
onMounted(() => {...})
</script>

<template>
  <!-- Template -->
</template>

<style scoped>
/* Styles */
</style>
```

### Reactivity
- Use `ref()` for primitive values
- Use `reactive()` for objects (sparingly, `ref()` is often preferred)
- Do not destructure reactive objects without `toRefs()`

### Composables
- Extract reusable logic into Composables
- Store composables in `composables/`
- Wrap return values as an object using `toRefs()`

## Code Quality

### Comments
- **Language**: English (ALWAYS)
- **JSDoc**: For complex functions/composables
- **Inline Comments**: Only if code is not self-explanatory

### Type Safety
- Use TypeScript where possible (or JSDoc for type hints)
- Explicitly define PropTypes

### Error Handling
- Use try-catch for async operations
- Display user-friendly error messages

## Formatting

- **Indentation**: 2 Spaces
- **Quotes**: Single Quotes (`'`) for strings
- **Semicolons**: Optional, but consistent (project uses no semicolons)
- **Line Length**: Max. 100 characters

## See also

- @php.md - PHP/Laravel Standards
- @git.md - Git Commit Standards
- Project-specific code standards may exist in `projects/{name}/rules/code_standards/`
