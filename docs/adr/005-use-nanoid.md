# ADR 005: Use nanoid for Short Code Generation

## Status
Accepted

## Context
We need to generate short, URL-safe codes for the URL shortener. Requirements:
- URL-safe characters (no confusing chars like 0/O, 1/l)
- Collision-resistant
- Short length (8-10 characters)
- Fast generation

## Decision
We will use **nanoid** for short code generation.

## Consequences
### Positive
- URL-safe by default (uses [A-Za-z0-9_-])
- Cryptographically secure random generation
- Configurable length and alphabet
- Very small (130 bytes gzipped)
- Fast and no dependencies
- Used by major projects (React, Redux, etc.)

### Negative
- External dependency (though minimal)
- Need to handle collisions (check database)

## Alternatives Considered
- **UUID**: Too long (36 chars), not URL-friendly
- **Base62 encoding of integers**: Predictable, security risk
- **Custom random string**: More code to maintain, easy to get wrong
- **Hash-based (MD5/SHA)**: Overkill, longer codes