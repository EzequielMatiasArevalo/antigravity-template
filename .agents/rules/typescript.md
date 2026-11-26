---
trigger: glob
globs: "**/*.ts, **/*.tsx, **/*.js, **/*.jsx, **/*.mjs, **/package.json, **/tsconfig.json"
---

# TypeScript / Node rules

- **Package manager**: the lockfile decides (`pnpm-lock.yaml` → `pnpm`, `yarn.lock` → `yarn`,
  `bun.lockb` / `bun.lock` → `bun`, `package-lock.json` → `npm`). Never mix package managers or
  hand-edit lockfiles.
- **Type safety**: `strict: true`; avoid `any` (use `unknown` + narrowing or generics); avoid
  non-null `!` without an inline justification. Validate external inputs at API/IO boundaries
  (`zod`, `valibot`, or TypeBox).
- **Quality gate**: run the repo's scripts (`<pm> run lint`, `<pm> run typecheck`, `<pm> test`)
  covering `tsc --noEmit`, ESLint/Biome, Prettier, and Vitest/Jest.
- **Runtime hygiene**: explicit return types on exported APIs; handle all async rejections (no
  floating promises); propagate `AbortSignal` on network/IO calls; never leak server secrets into
  `NEXT_PUBLIC_*` / `VITE_*` client bundles.
- **Dependencies**: justify new runtime packages; keep build/test tools in `devDependencies`.
