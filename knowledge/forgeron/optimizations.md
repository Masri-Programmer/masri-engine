# Forgeron Architecture Knowledge

## Optimizations & Pitfalls

### DedicatedBelongsToMany Relation
**Issue**: The custom relation `DedicatedBelongsToMany` in Forgeron has an inefficiency where the `match()` method re-executes the pivot query even if `get()` (eager loading) has already fetched the results. This leads to duplicate database queries during eager loading.

**Optimization**:
- A caching mechanism was implemented in `DedicatedBelongsToMany.php` within the `get()` method to store pivot results in `$this->pivotResults`.
- The `match()` method now checks `$this->pivotResults` before executing a new query.

**Action for Future Agents**:
- **Do not revert this optimization.**
- When working with custom relations in Forgeron, be aware of potentially non-standard Eloquent behavior.

### HasRolesAndPermissions Trait
**Issue**: The method `getAssignedRolesAttribute` performed a database query for the 'guest' role on *every* request, even for logged-in users, to ensure the role is present in the collection.

**Optimization**:
- A static cache `Role::getCachedRole($ucid)` was implemented in `Role.php`.
- `HasRolesAndPermissions` now utilizes this cache to avoid redundant DB queries for the guest role.
