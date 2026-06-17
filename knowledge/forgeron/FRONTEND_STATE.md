# Forgeron Technical Guide: Frontend State Management

This guide explains how the logic layer (`Composables`) manages data and interactions.

## 1. The Core: `useResource.js`
This is the primary state manager for any Forgeron resource.

### Data Access Lifecycle
1. **Initialization**: Detects if the passed object is a Forgeron resource (`isResource`).
2. **Caching**: Automatically adds the resource to the `resourceCache` (managed by `useResourceCache`).
3. **Reactivity**: Uses Vue `ref` to make the resource data reactive.

### Key Logic: `updateAttribute`
- **Logic**: It doesn't just locally update the object; it checks if the attribute is part of a `media` collection or a `relation`.
- **Sync**: It syncs with the cache to ensure that changes are reflected across the entire application (e.g., updating a user in a modal also updates the user in the background list).

## 2. Form Handling: `useResourceForm.js`
Wraps `useResource` with form-specific logic.

### `getFormState()`
This is the most critical function. It:
1. Iterates through all `attributes`.
2. Checks `enabledControls` (if used).
3. Returns a flat object ready for a `POST`/`PATCH` request.
4. Handles the `_id` suffix for relations automatically.

## 3. Routing: `useRoutes.js`
Provides the `areaRoute` function.
- **Context Awareness**: It prepends the current area (e.g., `admin.`, `shop.`) to the route name based on the current URL or configuration.
- **Usage**: `areaRoute('users.edit', { id: 1 })` might resolve to `/admin/users/1/edit`.

## 4. Agent Guidelines for Frontend Changes
- **No Direct Props Mutation**: Never mutate `props.resource` directly. Always use the `updateAttribute` or `updateRelation` functions from the composables.
- **Refactor Mode**: In `.env`, `REFACTOR_MODE=true` will cause the dynamic component loader to show errors instead of failing silently. Use this when debugging missing components.
- **Lazy Loading**: Resource components are lazy-loaded via the structure hierarchy. If a component isn't loading, check the `element` definition in the backend `Configuration`.
