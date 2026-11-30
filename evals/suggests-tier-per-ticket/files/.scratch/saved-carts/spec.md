# Saved carts

## Problem
A shopper who leaves the site loses the cart they built.

## Solution
A signed-in shopper can save the current cart under a name, see their saved carts, and restore one.

## User stories
1. As a signed-in shopper, I want to save my cart under a name, so that I can come back to it.
2. As a signed-in shopper, I want to list my saved carts, so that I can pick one.
3. As a signed-in shopper, I want to restore a saved cart, so that I can check out later.
4. As a shopper, I want nobody else to see or restore my saved carts.
5. As a shopper with no saved carts, I want the empty list to say "No saved carts yet".

## Implementation decisions
- A new `saved_carts` table owned by the user, added by a migration.
- The saved-cart API checks ownership through the existing permission module in `src/auth`, with a new `savedCart:read` and `savedCart:restore` permission.
- Restoring replaces the current cart. It does not merge.

## Testing decisions
- Seam: the HTTP API for saved carts. Prior art: the wishlist API tests.
- Tier: critical for the migration and the permission check, standard for the rest, minor for the empty-state copy.

## Out of scope
- Sharing a saved cart with another user.
- Saved carts for signed-out shoppers.
