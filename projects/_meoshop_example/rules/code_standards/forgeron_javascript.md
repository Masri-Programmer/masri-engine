# Rule: Forgeron JavaScript Standards

Forgeron-specific JavaScript/Vue.js standards and conventions.

See @javascript.md for general JavaScript/Vue.js standards.

## Resource System

### useResource Composable
- **Primary State Manager** for Forgeron resources.
- Provides: `resourceType`, `meta`, `config`, `attributes`, `adjustments`.
- Automatic caching via `useResourceCache`.

### Example
```javascript
import useResource from '@forgeron/composables/useResource.js'

const { resourceType, meta, config } = useResource(props.models)
```

### Other Composables
- `useResourceParams` - Parameter management for resources.
- `useResourceForm` - Form-specific logic (wraps `useResource`).
- `useRoutes` - Area-aware routing (`areaRoute` function).

## Forms

### ResourceForm Component
- Central form component: `ResourceForm.vue`.
- Uses `FormField` as wrapper for all input types.
- Automatic generation based on `meta.form.sections`.

### Form Elements
Forgeron uses specialized form elements in `components/Elements/Form/`:
- `TextInput.vue` - Text inputs
- `TextArea.vue` - Multi-line text inputs
- `Select.vue` - Dropdown selection
- `Multiselect.vue` - Multi-select
- `Checkbox.vue` - Single checkbox
- `Checkboxes.vue` - Checkbox groups
- `Toggle.vue` - Toggle switch
- `DatePicker.vue` - Date picker
- `MediaUpload.vue` - Media upload
- `ModelSelect.vue` - Resource selection
- `Translatable.vue` - Translatable fields

### Validation
- **Client-side**: Validation via `meta.form.required` and `configurations.rules`.
- **Server-side**: Laravel validation (always in addition!).
- Error messages from the server are automatically displayed.

### Example
```vue
<template>
  <ResourceForm
    :resource="model"
    :errors="errors"
    @update:attribute="handleUpdate"
  />
</template>

<script setup>
import ResourceForm from '@forgeron/components/Resources/ResourceForm.vue'

const props = defineProps({
  model: { type: Object, required: true },
  errors: { type: Object, default: () => ({}) }
})
</script>
```

## Resource Collections

### ResourceCollection Component
- Central component for list views.
- Automatic rendering based on `meta.config`.
- Supports pagination, filtering, sorting.

### Example
```vue
<template>
  <ResourceCollection
    :resources="models"
    :config="{ pagination: false }"
    @add-toast="addToast"
  />
</template>
```

## API Calls

### Axios Configuration
- Use central Axios instance with interceptors.
- Base URL and headers are pre-configured.
- Inertia.js Router for default CRUD operations.

### Inertia Router
```javascript
import { router } from '@imports'

// POST Request
router.post(areaRoute('users.store'), formData)

// PATCH Request
router.patch(areaRoute('users.update', { id: userId }), formData)

// DELETE Request
router.delete(areaRoute('users.destroy', { id: userId }))
```

### Error Handling
- **Interceptors**: Central error handling in Axios interceptors.
- **User Feedback**: Toast notifications for errors.
- **Logging**: Console logging for debugging.

## State Management

### Composables instead of Vuex
- Forgeron uses Composables for state management.
- No global Vuex/Pinia store.
- Resource cache for global synchronization.

### Resource Cache
- Automatic caching via `useResourceCache`.
- Changes are synchronized app-wide.
- Example: User update in a modal also updates the background list.

## Component Patterns

### Page Structure
Standard pattern for Resource Pages (in `Pages/Models/`):
- `Index.vue` - List view
- `Create.vue` - Create form
- `Edit.vue` - Edit form
- `Show.vue` - Detail view
- `BulkEdit.vue` - Bulk editing

**IMPORTANT**: Files are named exactly `Index.vue`, `Create.vue`, etc. — **NOT** `ResourceIndex.vue` or `UserIndex.vue`!

### Naming
- **Pages**: `Index.vue`, `Create.vue`, `Edit.vue`, `Show.vue` (always the same, independent of the resource).
- **Shared Components**: Descriptive name (e.g., `ResourceCollection.vue`, `FilterMenu.vue`).

### Component Hierarchy
Forgeron uses a structure hierarchy with fallbacks:
```
Structure (e.g., Shop) → Base Structure (e.g., Admin) → Forgeron (Core)
```

## Routing

### areaRoute Function
- **Context-Aware**: Automatically prepends the current Area (e.g., `admin.`, `shop.`).
- **Usage**: `areaRoute('users.edit', { id: 1 })` → `/admin/users/1/edit`

### Example
```javascript
import { areaRoute } from '@imports'

// Navigates to admin.users.edit or shop.users.edit (depending on context)
router.visit(areaRoute('users.edit', { id: userId }))
```

## Best Practices

### No Direct Props Mutation
- **NEVER** mutate `props.resource` directly.
- Always use `updateAttribute` or `updateRelation` from Composables.

### Refactor Mode
- In `.env`: `REFACTOR_MODE=true` shows errors instead of silent failures.
- Use when debugging missing components.

### Lazy Loading
- Resource components are lazy-loaded via the structure hierarchy.
- In case of issues: check `element` definition in backend `Configuration`.

## See also

- @javascript.md - General JavaScript/Vue.js Standards
- @../../knowledge/forgeron/FRONTEND_STATE.md - Forgeron Frontend State Management
- @../../knowledge/forgeron/CORE_CONCEPTS.md - Forgeron Core Concepts
- @../../knowledge/forgeron/architecture.md - Forgeron Architecture
