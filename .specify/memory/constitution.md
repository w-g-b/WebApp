<!--
Sync Impact Report:
- Version change: 1.0.0 → 1.2.0 (MINOR: Added mobile browser compatibility requirements)
- Modified principles: Performance First (enhanced with mobile optimization), Simplicity & Maintainability (enhanced with mobile-friendly design)
- Added sections: Mobile Compatibility
- Removed sections: None
- Templates requiring updates:
  ✅ .specify/templates/plan-template.md - Constitution Check section exists
  ✅ .specify/templates/spec-template.md - Success Criteria section aligns
  ✅ .specify/templates/tasks-template.md - Task organization supported
  ⚠ README.md - Not found, should be created with project overview
  ⚠ docs/quickstart.md - Not found, should be created with setup instructions
- Follow-up TODOs: None
-->

# Web Page Proxy Constitution

## Core Principles

### Performance First (ENHANCED)

All design decisions prioritize performance. Page fetching must complete within 10 seconds (as clarified); Resource loading must be optimized with proper connection pooling and parallel requests; Performance metrics MUST be tracked continuously (request latency, throughput, error rates); No feature is approved if it degrades baseline performance by more than 10%; **Mobile performance MUST be optimized (responsive design, efficient resource loading, touch-friendly interfaces)**

### Security & Privacy (ENHANCED)

Server MUST NOT access local network resources (127.0.0.1, localhost, private IP ranges); All user inputs MUST be validated and sanitized; Appropriate timeouts (10 seconds) MUST be enforced for all external requests; Error messages MUST NOT leak sensitive information; Access to the proxy should be logged for audit purposes; **ALL DATA IN TRANSIT MUST BE ENCRYPTED using TLS 1.2 or higher; HTTPS-only for all external connections; No plaintext transmission allowed; Certificate validation mandatory for all target hosts**

### Test-Driven Development

TDD mandatory: Tests written before implementation; All acceptance scenarios must be automated; Unit tests for individual components; Integration tests for end-to-end user flows; Red-Green-Refactor cycle strictly enforced; No code merges without passing tests

### Simplicity & Maintainability (ENHANCED)

Start with the simplest viable solution; Avoid premature optimization; Code must be readable and self-documenting; Complex logic requires clear comments; Follow consistent code style patterns; Prefer standard libraries and proven solutions over custom implementations; **UI MUST be mobile-friendly and responsive (touch targets, viewport meta tags, adaptive layouts)**

### Observability

Structured logging with contextual information (request URLs, response codes, timing metrics); Performance monitoring for all key operations (page fetch time, resource load time, redirect handling); Error tracking with stack traces and request context; Metrics exposed for monitoring and alerting

## Performance Standards

Target response times:
- Page fetch: <10 seconds (timeout limit)
- Resource loading: <2 seconds per resource
- First contentful paint: <3 seconds
- Interactive: <5 seconds
- **Mobile page load: <5 seconds on 3G networks (accelerated mobile performance)**

Concurrency:
- Support 10 concurrent users (small-scale deployment)
- Connection pooling with maximum 10 connections per target

Caching:
- NO CACHING IMPLEMENTED (all content fetched fresh)
- Cache complexity deferred to future iterations based on usage patterns

## Mobile Compatibility

**Mobile Browser Support**: The proxy MUST work seamlessly on mobile browsers (iOS Safari, Chrome Mobile, Samsung Internet, Firefox Mobile, etc.)

**Mobile Performance Requirements**:
- Viewport meta tag MUST be included for proper mobile rendering
- Touch-friendly interface elements (minimum 44x44px touch targets)
- Responsive design that adapts to mobile screen sizes
- Optimized resource loading for mobile networks (efficient image sizes, lazy loading where appropriate)
- Mobile-optimized error pages with clear, readable messages

**Mobile Testing**:
- Test on iOS Safari (latest 2 versions)
- Test on Chrome Mobile (Android)
- Test on Samsung Internet (Android)
- Verify touch interactions work correctly
- Test on 3G network conditions

**Mobile-Specific Implementation Notes**:
- HTML responses MUST include proper viewport meta tags
- Forms MUST have touch-friendly input fields (large enough for touch)
- Error pages MUST be mobile-readable (clear fonts, appropriate sizing)
- Avoid hover-only interactions; ensure all functionality works with touch

## Development Workflow

Feature Development:
1. Write and approve specification
2. Create test cases for all acceptance scenarios
3. Implement with TDD approach
4. Run full test suite (unit + integration)
5. Performance benchmark against standards
6. Security scan (verify TLS encryption, certificate validation)
7. **Test on mobile browsers (verify mobile compatibility)**
8. Code review for compliance with constitution
9. Merge only after all checks pass

Quality Gates:
- All tests must pass (100% success rate)
- Code coverage minimum 80%
- No security vulnerabilities (automated scanning)
- All external connections MUST use HTTPS with valid certificates
- Performance degradation <5% from baseline
- Linting errors zero tolerance
- **Mobile browsers MUST render correctly (manual verification required)**

## Governance

Constitution supersedes all other practices; Amendments require documentation, rationale, and impact analysis; All PRs must verify compliance with core principles; Complexity trade-offs must be explicitly documented with justification; Performance regressions block merges unless explicitly approved with documented exception; Security violations (missing encryption, plaintext transmission) MUST block all merges; **Mobile compatibility issues MUST be addressed before merge**

**Version**: 1.2.0 | **Ratified**: 2026-03-13 | **Last Amended**: 2026-03-13
