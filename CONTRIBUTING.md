# 🤝 Contributing to FiberTrack Pro

We welcome contributions to FiberTrack Pro! This document provides guidelines for contributing to the project.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Release Process](#release-process)
- [Community](#community)

## 🤝 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to [conduct@fibertrackpro.com](mailto:conduct@fibertrackpro.com).

### Our Pledge

We pledge to make participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, sex characteristics, gender identity and expression, level of experience, education, socio-economic status, nationality, personal appearance, race, religion, or sexual identity and orientation.

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Node.js 14+
- Git
- Basic knowledge of Frappe Framework
- Familiarity with Vue.js for frontend contributions

### Development Environment

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/yourusername/fibertrack-pro.git
   cd fibertrack-pro
   ```
3. **Set up the development environment** following the [Installation Guide](INSTALLATION.md)

## 🛠️ Development Setup

### Local Development

```bash
# Install Frappe Bench
pip install frappe-bench

# Initialize bench
bench init --frappe-branch version-14 fibertrack-dev
cd fibertrack-dev

# Create new site
bench new-site fibertrack.local
bench use fibertrack.local

# Install ERPNext
bench get-app erpnext
bench install-app erpnext

# Install FiberTrack Pro apps
cp -r ../fiber_management ./apps/
cp -r ../fiber_construction_ext ./apps/
bench install-app fiber_management
bench install-app fiber_construction_ext

# Start development server
bench start
```

### Database Setup

```bash
# Create development database
bench new-site dev.fibertrack.local --db-name fibertrack_dev

# Install apps on development site
bench --site dev.fibertrack.local install-app fiber_management
bench --site dev.fibertrack.local install-app fiber_construction_ext

# Load sample data
bench --site dev.fibertrack.local execute fiber_management.install.create_sample_data
```

## 📝 Contributing Guidelines

### Types of Contributions

We welcome several types of contributions:

1. **🐛 Bug Reports** - Help us identify and fix issues
2. **✨ Feature Requests** - Suggest new features or improvements
3. **📝 Documentation** - Improve or add documentation
4. **🧪 Testing** - Write tests or improve test coverage
5. **💻 Code Contributions** - Fix bugs or implement features
6. **🌐 Translations** - Help translate the application
7. **🎨 UI/UX Improvements** - Enhance user interface and experience

### Before Contributing

1. **Check existing issues** to avoid duplicates
2. **Discuss major changes** in an issue before implementing
3. **Read the documentation** to understand the project structure
4. **Set up the development environment** properly

### Issue Guidelines

#### Bug Reports

Use the bug report template and include:

- **Clear description** of the bug
- **Steps to reproduce** the issue
- **Expected vs actual behavior**
- **Environment details** (OS, browser, versions)
- **Screenshots or logs** if applicable

#### Feature Requests

Use the feature request template and include:

- **Clear description** of the proposed feature
- **Use case** and business justification
- **Potential implementation** approach
- **Any related issues** or discussions

## 💻 Coding Standards

### Python Code Style

We follow **PEP 8** with some project-specific conventions:

```python
# Good
def calculate_fiber_distance(start_point, end_point):
    """Calculate distance between two GPS coordinates.
    
    Args:
        start_point (dict): Starting coordinates with 'lat' and 'lng'
        end_point (dict): Ending coordinates with 'lat' and 'lng'
    
    Returns:
        float: Distance in kilometers
    """
    # Implementation here
    pass

# Bad
def calc_dist(p1, p2):
    # No docstring, unclear parameter names
    pass
```

#### Python Standards

- **Line length**: Maximum 88 characters (Black formatter standard)
- **Imports**: Use absolute imports, group by standard library, third-party, local
- **Docstrings**: Use Google style docstrings for all public functions
- **Type hints**: Use type hints for function parameters and return values
- **Error handling**: Use specific exception types, include meaningful error messages

#### Frappe-Specific Standards

```python
# DocType methods
class FiberRoute(Document):
    def validate(self):
        """Validate fiber route data before saving."""
        self.validate_coordinates()
        self.calculate_distance()
    
    def validate_coordinates(self):
        """Ensure all coordinates are valid GPS points."""
        # Implementation
        pass

# API endpoints
@frappe.whitelist(allow_guest=False)
def get_project_status(project_id):
    """Get current status of a fiber project.
    
    Args:
        project_id (str): Unique identifier for the project
    
    Returns:
        dict: Project status information
    """
    # Implementation
    pass
```

### JavaScript/Vue.js Code Style

We use **ESLint** and **Prettier** for JavaScript formatting:

```javascript
// Good - Vue.js component
export default {
  name: 'ProjectDashboard',
  
  props: {
    projectId: {
      type: String,
      required: true
    }
  },
  
  data() {
    return {
      projects: [],
      loading: false,
      error: null
    };
  },
  
  async mounted() {
    await this.loadProjects();
  },
  
  methods: {
    async loadProjects() {
      try {
        this.loading = true;
        const response = await this.fetchProjects();
        this.projects = response.data;
      } catch (error) {
        this.error = error.message;
      } finally {
        this.loading = false;
      }
    }
  }
};
```

#### JavaScript Standards

- **ES6+**: Use modern JavaScript features
- **Async/Await**: Prefer async/await over Promises
- **Const/Let**: Use const for immutable values, let for variables
- **Arrow Functions**: Use arrow functions for short inline functions
- **Template Literals**: Use template literals for string interpolation

### CSS/SCSS Standards

```css
/* Good - BEM methodology */
.project-card {
  padding: 1rem;
  margin-bottom: 1rem;
  border-radius: 0.5rem;
}

.project-card__title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1f2937;
}

.project-card__status {
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.875rem;
}

.project-card__status--active {
  background-color: #10b981;
  color: white;
}

.project-card__status--completed {
  background-color: #6b7280;
  color: white;
}
```

## 🧪 Testing

### Test Structure

```
tests/
├── unit/                    # Unit tests
│   ├── test_fiber_route.py
│   ├── test_project.py
│   └── test_calculations.py
├── integration/             # Integration tests
│   ├── test_api_endpoints.py
│   └── test_workflows.py
├── e2e/                     # End-to-end tests
│   ├── test_user_flows.py
│   └── test_mobile_app.py
└── fixtures/                # Test data
    ├── sample_projects.json
    └── sample_routes.json
```

### Writing Tests

#### Python Unit Tests

```python
import unittest
from fiber_management.fiber_management.doctype.fiber_route.fiber_route import FiberRoute

class TestFiberRoute(unittest.TestCase):
    
    def setUp(self):
        """Set up test data before each test."""
        self.route_data = {
            "route_name": "Test Route",
            "start_point_lat": 19.0760,
            "start_point_lng": 72.8777,
            "end_point_lat": 19.0896,
            "end_point_lng": 72.8656
        }
    
    def test_distance_calculation(self):
        """Test that distance calculation works correctly."""
        route = FiberRoute(self.route_data)
        route.calculate_distance()
        
        # Distance should be approximately 2.1 km
        self.assertAlmostEqual(route.total_distance, 2.1, places=1)
    
    def test_coordinate_validation(self):
        """Test coordinate validation logic."""
        # Invalid coordinates should raise ValueError
        invalid_data = self.route_data.copy()
        invalid_data["start_point_lat"] = 200  # Invalid latitude
        
        route = FiberRoute(invalid_data)
        with self.assertRaises(ValueError):
            route.validate_coordinates()
```

#### JavaScript Unit Tests

```javascript
import { mount } from '@vue/test-utils';
import ProjectCard from '@/components/ProjectCard.vue';

describe('ProjectCard.vue', () => {
  const mockProject = {
    project_name: 'Test Project',
    status: 'Active',
    progress: 65
  };

  it('renders project information correctly', () => {
    const wrapper = mount(ProjectCard, {
      props: { project: mockProject }
    });

    expect(wrapper.find('.project-card__title').text()).toBe('Test Project');
    expect(wrapper.find('.project-card__status').text()).toBe('Active');
  });

  it('emits event when clicked', async () => {
    const wrapper = mount(ProjectCard, {
      props: { project: mockProject }
    });

    await wrapper.trigger('click');
    expect(wrapper.emitted()).toHaveProperty('project-selected');
  });
});
```

### Running Tests

```bash
# Python tests
cd apps/fiber_management
python -m pytest tests/ -v

# JavaScript tests
cd apps/fiber_construction_ext/public
npm test

# Integration tests
bench --site dev.fibertrack.local run-tests --app fiber_management

# Coverage report
python -m pytest tests/ --cov=fiber_management --cov-report=html
```

### Test Coverage Requirements

- **Minimum coverage**: 80% for new code
- **Critical functions**: 100% coverage required
- **API endpoints**: Must have integration tests
- **UI components**: Must have unit tests

## 📚 Documentation

### Documentation Standards

#### Code Documentation

```python
def optimize_route_path(waypoints, constraints=None):
    """Optimize fiber route path using traveling salesman algorithm.
    
    This function takes a list of waypoints and optional constraints
    to calculate the most efficient route path for fiber installation.
    
    Args:
        waypoints (List[Dict]): List of waypoint coordinates
            Each waypoint should have 'lat', 'lng', and 'name' keys
        constraints (Dict, optional): Route constraints including:
            - max_distance: Maximum total route distance
            - avoid_areas: Areas to avoid during routing
            - preferred_roads: Preferred road types
    
    Returns:
        Dict: Optimized route information containing:
            - optimized_waypoints: Reordered waypoints
            - total_distance: Total route distance in km
            - estimated_time: Estimated installation time
            - cost_estimate: Estimated cost in INR
    
    Raises:
        ValueError: If waypoints list is empty or invalid
        RouteOptimizationError: If optimization fails
    
    Example:
        >>> waypoints = [
        ...     {'lat': 19.0760, 'lng': 72.8777, 'name': 'Start'},
        ...     {'lat': 19.0896, 'lng': 72.8656, 'name': 'End'}
        ... ]
        >>> result = optimize_route_path(waypoints)
        >>> print(result['total_distance'])
        2.1
    """
```

#### API Documentation

All API endpoints must include OpenAPI documentation:

```python
@frappe.whitelist(allow_guest=False)
def get_project_progress(project_id, include_tasks=True):
    """Get detailed progress information for a project.
    
    ---
    tags:
      - Projects
    parameters:
      - name: project_id
        in: query
        type: string
        required: true
        description: Unique identifier for the project
      - name: include_tasks
        in: query
        type: boolean
        default: true
        description: Whether to include task-level progress
    responses:
      200:
        description: Project progress information
        schema:
          type: object
          properties:
            project_name:
              type: string
            overall_progress:
              type: number
              minimum: 0
              maximum: 100
            tasks:
              type: array
              items:
                $ref: '#/definitions/TaskProgress'
      404:
        description: Project not found
    """
```

### Documentation Files

When adding new features, update relevant documentation:

- **README.md**: Update feature list and installation instructions
- **API_DOCUMENTATION.md**: Add new API endpoints
- **Feature-specific docs**: Create detailed guides for complex features
- **CHANGELOG.md**: Document all changes

## 🔄 Pull Request Process

### Before Submitting

1. **Update your fork** with the latest main branch
2. **Run all tests** and ensure they pass
3. **Update documentation** for any new features
4. **Follow commit message conventions**
5. **Ensure code follows style guidelines**

### Commit Message Format

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

#### Examples

```bash
# Feature addition
git commit -m "feat(api): add real-time project updates endpoint

- Implements WebSocket-based live updates
- Includes filtering by location and date
- Adds comprehensive error handling
- Updates API documentation

Closes #123"

# Bug fix
git commit -m "fix(dashboard): resolve map rendering issue on mobile

- Fixes layout overflow on small screens
- Improves touch gesture handling
- Updates responsive CSS

Fixes #456"

# Documentation
git commit -m "docs: add geospatial mapping guide

- Comprehensive guide for mapping features
- Includes code examples and screenshots
- Updates table of contents"
```

#### Commit Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Pull Request Template

```markdown
## Description
Brief description of the changes and the problem they solve.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] Test coverage maintained/improved

