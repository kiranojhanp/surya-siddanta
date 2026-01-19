# Release Process

This document describes how to create a new release of Surya Siddhanta.

## Prerequisites

- Write access to the repository
- GitHub account with proper permissions

**Note:** PyPI publishing is currently disabled. This workflow only creates GitHub releases.

## Release Steps

### 1. Update Version Number

Edit `src/surya_siddhanta/__init__.py` and update the `__version__` variable:

```python
__version__ = "0.2.0"  # Update to your new version
```

### 2. Update CHANGELOG.md

Move items from `[Unreleased]` to a new version section:

```markdown
## [0.2.0] - 2024-01-20

### Added

- New feature X
- New feature Y

### Fixed

- Bug fix Z
```

Update the links at the bottom:

```markdown
[Unreleased]: https://github.com/kiranojhanp/surya-siddanta/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/kiranojhanp/surya-siddanta/compare/v0.1.0...v0.2.0
```

### 3. Commit Changes

```bash
git add src/surya_siddhanta/__init__.py CHANGELOG.md
git commit -m "Bump version to 0.2.0"
git push origin main
```

### 4. Create and Push Tag

```bash
# Create an annotated tag
git tag -a v0.2.0 -m "Release version 0.2.0"

# Push the tag
git push origin v0.2.0
```

### 5. Automatic Release Process

Once you push the tag, GitHub Actions will automatically:

1. **Run Tests** - Execute test suite on Python 3.8-3.12
2. **Build Package** - Create wheel and source distribution
3. **Create Release** - Generate GitHub release with changelog and attach build artifacts

You can monitor the progress at:
https://github.com/kiranojhanp/surya-siddanta/actions

### 6. Verify Release

After the workflow completes:

1. Check the [Releases page](https://github.com/kiranojhanp/surya-siddanta/releases)
2. Download and test the wheel or tarball:
   ```bash
   pip install surya_siddhanta-0.2.0-py3-none-any.whl
   ```

## Version Numbering

This project follows [Semantic Versioning](https://semver.org/):

- **MAJOR** version (X.0.0): Incompatible API changes
- **MINOR** version (0.X.0): New functionality, backward compatible
- **PATCH** version (0.0.X): Bug fixes, backward compatible

### Pre-release versions

For alpha, beta, or release candidates:

```bash
git tag -a v0.2.0-alpha.1 -m "Alpha release 0.2.0-alpha.1"
git tag -a v0.2.0-beta.1 -m "Beta release 0.2.0-beta.1"
git tag -a v0.2.0-rc.1 -m "Release candidate 0.2.0-rc.1"
```

Pre-release tags will be marked as "pre-release" on GitHub automatically.

## Troubleshooting

### Failed Tests

If tests fail, the release will not be created. Fix the tests and create a new tag.

### Wrong Version Tagged

If you tagged the wrong commit:

```bash
# Delete local tag
git tag -d v0.2.0

# Delete remote tag
git push origin :refs/tags/v0.2.0

# Create correct tag
git tag -a v0.2.0 -m "Release version 0.2.0"
git push origin v0.2.0
```

**Note:** Deleting a tag after release is created requires manual cleanup of the GitHub release.

## Enabling PyPI Publishing (Optional)

If you want to publish to PyPI in the future, you'll need to:

1. Add the `publish-pypi` job back to `.github/workflows/release.yml`
2. Configure GitHub secrets (see below)

### GitHub Secrets Configuration

To enable PyPI publishing, add these secrets to your repository:

1. Go to repository Settings → Secrets and variables → Actions
2. Click "New repository secret"
3. Add:
   - Name: `PYPI_API_TOKEN`
   - Value: Your PyPI API token (starts with `pypi-`)

To create a PyPI API token:

1. Go to https://pypi.org/manage/account/token/
2. Click "Add API token"
3. Set scope to "Entire account" or specific project
4. Copy the token (you won't see it again)

## Manual Release (if needed)

If automatic release fails, you can create a release manually:

```bash
# Build the package
python -m build

# Create GitHub release manually through the web interface
# Upload the files from dist/ folder as release assets
```
