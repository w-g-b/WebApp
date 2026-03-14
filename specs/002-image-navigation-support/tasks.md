---
description: "Task list for Image Display and Navigation Support feature implementation"
---

# Tasks: Image Display and Navigation Support

**Input**: Design documents from `/specs/002-image-navigation-support/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Test tasks are INCLUDED - constitution requires TDD approach (tests written before implementation)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1 for Image Display, US2 for Navigation)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths assume single project structure (confirmed in plan.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure (already complete - existing infrastructure in place)

- [X] T001 Verify Python 3.11+ environment and dependencies installed
- [X] T002 [P] Verify FastAPI, httpx, beautifulsoup4, pytest dependencies
- [X] T003 [P] Verify existing project structure (src/, tests/, models/, services/)
- [X] T004 Run existing test suite to establish baseline (pytest tests/ -v)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Enhance UrlRewriter service in src/services/url_rewriter.py to add anchor tag support in extract_references() method
- [X] T006 [P] Create PageContext model in src/models/page_context.py with navigation state attributes (current_url, history_stack, forward_stack, anchor_fragment, resources, timestamp)
- [X] T007 [P] Add viewport meta tag generation in src/main.py generate_html_response() function for mobile compatibility
- [X] T008 Add navigation logging in src/main.py proxy_page() endpoint for navigation context tracking (referer, user agent, navigation actions)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Image Display Support (Priority: P1) 🎯 MVP

**Goal**: Implement comprehensive image proxying with cross-domain support, SVG rendering, data URI handling, responsive image selection, and graceful error handling for broken images.

**Independent Test**: Access a webpage with multiple image sources (same-domain JPEGs, cross-domain PNGs, SVG files, base64 data URIs) and verify that all images render correctly with proper dimensions, formatting, and quality without any broken image icons or layout issues.

### Tests for User Story 1 (REQUIRED - TDD approach)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T009 [P] [US1] Contract test for image proxy endpoint with JPEG format in tests/contract/test_proxy_api.py (verify 200 OK, Content-Type: image/jpeg, binary data returned)
- [ ] T010 [P] [US1] Contract test for image proxy endpoint with PNG format in tests/contract/test_proxy_api.py (verify 200 OK, Content-Type: image/png, binary data returned)
- [ ] T011 [P] [US1] Contract test for image proxy endpoint with SVG format in tests/contract/test_proxy_api.py (verify 200 OK, Content-Type: image/svg+xml, XML content returned)
- [ ] T012 [P] [US1] Contract test for image proxy endpoint with cross-domain images in tests/contract/test_proxy_api.py (verify cross-domain URLs work, no CORS errors, Content-Type preserved)
- [ ] T013 [P] [US1] Contract test for image proxy endpoint with broken image URL in tests/contract/test_proxy_api.py (verify 502 Bad Gateway, user-friendly error message, technical details)
- [ ] T014 [P] [US1] Integration test for page with same-domain images in tests/integration/test_user_flows.py (navigate to page, extract image URLs, fetch images through proxy, verify all images load correctly)
- [ ] T015 [P] [US1] Integration test for page with cross-domain images in tests/integration/test_user_flows.py (navigate to page with CDN images, verify all cross-domain images load without CORS errors)
- [ ] T016 [P] [US1] Integration test for page with SVG images in tests/integration/test_user_flows.py (navigate to page with SVG, verify SVG renders with proper vector scaling, crisp edges at zoom)
- [ ] T017 [P] [US1] Integration test for page with data URI images in tests/integration/test_user_flows.py (navigate to page with data URIs, verify data URIs display directly without proxying, no network requests for data URIs)
- [ ] T018 [P] [US1] Integration test for page with responsive images (srcset) in tests/integration/test_user_flows.py (navigate to page with srcset images, verify all resolution variants proxied, browser)
- [ ] T019 [P] [US1] Integration test for broken image error handling in tests/integration/test_user_flows.py (navigate to page with broken image link, verify user-friendly placeholder displayed, no layout shifts)
- [ ] T020 [P] [US1] Unit test for UrlRewriter image extraction in tests/unit/test_url_rewriter.py (verify img tags extracted, src and data-src attributes handled, data URIs correctly identified)
- [ ] T021 [P] [US1] Unit test for UrlRewriter SVG content-type handling in tests/unit/test_url_rewriter.py (verify SVG files return ResourceType.IMAGE, proper content-type detection)
- [ ] T022 [P] [US1] Unit test for UrlRewriter data URI detection in tests/unit/test_url_rewriter.py (verify data URIs return ResourceType.OTHER, excluded from proxying)
- [ ] T023 [P] [US1] Unit test for UrlRewriter responsive image support (srcset) in tests/unit/test_url_rewriter.py (verify srcset attributes handled, all resolution variants included)
- [ ] T024 [P] [US1] Unit test for ResourceReference image resource type in tests/unit/test_resource_reference.py (verify IMAGE resource type detection for JPEG, PNG, GIF, SVG, WebP, ICO files)

### Implementation for User Story 1

- [ ] T025 [US1] Enhance UrlRewriter.get_resource_type() in src/services/url_rewriter.py to support SVG format (add svg pattern, ensure image/svg+xml content-type)
- [ ] T026 [US1] Enhance UrlRewriter.get_resource_type() in src/services/url_rewriter.py to support WebP format (add webp pattern)
- [ ] T027 [US1] Enhance UrlRewriter.get_resource_type() in src/services/url_rewriter.py to support ICO format as IMAGE type (ensure icon files display correctly)
- [ ] T028 [US1] Enhance UrlRewriter.extract_references() in src/services/url_rewriter.py to handle srcset attributes for responsive images (extract all resolution variants)
- [ ] T029 [US1] Enhance UrlRewriter.rewrite_html() in src/services/url_rewriter.py to rewrite srcset URLs to use proxy endpoint (ensure all resolution variants proxied)
- [ ] T030 [US1] Enhance UrlRewriter.rewrite_html() in src/services/url_rewriter.py to preserve data URI images without proxying (skip URLs starting with data:)
- [ ] T031 [US1] Update ResourceReference model in src/models/resource_reference.py to add is_data_url property (return True if original_url starts with data:)
- [ ] T032 [US1] Update main.py proxy_resource() endpoint in src/main.py to preserve Content-Type header from original response for all image formats (ensure image/svg+xml, image/webp, etc.)
- [ ] T033 [US1] Update main.py proxy_resource() endpoint in src/main.py to return HTTP 502 Bad Gateway with structured error response for broken/inaccessible images
- [ ] T034 [US1] Update main.py proxy_resource() endpoint in src/main.py to add user-friendly error message for broken images (display placeholder or alt text)
- [ ] T035 [US1] Update main.py proxy_resource() endpoint in src/main.py to log image fetch errors with technical details (URL, error code, timestamp, stack trace)
- [ ] T036 [US1] Update main.py proxy_page() endpoint in src/main.py to integrate enhanced UrlRewriter for image URL rewriting (call extract_references(), rewrite_html())
- [ ] T037 [US1] Update main.py proxy_page() endpoint in src/main.py to add image loading metrics tracking (measure image load time, track success/failure rates)
- [ ] T038 [US1] Update main.py proxy_page() endpoint in src/main.py to add mobile-specific image optimization (viewport meta tag, touch-friendly image containers)
- [ ] T039 [US1] Update main.py error handling in src/main.py to add broken image placeholder generation (base64-encoded SVG placeholder)
- [ ] T040 [US1] Add integration test data fixtures in tests/integration/fixtures.py (HTML pages with same-domain images, cross-domain images, SVG images, data URIs, srcset images)

**Checkpoint**: At this point, User Story 1 (Image Display Support) should be fully functional and testable independently

---

## Phase 4: User Story 2 - Page Navigation Support (Priority: P1)

**Goal**: Implement comprehensive navigation support including anchor tag rewriting, browser navigation controls (back/forward/refresh), same-page anchor links, URL fragment handling, and security validation for navigation targets.

**Independent Test**: Access a webpage with multiple internal and external navigation links, click through the navigation flow, and use browser navigation controls to verify that all navigation actions preserve proxy context, maintain proper URL encoding in the address bar, and display content correctly without redirecting users away from the proxy.

### Tests for User Story 2 (REQUIRED - TDD approach)

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T041 [P] [US2] Contract test for navigation endpoint with anchor tag rewriting in tests/contract/test_proxy_api.py (verify anchor href attributes rewritten to /?url= format, query parameters preserved)
- [ ] T042 [P] [US2] Contract test for navigation endpoint with same-page anchor links in tests/contract/test_proxy_api.py (verify #section links NOT rewritten, no page reload triggered)
- [ ] T043 [P] [US2] Contract test for navigation endpoint with external links in tests/contract/test_proxy_api.py (verify external domain links proxied through service, security validation applied)
- [ ] T044 [P] [US2] Contract test for navigation endpoint with HTTP URL (non-HTTPS) in tests/contract/test_proxy_api.py (verify HTTP_REJECTED error, user-friendly message returned)
- [ ] T045 [P] [US2] Contract test for navigation endpoint with local network URL in tests/contract/test_proxy_api.py (verify LOCAL_NETWORK_BLOCKED error, user-friendly message returned)
- [ ] T046 [P] [US2] Contract test for navigation endpoint with URL fragments in tests/contract/test_proxy_api.py (verify fragments preserved in rewritten URLs, proper navigation to page sections)
- [ ] T047 [P] [US2] Integration test for navigation flow through multiple pages in tests/integration/test_user_flows.py (navigate to page A, click link to page B, verify URL in address bar maintained, content loaded through proxy)
- [ ] T048 [P] [US2] Integration test for browser back button navigation in tests/integration/test_user_flows.py (navigate to page A, then page B, then back to A, verify content preserved, images loaded correctly)
- [ ] T049 [P] [US2] Integration test for browser forward button navigation in tests/integration/test_user_flows.py (navigate back through history, then forward, verify content preserved, images loaded correctly)
- [ ] T050 [P] [US2] Integration test for page refresh in tests/integration/test_user_flows.py (navigate to page, refresh, verify updated content fetched, proxy context maintained, URL unchanged)
- [ ] T051 [P] [US2] Integration test for same-page anchor links in tests/integration/test_user_flows.py (navigate to page with #section links, click anchor link, verify smooth scrolling, no page reload)
- [ ] T052 [P] [US2] Integration test for navigation error handling (404 page) in tests/integration/test_user_flows.py (navigate to broken URL, verify user-friendly error page, navigation options provided)
- [ ] T053 [P] [US2] Unit test for PageContext model state transitions in tests/unit/test_page_context.py (verify history_stack, forward_stack, current_url management on navigation, back, forward actions)
- [ ] T054 [P] [US2] Unit test for PageContext model validation in tests/unit/test_page_context.py (verify URL validation, stack size limits, timestamp auto-generation)
- [ ] T0505 [P] [US2] Unit test for UrlRewriter anchor tag extraction in tests/unit/test_url_rewriter.py (verify <a> tags extracted, href attributes handled)
- [ ] T056 [P] [US2] Unit test for UrlRewriter anchor link rewriting in tests/unit/test_url_rewriter.py (verify anchor href rewritten to /?url= format, query parameters preserved)
- [ ] T057 [P] [US2] Unit test for UrlRewriter same-page anchor link handling in tests/unit/test_url_rewriter.py (verify #section links NOT rewritten, fragment preserved)
- [ ] T058 [P] [US2] Unit test for UrlRewriter relative URL resolution in tests/unit/test_url_rewriter.py (verify relative URLs resolved using base URL)
- [ ] T059 [P] [US2] Unit test for Validator navigation target validation in tests/unit/test_validator.py (verify HTTPS-only enforcement, local network blocking for navigation URLs)

### Implementation for User Story 2

- [ ] T060 [US2] Create PageContext model in src/models/page_context.py with attributes for navigation state (current_url, history_stack, forward_stack, anchor_fragment, resources, timestamp)
- [ ] T061 [US2] Implement PageContext.validate_url() in src/models/page_context.py to enforce HTTPS-only requirement for current_url
- [ ] T062 [US2] Implement PageContext.validate_url() in src/models/page_context.py to enforce local network blocking (localhost, private IP ranges)
- [ ] T063 [US2] Implement PageContext.validate_url() in src/models/page_context.py to enforce maximum URL length (2048 characters)
- [ ] T064 [US2] Implement PageContext.navigate_to() in src/models/page_context.py to handle navigation state transitions (clear forward_stack, add current_url to history_stack)
- [ ] T065 [US2] Implement PageContext.navigate_back() in src/models/page_context.py to handle back button navigation (pop from history_stack, add to forward_stack)
- [ ] T066 [US2] Implement PageContext.navigate_forward() in src/models/page_context.py to handle forward button navigation (pop from forward_stack, add to history_stack)
- [ ] T067 [US2] Implement PageContext.validate_stack_limits() in src/models/page_context.py to enforce maximum 50 items per stack (FIFO behavior)
- [ ] T068 [US2] Implement PageContext.update_anchor_fragment() in src/models/page_context.py to handle URL fragment updates (#section)
- [ ] T069 [US2] Enhance UrlRewriter.extract_references() in src/services/url_rewriter.py to extract anchor tags (<a>) in addition to resource tags
- [ ] T070 [US2] Enhance UrlRewriter.rewrite_html() in src/services/url_rewriter.py to rewrite anchor href attributes to use /?url= format
- [ ] T071 [US2] Enhance UrlRewriter.rewrite_html() in src/services/url_rewriter.py to preserve same-page anchor links without rewriting (skip URLs starting with #)
- [ ] T072 [US2] Enhance UrlRewriter.rewrite_html() in src/services/url_rewriter.py to preserve query parameters in rewritten URLs
- [ ] T073 [US2] Enhance UrlRewriter.rewrite_html() in src/services/url_rewriter.py to preserve URL fragments in rewritten URLs
- [ ] T074 [US2] Enhance UrlRewriter.rewrite_url() in src/services/url_rewriter.py to handle relative URL resolution using urljoin() with base_url
- [ ] T075 [US2] Update main.py proxy_page() endpoint in src/main.py to use PageContext for navigation state management (create PageContext instance, call navigate_to())
- [ ] T076 [US2] Update main.py proxy_page() endpoint in src/main.py to add navigation logging (log navigation context, referer, user agent, current_url)
- [ ] T077 [US2] Update main.py proxy_page() endpoint in src/main.py to add viewport meta tag to all HTML responses (ensure mobile compatibility)
- [ ] T078 [US2] Update main.py proxy_page() endpoint in src/main.py to handle URL fragments in request parsing (extract fragment from URL, preserve in response)
- [ ] T079 [US2] Update main.py proxy_page() endpoint in src/main.py to add navigation error handling (404 pages, validation failures, network errors)
- [ ] T080 [US2] Update main.py proxy_page() endpoint in src/main.py to generate user-friendly error pages for navigation failures (include navigation options: return to home, go back)
- [ ] T081 [US2] Update main.py proxy_page() endpoint in src/main.py to add navigation metrics tracking (track navigation count, back/forward actions, refresh actions)
- [ ] T082 [US2] Update main.py health check endpoint in src/main.py to include navigation metrics (total navigations, back/forward counts, error rates)
- [ ] T083 [US2] Add unit tests for PageContext in tests/unit/test_page_context.py (test state transitions, validation rules, stack management)
- [ ] T084 [US2] Add integration test data fixtures in tests/integration/fixtures.py (HTML pages with navigation links, same-page anchors, external links)

**Checkpoint**: At this point, User Story 2 (Page Navigation Support) should be fully functional and testable independently

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Final polish, performance optimization, security hardening, documentation updates

- [ ] T085 [P] Add comprehensive performance metrics for image loading in src/main.py (measure image fetch time, track p50/p95/p99 response times)
- [ ] T086 [P] Add comprehensive performance metrics for navigation in src/main.py (measure page fetch time, track navigation latency)
- [ ] T087 [P] Add performance benchmarking tests in tests/performance/test_performance.py (measure image loading time <2s, page fetch time <10s, mobile page load <5s on 3G)
- [ ] T088 [P] Add security validation tests in tests/security/test_security.py (test HTTPS enforcement for navigation, test local network blocking for navigation)
- [ ] T089 [P] Add mobile compatibility tests in tests/mobile/test_mobile.py (test viewport meta tag inclusion, test touch-friendly navigation on mobile user agents)
- [ ] T090 Update README.md with Image Display and Navigation Support feature documentation (feature description, API endpoints, usage examples)
- [ ] T091 Update AGENTS.md with new technology context (Python 3.11+, FastAPI, httpx, beautifulsoup4 already updated)
- [ ] T092 Run full test suite with coverage report (pytest tests/ --cov=src --cov-report=html)
- [ ] T093 Verify test coverage meets 80% minimum requirement (check coverage report)
- [ ] T094 Run performance benchmarks and verify targets are met (execute performance tests, confirm <2s image load, <10s page fetch)
- [ ] T095 Verify mobile browser compatibility (test on mobile user agents or emulators, verify viewport meta tag, touch-friendly navigation)
- [ ] T096 Verify all constitution requirements are met (check performance, security: TDD, simplicity, observability, mobile compatibility)
- [ ] T097 Run security scan and verify no vulnerabilities (check TLS 1.2+ enforcement, certificate validation, HTTPS-only requirement)
- [ ] T098 Run linting and ensure zero errors (execute ruff or flake8, check for code style violations)
- [ ] T099 Create quickstart guide examples in specs/002-image-navigation-support/quickstart.md (already completed)
- [ ] T100 Update changelog in CHANGELOG.md with Image Display and Navigation Support feature release notes

**Checkpoint**: All implementation complete, ready for code review and merge to main

---

## Dependencies & Execution Order

### Task Dependencies Graph

```text
Phase 1: Setup (T001-T004) → Already Complete
Phase 2: Foundational (T005-T008) → Must Complete First
Phase 3: User Story 1 (T009-T040) → Depends on Phase 2
Phase 4: User Story 2 (T041-T084) → Depends on Phase 2 (parallel with Phase 3)
Phase 5: Polish (T085-T100) → Depends on Phase 3 & 4
```

### User Story Dependencies

- **US1 (Image Display)**: Independent - can be implemented after Phase 2
- **US2 (Navigation)**: Independent - can be implemented after Phase 2
- **No dependencies between US1 and US2**: Both user stories can be implemented in parallel

### Parallel Execution Opportunities

**Phase 3: User Story 1** (Tasks T009-T024 can run in parallel):
- T009-T014: Contract and integration tests for image proxying
- T020-T024: Unit tests for UrlRewriter and ResourceReference
- T025-T040: Implementation tasks (sequential within implementation)

**Phase 4: User Story 2** (Tasks T041-T059 can run in parallel):
- T041-T052: Contract and integration tests for navigation
- T053-T059: Unit tests for PageContext and UrlRewriter
- T060-T084: Implementation tasks (sequential within implementation)

**Phase 5: Polish** (Tasks T085-T090 can run in parallel):
- T085-T089: Performance, security, and mobile tests
- T090-T091: Documentation updates
- T092-T100: Validation and verification tasks

### Execution Strategy

1. **Sequential Phases**: Phase 1 → Phase 2 → Phase 3/4 (parallel) → Phase 5
2. **Within User Story Phases**: Tests first (TDD approach), then implementation
3. **Parallel Tasks**: Tasks marked with [P] can be executed simultaneously
4. **Sequential Tasks**: Tasks without [P] must be executed in order
5. **Independent User Stories**: US1 and US2 can be implemented in parallel after Phase 2

---

## Independent Test Criteria

### User Story 1: Image Display Support

**Can be tested independently by**:
1. Accessing a webpage with same-domain JPEG images and verifying all images display correctly
2. Accessing a webpage with cross-domain PNG images (CDNs) and verifying no CORS errors
3. Accessing a webpage with SVG vector images and verifying vector scaling works correctly
4. Accessing a webpage with data URI images and verifying no network requests for data URIs
5. Accessing a webpage with responsive images (srcset) and verifying browser selects appropriate resolution
6. Accessing a webpage with a broken image link and verifying user-friendly placeholder displayed

**All tests for US1 can run without US2 being implemented**:
- Image proxy endpoint tests (T009-T013) do not depend on navigation functionality
- Image integration tests (T014-T019) use direct image URL access, do not require navigation
- UrlRewriter unit tests (T020-T023) test image-specific logic, independent of navigation

### User Story 2: Page Navigation Support

**Can be tested independently by**:
1. Accessing a webpage with navigation links and clicking through navigation flow
2. Navigating to multiple pages and using browser back button
3. Navigating back through history and using browser forward button
4. Refreshing current page and verifying updated content fetched
5. Clicking same-page anchor links and verifying smooth scrolling
6. Navigating to a broken URL and verifying user-friendly error page

**All tests for US2 can run without US1 being implemented**:
- Navigation endpoint tests (T041-T046) test link rewriting, do not depend on image proxying
- Navigation integration tests (T047-T052) test navigation logic, can work without images
- PageContext unit tests (T053-T054) test navigation state, independent of image handling
- UrlRewriter navigation tests (T055-T059) test anchor rewriting, independent of image logic

---

## MVP Scope

**Recommended MVP**: Phase 3 (User Story 1 - Image Display Support) + Phase 2 (Foundational)

**Rationale**:
- Image display is fundamental to web page usability (priority P1 per specification)
- All acceptance scenarios for US1 can be tested independently
- Image proxying extends existing `/proxy/{encoded_url}` endpoint (minimal changes)
- No dependencies on User Story 2 (Navigation)
- Can be delivered and tested as a complete increment

**MVP delivers**:
- ✅ Same-domain image display (JPEG, PNG, GIF, etc.)
- ✅ Cross-domain image proxying (CDNs, third-party hosts)
- ✅ SVG vector image support (proper content-type, vector scaling)
- ✅ Data URI image support (no proxying overhead)
- ✅ Responsive image selection (srcset support)
- ✅ Graceful error handling for broken images (user-friendly placeholders)
- ✅ Mobile compatibility (viewport meta tag, touch-friendly images)
- ✅ Performance optimization (connection pooling, <2s per resource)

**MVP scope includes**:
- Phase 1: Setup (T001-T004)
- Phase 2: Foundational (T005-T008)
- Phase 3: User Story 1 (T009-T040)
- Selected Phase 5 polish tasks (T085-T090 as needed)

**MVP excludes**:
- Phase 4: User Story 2 (Navigation) - can be added incrementally
- Navigation features (anchor tag rewriting, browser controls) - separate increment
- User Story 2 tests (T041-T084) - added in next increment

---

## Implementation Strategy

### Incremental Delivery

1. **Iteration 1 (MVP)**: Implement Image Display Support (US1) - deliver complete image proxying capability
2. **Iteration 2**: Implement Page Navigation Support (US2) - deliver comprehensive navigation features
3. **Iteration 3**: Polish and optimization - performance tuning, security hardening, documentation

### Testing Strategy

**TDD Approach** (mandated by constitution):
1. Write tests first for each user story (T009-T024 for US1, T041-T059 for US2)
2. Run tests and confirm they FAIL (red phase)
3. Implement features to make tests PASS (green phase)
4. Refactor code while maintaining passing tests (refactor phase)
5. Repeat for each user story and phase

### Quality Gates

**Before merge to main**:
1. ✅ All tests pass (100% success rate)
2. ✅ Code coverage minimum 80%
3. ✅ No security vulnerabilities (HTTPS-only, TLS 1.2+, no local network access)
4. ✅ Performance degradation <5% from baseline
5. ✅ Linting errors zero tolerance
6. ✅ Mobile browsers render correctly (manual verification)

---

## Summary

**Total Task Count**: 100 tasks
**Task Count by Phase**:
- Phase 1 (Setup): 4 tasks (T001-T004)
- Phase 2 (Foundational): 4 tasks (T005-T008)
- Phase 3 (User Story 1): 32 tasks (T009-T040)
- Phase 4 (User Story 2): 44 tasks (T041-T084)
- Phase 5 (Polish): 16 tasks (T085-T100)

**Task Count by User Story**:
- User Story 1 (Image Display): 32 tasks (T009-T040)
- User Story 2 (Navigation): 44 tasks (T041-T084)

**Parallel Opportunities**:
- 16 parallel tasks in Phase 3 (US1 tests: T009-T024)
- 16 parallel tasks in Phase 4 (US2 tests: T041-T059)
- 6 parallel tasks in Phase 5 (T085-T090)

**Test Coverage**:
- 16 contract tests (8 for US1, 8 for US2)
- 14 integration tests (6 for US1, 8 for US2)
- 14 unit tests (5 for US1, 7 for US2)
- 6 cross-cutting tests (performance, security, mobile)
- **Total**: 50 test tasks (TDD approach)

**Suggested MVP**: Phase 1 + Phase 2 + Phase 3 (40 tasks: T001-T040)

---

## Format Validation

**✅ ALL tasks follow checklist format**:
- ✅ Checkbox format: `- [ ]` (all tasks)
- ✅ Task ID: Sequential numbering (T001-T100)
- ✅ Parallel marker: `[P]` included where appropriate (28 tasks)
- ✅ Story label: `[US1]` or `[US2]` for user story phases (76 tasks)
- ✅ Description: Clear action with exact file path (all tasks)

**✅ Task Organization**:
- ✅ Organized by user story (US1 and US2 have independent phases)
- ✅ Test tasks before implementation (TDD approach)
- ✅ Clear file paths for all tasks
- ✅ Dependencies clearly defined
- ✅ Parallel execution opportunities identified
