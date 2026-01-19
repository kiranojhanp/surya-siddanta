# Release Workflow Setup

## Overview

This project now has a complete automated release workflow that triggers when version tags are pushed to the repository.

## Files Created

### 1. `.github/workflows/release.yml`

Main release workflow that:

- Runs tests on Python 3.8-3.12
- Builds distribution packages (wheel + source tarball)
- Creates GitHub Release with auto-generated changelog
- Uploads build artifacts to the release

**Note:** PyPI publishing is currently disabled.

### 2. `.github/workflows/ci.yml`

Continuous Integration workflow that:

- Runs on every push and pull request
- Tests on Python 3.8-3.12
- Runs linting (ruff, black, isort)
- Uploads coverage reports

### 3. `pyproject.toml`

Modern Python package configuration with:

- Project metadata
- Build system configuration
- Version management via `__version__` attribute
- Python 3.8+ compatibility

### 4. `CHANGELOG.md`

Changelog template following Keep a Changelog format

### 5. `RELEASING.md`

Complete guide for creating releases

### 6. Updated `src/surya_siddhanta/__init__.py`

Added `__version__ = "0.1.0"` for version tracking

### 7. Updated `README.md`

Added CI and Release workflow badges

## How to Create a Release

### Quick Start

```bash
# 1. Update version in src/surya_siddhanta/__init__.py
__version__ = "0.2.0"

# 2. Update CHANGELOG.md with changes

# 3. Commit and push
git add .
git commit -m "Bump version to 0.2.0"
git push

# 4. Create and push tag
git tag -a v0.2.0 -m "Release version 0.2.0"
git push origin v0.2.0
```

That's it! GitHub Actions will automatically:

- ✅ Run all tests
- ✅ Build packages (wheel and source tarball)
- ✅ Create GitHub release with changelog
- ✅ Upload artifacts to the release

## Configuration Required

### Update URLs in Files

Replace `USERNAME` with your GitHub username in:

- `pyproject.toml` (lines 29-31)
- `README.md` (badge URLs)
- `CHANGELOG.md` (comparison links)
- `RELEASING.md` (documentation links)

### Optional: PyPI Publishing

PyPI publishing is currently disabled. To enable it in the future, see the "Enabling PyPI Publishing" section in `RELEASING.md`.

## Workflow Features

### Release Workflow

- **Trigger**: Push tags matching `v*.*.*` (e.g., v1.0.0, v0.2.1)
- **Pre-release detection**: Automatically marks alpha/beta/rc as pre-release
- **Auto-changelog**: Generates changelog from git commits
- **Multi-Python testing**: Tests on 5 Python versions
- **Artifact uploads**: Both wheel and source tarball attached to release

### CI Workflow

- **Trigger**: Push/PR to main or develop branches
- **Code quality**: Runs black, isort, ruff
- **Coverage**: Uploads to Codecov (optional)
- **Fast feedback**: Parallel testing on all Python versions

## Version Numbering

Follow [Semantic Versioning](https://semver.org/):

- **Major** (v1.0.0): Breaking changes
- **Minor** (v0.2.0): New features, backward compatible
- **Patch** (v0.1.1): Bug fixes

### Pre-releases

- Alpha: `v0.2.0-alpha.1`
- Beta: `v0.2.0-beta.1`
- RC: `v0.2.0-rc.1`

## Testing the Workflow

To test the release workflow:

1. Create a test tag:
   ```bash
   git tag -a v0.1.0-test.1 -m "Test release"
   git push origin v0.1.0-test.1
   ```
2. Monitor: https://github.com/kiranojhanp/surya-siddanta/actions
3. Delete test release and tag when done

## Troubleshooting

See `RELEASING.md` for detailed troubleshooting steps including:

- Failed tests
- Wrong version tagged
- Manual release process

## Next Steps

1. Update USERNAME placeholders in all files with your GitHub username
2. Test the workflow with a pre-release tag
3. Create your first real release!

## Example Release Flow

```bash
# Start new feature work
git checkout -b feature/new-calculation

# Make changes, commit
git commit -m "Add new calculation method"

# Merge to main
git checkout main
git merge feature/new-calculation

# Update version and changelog
vim src/surya_siddhanta/__init__.py  # Change to 0.2.0
vim CHANGELOG.md                      # Document changes

# Commit version bump
git commit -am "Bump version to 0.2.0"
git push

# Tag and release
git tag -a v0.2.0 -m "Release 0.2.0: Add new calculation method"
git push origin v0.2.0

# Wait for GitHub Actions to complete
# Check: https://github.com/USERNAME/surya-siddanta/releases
```

The release will be live in 5-10 minutes!
