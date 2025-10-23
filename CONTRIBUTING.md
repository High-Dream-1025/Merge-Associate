# Contributing to Merge Amazon Associates Integration

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other contributors

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 6+
- Git

### Setup Development Environment

1. **Fork and clone the repository**
```bash
git clone https://github.com/yourusername/Merge-AmazonAssociate.git
cd Merge-AmazonAssociate
```

2. **Create virtual environment**
```bash
python3.11 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Run migrations**
```bash
alembic upgrade head
```

6. **Start development server**
```bash
uvicorn app.main:app --reload
```

## Development Workflow

### Branch Strategy

- `main` - Production-ready code
- `develop` - Development branch
- `feature/*` - New features
- `bugfix/*` - Bug fixes
- `hotfix/*` - Critical production fixes

### Creating a Feature

1. **Create a feature branch**
```bash
git checkout -b feature/your-feature-name
```

2. **Make your changes**
- Write clean, readable code
- Follow PEP 8 style guide
- Add docstrings to functions/classes
- Update tests if needed

3. **Test your changes**
```bash
pytest
pytest --cov=app
```

4. **Commit your changes**
```bash
git add .
git commit -m "feat: add amazing feature"
```

### Commit Message Format

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): subject

body (optional)

footer (optional)
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(api): add pagination to performance endpoints
fix(sync): correct date parsing in CSV import
docs(readme): update installation instructions
refactor(services): simplify authentication logic
```

## Code Style

### Python Style Guide

- Follow [PEP 8](https://peps.python.org/pep-0008/)
- Use [Black](https://github.com/psf/black) for formatting
- Use type hints where appropriate
- Maximum line length: 100 characters

**Format code:**
```bash
black app/
flake8 app/
mypy app/
```

### Naming Conventions

- **Variables/Functions**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_SNAKE_CASE`
- **Files**: `snake_case.py`
- **Private**: `_leading_underscore`

### Documentation

- All public functions/classes must have docstrings
- Use Google-style docstrings

**Example:**
```python
def get_link_performance(link_id: int, date_from: Optional[date] = None) -> Dict:
    """
    Get performance metrics for a specific link.
    
    Args:
        link_id: Unique identifier for the link
        date_from: Optional start date for filtering
        
    Returns:
        Dictionary containing performance metrics
        
    Raises:
        HTTPException: If link not found
    """
    pass
```

## Testing

### Writing Tests

- Place tests in `tests/` directory
- Mirror the structure of `app/`
- Use pytest fixtures
- Aim for >80% code coverage

**Example test:**
```python
import pytest
from app.services.amazon_api import AmazonAPIService

def test_asin_extraction():
    """Test ASIN extraction from Amazon URL"""
    url = "https://www.amazon.de/dp/B0D7W5CQQF?ref=test"
    asin = AmazonAPIService.extract_asin(url)
    assert asin == "B0D7W5CQQF"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_amazon_api.py

# Run specific test
pytest tests/test_amazon_api.py::test_asin_extraction

# Run with verbose output
pytest -v
```

## Pull Request Process

### Before Submitting

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] Added tests for new features
- [ ] Updated documentation
- [ ] Committed with conventional format
- [ ] Rebased on latest `develop`

### Submitting PR

1. **Push your branch**
```bash
git push origin feature/your-feature-name
```

2. **Create Pull Request**
- Go to GitHub repository
- Click "New Pull Request"
- Select your branch
- Fill in PR template

3. **PR Description**
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How was this tested?

## Checklist
- [ ] Code follows style guide
- [ ] Tests pass
- [ ] Documentation updated
```

### Review Process

- At least one approval required
- All CI checks must pass
- No merge conflicts
- Squash commits before merging

## Project Structure

```
app/
├── api/          # API route handlers
├── models/       # Database models
├── schemas/      # Pydantic schemas
├── services/     # Business logic
├── tasks/        # Background tasks
└── utils/        # Utility functions

tests/            # Test files
docs/             # Documentation
scripts/          # Helper scripts
alembic/          # Database migrations
```

## Database Migrations

### Creating Migrations

```bash
# Auto-generate migration
alembic revision --autogenerate -m "add new table"

# Review generated file in alembic/versions/

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Migration Guidelines

- Always review auto-generated migrations
- Test migrations on development database first
- Include both `upgrade()` and `downgrade()`
- Keep migrations small and focused
- Add data migrations separately

## API Changes

### Adding New Endpoints

1. **Create route handler** in `app/api/`
2. **Add schema** in `app/schemas/`
3. **Add service logic** in `app/services/`
4. **Update documentation** in `docs/API_DOCUMENTATION.md`
5. **Add tests** in `tests/api/`

### Breaking Changes

- Must be discussed in an issue first
- Document in CHANGELOG.md
- Provide migration path
- Increment major version

## Documentation

### Types of Documentation

- **Code Comments**: For complex logic
- **Docstrings**: For all public APIs
- **API Docs**: OpenAPI/Swagger (auto-generated)
- **User Guides**: In `docs/` directory
- **README**: Project overview

### Updating Documentation

- Update relevant .md files
- Keep examples up to date
- Add screenshots for UI changes
- Update API_DOCUMENTATION.md for API changes

## Release Process

1. **Update version** in `app/__init__.py`
2. **Update CHANGELOG.md**
3. **Create release branch**
```bash
git checkout -b release/v1.2.0
```
4. **Tag release**
```bash
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```
5. **Merge to main and develop**

## Getting Help

- **Issues**: GitHub Issues for bugs/features
- **Discussions**: GitHub Discussions for questions
- **Email**: dev@merge.com
- **Slack**: #merge-dev (if available)

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (see LICENSE file).

---

Thank you for contributing to Merge Amazon Associates Integration! 🎉

