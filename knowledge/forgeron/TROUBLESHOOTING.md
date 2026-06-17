# Forgeron Technical Guide: Troubleshooting (Agent Version)

A collection of common issues and their solutions for AI Agents working on Forgeron.

## 1. Backend Issues

### Symptom: "Attribute not showing in form/list"
- **Check**: The `Configuration` class (`app/Forgeron/Configurations/...`).
- **Solution**: Ensure `.editable()` (for forms) or `.listed()` (for lists) is called on the attribute.
- **Hint**: Check the `REFACTOR_MODE` - it might be rendered but invisible due to a missing CSS class.

### Symptom: "Validation rules not applying"
- **Check**: The `rules()` method in `Configuration`.
- **Solution**: Forgeron automatically generates rules from column types, but explicit rules always override. Ensure your rule doesn't conflict with the DB schema.

### Symptom: "Permission Denied (403)"
- **Check**: `ModelPolicy` or the specific Resource Policy.
- **Solution**: Permissions are additive. Check if the permission `resource.action` (e.g. `product.update`) exists in the `permissions` table. If using `tech` role, you should have access to everything.

## 2. Frontend Issues

### Symptom: "Component not found: Form/Something.vue"
- **Check**: The structure hierarchy.
- **Solution**: Ensure the file exists in `resources/js/structures/{active}/components/Form/Something.vue` or it has a fallback in `structures/forgeron/`.
- **Hint**: Case Sensitivity! Linux filesystems are case-sensitive. `form/input.vue` != `Form/Input.vue`.

### Symptom: "Value updates in form but not in the display"
- **Check**: Cache synchronization.
- **Solution**: Ensure you are using `updateAttribute` from `useResource`. This triggers the cache update which `ResourceDisplay` listens to.

## 3. Agent-Specific "Safety" Checks
- **Migration Sync**: After changing a `Definition` field name, you MUST create a migration. Forgeron does NOT auto-migrate your database.
- **Transpilation**: If you change `.vue` files, you might need to wait for `vite` to recompile or (if not in dev mode) run `npm run build`.
- **Translations**: If a label shows up as `models.user.attributes.name`, the translation is missing in `lang/{locale}/models.php`.
