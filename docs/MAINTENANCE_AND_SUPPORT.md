# Car Rental System - Maintenance and Support Plan

## Document Information

| Item | Details |
|------|---------|
| Document Version | 1.0 |
| Author | Yaohui Zhang (270799245) |
| Date | January 2026 |
| Course | MSE800 Professional Software Engineering |

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Software Maintenance Strategy](#2-software-maintenance-strategy)
3. [Versioning Strategy](#3-versioning-strategy)
4. [Backward Compatibility Strategy](#4-backward-compatibility-strategy)
5. [Conclusion](#5-conclusion)
6. [Appendix: Maintenance Checklist](#appendix-maintenance-checklist)

---

## 1. Introduction

### 1.1 Purpose

This document outlines the maintenance and support plan for the Car Rental System, ensuring long-term sustainability, reliability, and evolution of the software. It provides guidelines for managing software updates, versioning, and maintaining backward compatibility.

### 1.2 Scope

This plan covers:

- Bug fixing and corrective maintenance
- Feature enhancements and adaptive maintenance
- Version management and release cycles
- Backward compatibility considerations
- Technical debt management

### 1.3 Target Audience

- Development team members
- System administrators
- Future maintainers of the system

---

## 2. Software Maintenance Strategy

### 2.1 Types of Maintenance

The Car Rental System follows a structured approach to software maintenance, categorized into four types:

| Type | Description | Priority | Examples |
|------|-------------|----------|----------|
| **Corrective** | Bug fixes and error corrections | High | Fix booking calculation errors, resolve login issues |
| **Adaptive** | Adapting to environment changes | Medium | Update for new Python versions, OS compatibility |
| **Perfective** | Performance improvements and feature enhancements | Medium | Add email notifications, improve search speed |
| **Preventive** | Code refactoring and technical debt reduction | Low | Refactor database layer, improve code documentation |

### 2.2 Bug Tracking and Resolution Process

The following workflow is used for identifying, tracking, and resolving bugs:

```
┌─────────────────┐    ┌─────────────┐    ┌─────────────────┐    ┌────────┐    ┌────────┐    ┌─────────┐
│  Bug Reported   │───►│   Triage    │───►│ Assign Priority │───►│  Fix   │───►│  Test  │───►│ Release │
└─────────────────┘    └─────────────┘    └─────────────────┘    └────────┘    └────────┘    └─────────┘
```

**Priority Levels:**

| Priority | Severity | Response Time | Resolution Time | Examples |
|----------|----------|---------------|-----------------|----------|
| **P1 - Critical** | System crash, data loss | 1 hour | 24 hours | Database corruption, authentication bypass |
| **P2 - High** | Major feature broken | 4 hours | 1 week | Booking creation fails, payment calculation wrong |
| **P3 - Medium** | Minor feature issues | 1 day | Next release | UI display issues, minor validation bugs |
| **P4 - Low** | Cosmetic issues | 1 week | Backlog | Typos, minor UI improvements |

### 2.3 Update and Release Process

A structured release process ensures quality and stability:

**Release Pipeline:**

1. **Development**: All changes developed in feature branches
2. **Code Review**: Peer review before merging to develop branch
3. **Testing**: Run full test suite (`pytest -v`)
4. **Staging**: Deploy to staging environment for integration testing
5. **Release**: Tag version, update changelog, and deploy to production

**Release Workflow Diagram:**

```
Feature Branch ──► Pull Request ──► Code Review ──► Develop Branch
                                                          │
                                                          ▼
Production ◄── Release Tag ◄── Testing Passed ◄── Staging Deploy
```

### 2.4 Technical Debt Management

Technical debt is managed through:

| Strategy | Implementation | Frequency |
|----------|----------------|-----------|
| Code Reviews | Identify debt during PR reviews | Every PR |
| Refactoring Sprints | Dedicated time for debt reduction | Quarterly |
| Documentation Updates | Keep docs synchronized with code | Each release |
| Deprecation Warnings | Mark outdated features before removal | As needed |

**Technical Debt Tracking:**

- Document known technical debt in issue tracker
- Prioritize debt reduction based on impact
- Allocate 20% of development time for debt reduction

### 2.5 Support Channels

| Channel | Purpose | Response Time |
|---------|---------|---------------|
| GitHub Issues | Bug reports, feature requests | 48 hours |
| Email Support | User inquiries | 24 hours |
| Documentation | Self-service help | Immediate |

---

## 3. Versioning Strategy

### 3.1 Semantic Versioning (SemVer)

The Car Rental System follows **Semantic Versioning 2.0.0** specification:

```
MAJOR.MINOR.PATCH
  │     │     │
  │     │     └─── Bug fixes (backward compatible)
  │     └───────── New features (backward compatible)
  └─────────────── Breaking changes (incompatible API changes)
```

| Version Part | When to Increment | Example Change |
|--------------|-------------------|----------------|
| **MAJOR** | Breaking changes, incompatible API changes | Database schema redesign, remove deprecated features |
| **MINOR** | New features, backward compatible additions | Add AI chatbot, new booking filters |
| **PATCH** | Bug fixes, backward compatible corrections | Fix calculation error, resolve UI bug |

### 3.2 Version History Example

| Version | Release Date | Type | Changes |
|---------|--------------|------|---------|
| 1.0.0 | Jan 2026 | Initial | Initial release with core features |
| 1.1.0 | Feb 2026 | Minor | Added AI chatbot feature (RentAI) |
| 1.1.1 | Feb 2026 | Patch | Fixed GST calculation rounding error |
| 1.2.0 | Mar 2026 | Minor | Added email notifications |
| 1.2.1 | Mar 2026 | Patch | Fixed email template encoding issue |
| 2.0.0 | Jun 2026 | Major | Database schema migration, new API |

### 3.3 Release Cycle

| Release Type | Frequency | Contents | Announcement |
|--------------|-----------|----------|--------------|
| **Major** | Annually | Breaking changes, major features | 3 months notice |
| **Minor** | Quarterly | New features, enhancements | 2 weeks notice |
| **Patch** | As needed | Bug fixes, security patches | Immediate |
| **Hotfix** | Emergency | Critical security fixes | Immediate |

### 3.4 Version Control with Git

**Branch Strategy:**

```
main (production)
  │
  └── develop (integration)
        │
        ├── feature/add-email-notifications
        ├── feature/improve-search
        └── bugfix/fix-booking-calculation

hotfix/critical-security-fix ──► main
```

| Branch | Purpose | Naming Convention |
|--------|---------|-------------------|
| `main` | Production-ready code | Protected, requires PR |
| `develop` | Integration branch | Receives all feature merges |
| `feature/*` | New features | `feature/description` |
| `bugfix/*` | Bug fixes | `bugfix/issue-number` |
| `hotfix/*` | Emergency fixes | `hotfix/description` |

**Tagging Convention:**

```bash
# Create annotated tag for release
git tag -a v1.2.0 -m "Release version 1.2.0 - Added email notifications"

# Push tag to remote
git push origin v1.2.0
```

### 3.5 Changelog Management

Each release includes a CHANGELOG.md update:

```markdown
## [1.2.0] - 2026-03-15

### Added
- Email notifications for booking status changes
- New booking filter by date range

### Changed
- Improved car search performance by 40%

### Fixed
- GST calculation now rounds to 2 decimal places

### Deprecated
- Old search API (will be removed in 2.0.0)
```

---

## 4. Backward Compatibility Strategy

### 4.1 Compatibility Principles

The following principles guide backward compatibility decisions:

1. **Stability First**: Existing functionality should not break
2. **Deprecation Before Removal**: Features are deprecated before removal
3. **Clear Communication**: Breaking changes are communicated early
4. **Migration Support**: Tools and documentation for migration are provided

### 4.2 API Compatibility

**Guidelines for API Changes:**

| Change Type | Compatibility | Action Required |
|-------------|---------------|-----------------|
| Add new parameter with default | Compatible | None |
| Add new optional field | Compatible | None |
| Change parameter type | Breaking | Major version bump |
| Remove parameter | Breaking | Deprecate first, then remove |
| Change return type | Breaking | Major version bump |

**Deprecation Process:**

```python
import warnings

def old_function():
    """
    Deprecated: Use new_function() instead.
    Will be removed in version 2.0.0.
    """
    warnings.warn(
        "old_function is deprecated and will be removed in v2.0.0. "
        "Use new_function instead.",
        DeprecationWarning,
        stacklevel=2
    )
    return new_function()
```

**Deprecation Timeline:**

| Phase | Duration | Action |
|-------|----------|--------|
| Announcement | Release N | Add deprecation warning, update docs |
| Warning Period | 2 minor versions | Warning shown on use |
| Removal | Major version | Feature removed |

### 4.3 Database Migration Strategy

**Principles:**

- Schema changes are additive when possible
- Data migrations are tested with production-like data
- Rollback scripts are always prepared
- Migrations are versioned and tracked

**Migration Directory Structure:**

```
migrations/
├── 001_initial_schema.sql          # Initial database creation
├── 002_add_email_verified.sql      # Add email_verified column to users
├── 003_add_payment_table.sql       # Add payments table
├── 004_add_booking_notes.sql       # Add notes column to bookings
└── rollback/
    ├── 002_rollback.sql            # Remove email_verified column
    ├── 003_rollback.sql            # Drop payments table
    └── 004_rollback.sql            # Remove notes column
```

**Migration Process:**

```
┌─────────────────────┐
│ Create Migration    │
│ Script              │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Create Rollback     │
│ Script              │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Test on Staging     │
│ with Copy of Data   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Backup Production   │
│ Database            │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Apply Migration     │
│ to Production       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Verify Data         │
│ Integrity           │
└─────────────────────┘
```

**Example Migration Script:**

```sql
-- Migration 002: Add email_verified column
-- Version: 1.1.0
-- Date: 2026-02-01

-- Add new column with default value (backward compatible)
ALTER TABLE users ADD COLUMN email_verified BOOLEAN DEFAULT 0;

-- Update existing users (assume verified)
UPDATE users SET email_verified = 1 WHERE created_at < '2026-02-01';
```

**Example Rollback Script:**

```sql
-- Rollback 002: Remove email_verified column
-- Version: 1.0.x

-- Create temporary table without the column
CREATE TABLE users_backup AS SELECT 
    user_id, username, password_hash, email, role, created_at, is_active 
FROM users;

-- Drop original table
DROP TABLE users;

-- Rename backup to original
ALTER TABLE users_backup RENAME TO users;
```

### 4.4 Configuration Compatibility

**Principles:**

- New configuration options have sensible defaults
- Old configuration files work with new versions
- Configuration validation provides clear error messages

**Example - Backward Compatible Config:**

```python
# config.py - Version 1.2.0

# Database configuration
DB_PATH = os.environ.get('CAR_RENTAL_DB_PATH', 
                         os.path.join(os.path.dirname(__file__), 'car_rental.db'))

# New in 1.2.0 - has default value for backward compatibility
EMAIL_NOTIFICATIONS_ENABLED = os.environ.get('EMAIL_NOTIFICATIONS', 'false').lower() == 'true'
EMAIL_SMTP_HOST = os.environ.get('EMAIL_SMTP_HOST', 'localhost')
EMAIL_SMTP_PORT = int(os.environ.get('EMAIL_SMTP_PORT', '587'))
```

### 4.5 Dependency Management

**Version Constraints:**

| Strategy | Implementation | Purpose |
|----------|----------------|---------|
| Pin major versions | `langchain>=0.3.0,<1.0.0` | Prevent breaking changes |
| Allow minor updates | `rich>=13.0.0` | Receive bug fixes |
| Lock for production | `pip freeze > requirements.lock` | Reproducible builds |

**Dependency Update Process:**

1. **Monthly Review**: Check for security updates and new versions
2. **Test in Staging**: Run full test suite with updated dependencies
3. **Update Gradually**: Update one major dependency at a time
4. **Document Changes**: Note dependency changes in release notes

**requirements.txt Best Practices:**

```
# Core dependencies - allow minor updates
rich>=13.0.0
questionary>=2.0.0

# AI dependencies - pin major version
langchain>=0.3.0,<1.0.0
langchain-openai>=0.3.0,<1.0.0
langgraph>=0.2.0,<1.0.0

# Utilities
python-dotenv>=1.0.0

# Development dependencies
pytest>=8.0.0
```

---

## 5. Conclusion

This maintenance and support plan ensures the Car Rental System remains:

| Goal | Strategy | Outcome |
|------|----------|---------|
| **Reliable** | Structured bug fixing, comprehensive testing | Minimal downtime, fewer bugs |
| **Evolving** | Planned releases, feature roadmap | Continuous improvement |
| **Stable** | Semantic versioning, clear changelog | Predictable updates |
| **Compatible** | Migration support, deprecation policies | Smooth upgrades |

### Key Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Bug Resolution Time (P1) | < 24 hours | Time from report to fix |
| Test Coverage | > 80% | pytest-cov report |
| Release Frequency | Quarterly minor releases | Release calendar |
| Breaking Changes | < 1 per year | Major version count |

### Continuous Improvement

The maintenance plan itself should be reviewed and updated:

- **Quarterly**: Review effectiveness of bug resolution process
- **Annually**: Update versioning and compatibility strategies
- **Per Release**: Gather feedback and adjust processes

---

## Appendix: Maintenance Checklist

### Pre-Release Checklist

- [ ] All unit tests pass (`pytest -v`)
- [ ] Code has been reviewed and approved
- [ ] Documentation is updated
- [ ] CHANGELOG.md is updated
- [ ] Version number is incremented appropriately
- [ ] Migration scripts tested (if applicable)
- [ ] Rollback scripts prepared (if applicable)
- [ ] Security vulnerabilities addressed
- [ ] Performance benchmarks acceptable

### Post-Release Checklist

- [ ] Git tag created and pushed
- [ ] Release notes published
- [ ] Users notified of changes
- [ ] Monitoring alerts configured
- [ ] Backup verified
- [ ] Rollback procedure tested

### Monthly Maintenance Checklist

- [ ] Review open bug reports
- [ ] Check for dependency updates
- [ ] Review security advisories
- [ ] Update documentation as needed
- [ ] Assess technical debt
- [ ] Review system performance metrics

---

*Document Version: 1.0*  
*Last Updated: January 2026*  
*Author: Yaohui Zhang (270799245)*