## Screenshots (if applicable)
Add screenshots to help explain your changes.

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Code is commented where necessary
- [ ] Documentation updated
- [ ] No new warnings introduced
```

### Review Process

1. **Automated checks** must pass (CI/CD pipeline)
2. **At least one reviewer** must approve
3. **All conversations** must be resolved
4. **Documentation** must be updated
5. **Tests** must pass

### Merging

- Use **"Squash and merge"** for feature branches
- Use **"Merge commit"** for important milestones
- **Delete branch** after merging
- **Update CHANGELOG.md** for significant changes

## 🚀 Release Process

### Version Numbering

We use [Semantic Versioning](https://semver.org/):

- **MAJOR.MINOR.PATCH** (e.g., 1.2.3)
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

1. **Update version numbers** in relevant files
2. **Update CHANGELOG.md** with release notes
3. **Create release branch** (`release/v1.2.3`)
4. **Run full test suite**
5. **Create tag** and **GitHub release**
6. **Deploy to staging** for final testing
7. **Deploy to production**
8. **Announce release** to community

## 🌟 Recognition

### Contributors

We recognize contributors in several ways:

- **Contributors file**: Listed in CONTRIBUTORS.md
- **Release notes**: Mentioned in GitHub releases
- **Special recognition**: For significant contributions
- **Contributor badges**: On GitHub profile

### Hall of Fame

Major contributors may be invited to:

- **Maintainer status**: Help review and merge PRs
- **Technical steering**: Participate in architectural decisions
- **Community leadership**: Help guide project direction

## 🎯 Good First Issues

New contributors can start with issues labeled:

- **good first issue**: Simple, well-defined tasks
- **help wanted**: Issues where we need assistance
- **documentation**: Documentation improvements
- **beginner-friendly**: Suitable for new contributors

## 💬 Community

### Communication Channels

- **GitHub Discussions**: For questions and general discussion
- **GitHub Issues**: For bug reports and feature requests
- **Email**: [community@fibertrackpro.com](mailto:community@fibertrackpro.com)

### Community Guidelines

- **Be respectful** and inclusive
- **Help others** learn and contribute
- **Share knowledge** and best practices
- **Provide constructive feedback**
- **Follow the code of conduct**

### Getting Help

- **Check documentation** first
- **Search existing issues** for similar problems
- **Ask in discussions** for general questions
- **Create detailed issues** for bugs or features
- **Join community calls** (announced in discussions)

## 📞 Contact

- **Email**: [contribute@fibertrackpro.com](mailto:contribute@fibertrackpro.com)
- **GitHub**: Create an issue or discussion
- **Documentation**: [docs.fibertrackpro.com](https://docs.fibertrackpro.com)

---

**Thank you for contributing to FiberTrack Pro! Together, we're building the future of fiber optic construction management.**
