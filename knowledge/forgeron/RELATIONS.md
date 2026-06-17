# Forgeron Technical Guide: Relations

This guide explains how Forgeron handles Eloquent relationships and maps them to the frontend.

## 1. Defining Relations (Backend)
Relations are defined in the `Definition` class but controlled in the `Configuration`.

### Supported Types
- **`belongs-to`**: Simple foreign key relationship.
- **`collection`**: `has-many` or `belongs-to-many` relationships.
- **`relation`**: Generic term for any linked resource.

### Configuration Example
```php
'portal' => Relation::make('portal', 'portals')
    ->editable()
    ->get(),

'users' => BelongsToMany::make('users', 'users')
    ->editable()
    ->get(),
```

## 2. Technical Mapping (The Metadata Bridge)
When `ResourceSchema::relations()` is called, Forgeron:
1. Scans the `$attributes` array.
2. Filters for types `relation`, `belongs-to`, `collection`.
3. Returns a map of `name => resourceType`.

### `HasRelations` Trait Functions
- `getRelationInfo()`: Returns a comprehensive array with `resourceType`, `relationType`, `relatedKey`, and `relatedName`.
- `getRelatedKey($name)`: Resolves the foreign key (e.g., `portal_id`).
- `getRelatedName($name)`: Resolves the "inverse" name for pivot tables.

## 3. Frontend Consumption
The frontend receives relations in two places:
1. **`data.attributes`**: Contains IDs (e.g., `portal_id: 1`).
2. **`data.relations`**: Contains object representation (e.g., `portal: { id: 1, title: "My Portal" }`).

### Updating Relations in Vue
Use the `useResource` composable:
```javascript
const { updateRelation } = useResource(props.resource);

// Updates both the object and the underlying _id attribute
updateRelation('portal', { id: 2, title: 'New Portal' });
```

## 4. Pitfalls for Agents
- **Metadata Sync**: If you add a relation to the code, ensure the `resourceType` correctly matches the target schema's `$model` type.
- **Naming Conventions**: Forgeron expects relationship names to be camelCase in the Model but often uses snake_case in the metadata. Always check the Model first.
- **Pivot Tables**: If a relationship is `belongs-to-many`, the `updateRelation` function handles the array of IDs automatically if the attribute type is set to `collection`.
