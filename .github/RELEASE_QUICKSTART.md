# Quick Start: Creating Your First Release

This is a simplified guide to creating releases. For full details, see `RELEASING.md`.

## Setup (One-time)

1. Update your GitHub username in these files:
   - `pyproject.toml` (lines 29-31)
   - `README.md` (badge URLs)
   - `CHANGELOG.md` (comparison links)

## Creating a Release

### Step 1: Update Version

Edit `src/surya_siddhanta/__init__.py`:

```python
__version__ = "0.2.0"  # Change this
```

### Step 2: Update Changelog

Edit `CHANGELOG.md` and move changes from `[Unreleased]` to a new version section:

```markdown
## [0.2.0] - 2024-01-20

### Added

- New feature X

### Fixed

- Bug Y
```

### Step 3: Commit and Tag

```bash
# Commit changes
git add src/surya_siddhanta/__init__.py CHANGELOG.md
git commit -m "Bump version to 0.2.0"
git push

# Create and push tag
git tag -a v0.2.0 -m "Release version 0.2.0"
git push origin v0.2.0
```

### Step 4: Wait for GitHub Actions

Go to: https://github.com/kiranojhanp/surya-siddanta/actions

The workflow will:

- ✅ Run tests (5-10 minutes)
- ✅ Build packages
- ✅ Create GitHub release
- ✅ Upload wheel and tarball

### Step 5: Verify

Check your release at:
https://github.com/kiranojhanp/surya-siddanta/releases

## Version Numbers

Use [Semantic Versioning](https://semver.org/):

- `v1.0.0` - Major release (breaking changes)
- `v0.2.0` - Minor release (new features)
- `v0.1.1` - Patch release (bug fixes)

### Pre-releases

For testing:

- `v0.2.0-alpha.1` - Alpha
- `v0.2.0-beta.1` - Beta
- `v0.2.0-rc.1` - Release candidate

## Common Issues

### Tests Failed?

Fix the tests, then create a new tag with the next patch version.

### Wrong Tag?

Delete and recreate:

```bash
git tag -d v0.2.0
git push origin :refs/tags/v0.2.0
git tag -a v0.2.0 -m "Release version 0.2.0"
git push origin v0.2.0
```

## That's It!

Your release is now published on GitHub with downloadable wheel and tarball files.

For more details, see:

- `RELEASING.md` - Full release process
- `.github/RELEASE_SETUP.md` - Technical details
