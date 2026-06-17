# Rule: Forgeron PHP Standards

Forgeron-specific PHP standards and conventions.

See @php.md for general PHP/Laravel standards.

## Resource Controllers

### Base Controller
- All Forgeron Resource Controllers should extend `Forgeron\Http\Controllers\ResourceController`.
- The Base Controller provides default CRUD operations.

### Resource Methods
Standard methods that should be implemented:
- `index()` - List all resources
- `create()` - Form for creation
- `store()` - Save a new resource
- `show($id)` - View a single resource
- `edit($id)` - Form for editing
- `update($id)` - Update resource
- `destroy($id)` - Delete resource

### Custom Actions
- Implement Custom Actions as separate methods.
- Route names follow the pattern: `resource.action` (e.g., `users.activate`).

## Validation

### Form Requests
- ALWAYS delegate validation to Form Request classes.
- Store Form Requests in `app/Http/Requests/`.
- Naming: `{Action}{Resource}Request` (e.g., `StoreUserRequest`, `UpdateOrderRequest`).

### Forgeron Validation Rules
Forgeron provides its own validation rules:
- See Forgeron documentation for available rules.
- Store custom rules in `app/Rules/`.

## Models & Relationships

### Forgeron Model Traits
- Use Forgeron-specific traits where available.
- Examples: `HasResources`, `HasMedia`, `Sortable`.

### Relationships
- Forgeron extends Eloquent relationships.
- Use Forgeron relationship methods for extended functionality.

## API Resources

### Transformers
- Use API Resources for data transformation.
- Store resources in `app/Http/Resources/`.
- Naming: `{Resource}Resource` (e.g., `UserResource`, `OrderResource`).

### Collections
- For lists: `{Resource}Collection` (e.g., `UserCollection`).
- Collections extend `Illuminate\Http\Resources\ResourceCollection`.

## Permissions & Policies

### Policies
- Store policies in `app/Policies/`.
- Naming: `{Resource}Policy` (e.g., `UserPolicy`, `OrderPolicy`).
- Standard methods: `viewAny`, `view`, `create`, `update`, `delete`, `restore`, `forceDelete`.

### Gates
- Use gates for complex permissions.
- Register in `AuthServiceProvider`.

## See also

- @php.md - General PHP/Laravel Standards
- @../../skills/git_standards/SKILL.md - Git Standards for Forgeron
- @../../knowledge/forgeron/ - Forgeron Knowledge Base
