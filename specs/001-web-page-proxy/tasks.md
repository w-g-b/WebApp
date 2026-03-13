---

description: "Task list for Web Page Proxy implementation"

---

# Tasks: Web Page Proxy

**Input**: Design documents from `specs/001-web-page-proxy/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are included - Constitution mandates Test-Driven Development (TDD) approach.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend service**: `src/`, `tests/` at repository root
- Paths follow structure defined in plan.md

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan (src/, src/models/, src/services/, src/api/, tests/contract/, tests/integration/, tests/unit/)
- [X] T002 Initialize Python 3.11+ project with FastAPI dependencies (fastapi, httpx, beautifulsoup4)
- [X] T003 [P] Configure pytest and pytest-asyncio for async testing (pytest.ini)
- [X] T004 [P] Configure linting and formatting tools (ruff, black)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Create ProxyRequest model in src/models/proxy_request.py (validation rules: HTTPS-only, no local network, URL format validation)
- [X] T006 [P] Create FetchedPage model in src/models/fetched_page.py (content model with 10MB limit, redirect chain handling)
- [X] T007 [P] Create ErrorResponse model in src/models/error_response.py (error codes, user-friendly messages)
- [X] T008 [P] Create ResourceReference model in src/models/resource_reference.py (URL rewriting model for images, CSS, JS)
- [X] T009 Implement validator service in src/services/validator.py (URL validation, security checks: local network blocked, HTTPS-only enforced)
- [X] T010 [P] Implement http_client service in src/services/http_client.py (httpx AsyncClient with TLS 1.2+, certificate validation, 10s timeout, connection pooling for 10 concurrent users)
- [X] T011 Implement url_rewriter service in src/services/url_rewriter.py (beautifulsoup4 for HTML parsing, URL rewriting for resources)
- [X] T012 Create FastAPI application entry point in src/main.py (app initialization, error handling middleware)
- [X] T013 Configure structured logging infrastructure in src/main.py (logging configuration with request URLs, response codes, timing metrics)
- [X] T014 Setup environment configuration management (PROXY_MAX_PAGE_SIZE, PROXY_TIMEOUT_SECONDS, PROXY_MAX_CONCURRENT_REQUESTS, PROXY_DEBUG)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Access Remote Web Pages (Priority: P1) 🎯 MVP

**Goal**: Enable users to submit URLs and have server fetch and display remote pages in their browser

**Independent Test**: Can be tested by entering a URL and verifying page content loads and displays correctly in browser

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T015 [P] [US1] Contract test for GET / endpoint in tests/contract/test_proxy_api.py (verify URL validation, HTTPS-only enforcement, HTML rendering)
- [X] T016 [P] [US1] Contract test for security (HTTPS-only, TLS validation, local network blocking) in tests/contract/test_security.py
- [X] T017 [P] [US1] Integration test for user journey (submit URL, fetch page, render HTML) in tests/integration/test_user_flows.py
- [X] T018 [P] [US1] Unit test for validator service in tests/unit/test_validator.py (URL format validation, HTTPS-only check, local network blocking)
- [X] T019 [P] [US1] Unit test for http_client service in tests/unit/test_http_client.py (async fetching, TLS 1.2+, certificate validation, 10s timeout)

### Implementation for User Story 1

- [X] T020 [US1] Implement GET / proxy endpoint in src/api/proxy.py (URL parameter handling, landing page with URL input form)
- [X] T021 [US1] Integrate validator service in src/api/proxy.py (validate ProxyRequest: HTTPS-only, no local network, URL format)
- [X] T022 [US1] Integrate http_client service in src/api/proxy.py (fetch FetchedPage: async HTTP request with TLS 1.2+, certificate validation, 10s timeout)
- [X] T023 [US1] Implement HTML rendering in src/api/proxy.py (render FetchedPage content in browser, handle errors with ErrorResponse)
- [X] T024 [US1] Add error handling for proxy endpoint in src/api/proxy.py (catch httpx errors, return ErrorResponse with error_code and user_message)
- [X] T025 [US1] Add logging for User Story 1 operations in src/api/proxy.py (log request URLs, response codes, timing metrics, errors)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Handle Page Resources (Priority: P2)

**Goal**: Enable loading of images, stylesheets, JavaScript files, and other resources through proxy

**Independent Test**: Can be tested by accessing a page with multiple resource types (images, CSS, JS) and verifying all load correctly

### Tests for User Story 2 ⚠️

- [X] T026 [P] [US2] Contract test for GET /proxy/{url} endpoint in tests/contract/test_proxy_api.py (verify resource fetching, Content-Type preservation)
- [X] T027 [P] [US2] Integration test for resource loading (fetch page with images, CSS, JS) in tests/integration/test_user_flows.py
- [X] T028 [P] [US2] Unit test for url_rewriter service in tests/unit/test_url_rewriter.py (HTML parsing, URL extraction, URL rewriting)

### Implementation for User Story 2

- [X] T029 [US2] Implement GET /proxy/{url} resource endpoint in src/api/proxy.py (decode URL parameter, fetch resource)
- [X] T030 [US2] Integrate url_rewriter service in src/api/proxy.py (parse HTML with beautifulsoup4, extract ResourceReferences)
- [X] T031 [US2] Implement URL rewriting in src/api/proxy.py (rewrite all resource URLs in FetchedPage content to route through proxy)
- [X] T032 [US2] Handle relative URL resolution in src/api/proxy.py (resolve relative URLs relative to base_url using urllib.parse)
- [X] T033 [US2] Preserve Content-Type headers in src/api/proxy.py (forward Content-Type from target server to client)
- [X] T034 [US2] Add error handling for resource endpoint in src/api/proxy.py (handle fetch errors, return ErrorResponse)
- [X] T035 [US2] Integrate URL rewriting with User Story 1 in src/api/proxy.py (call url_rewriter from proxy endpoint, return rewritten HTML)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Handle Navigation and (Priority: P3)

**Goal**: Enable browser back/forward buttons and URL-based navigation to work correctly

**Independent Test**: Can be tested by navigating through multiple pages and using browser navigation controls

### Tests for User Story 3 ⚠️

- [ ] T036 [P] [US3] Integration test for navigation (navigate multiple pages, use back/forward) in tests/integration/test_user_flows.py

### Implementation for User Story 3

- [ ] T037 [US3] Maintain URL in browser address bar in src/api/proxy.py (preserve URL in query parameter for navigation history)
- [ ] T038 [US3] Handle URL query parameter in GET / endpoint in src/api/proxy.py (auto-fetch page when URL provided in query parameter)
- [ ] T039 [US3] Support browser refresh in src/api/proxy.py (re-fetch current page on refresh)
- [ ] T040 [US3] Follow HTTP redirects in src/services/http_client.py (implement redirect chain following for 301, 302, 307, 308, limit to 10 redirects)
- [ ] T041 [US3] Add navigation logging in src/api/proxy.py (log navigation events: URL access, back/forward, refresh)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T042 [P] Implement GET /api/v1/health health check endpoint in src/api/proxy.py (lightweight endpoint for monitoring)
- [ ] T043 [P] Add unit tests for health check endpoint in tests/contract/test_proxy_api.py
- [ ] T044 Add performance monitoring metrics in src/main.py (track page fetch time, resource load time, redirect handling)
- [ ] T045 Security hardening in src/services/http_client.py (verify TLS 1.2+ minimum, reject self-signed certificates, certificate validation)
- [ ] T046 Add error tracking with stack traces in src/main.py (log technical details server-side only, not returned to users)
- [ ] T047 Code cleanup and refactoring in src/ (remove dead code, consolidate duplicate logic)
- [ ] T048 Update requirements.txt with exact dependency versions
- [ ] T049 Update .gitignore with Python-specific patterns (venv/, __pycache__/, .pytest_cache/)
- [ ] T050 Run quickstart.md validation (test installation instructions, server startup, example URLs)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P2): Can start after Foundational - Integrates with US1 (depends on US1 completion)
  - User Story 3 (P3): Can start after Foundational - Integrates with US1 (depends on US1 completion)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Depends on User Story 1 completion (integrates URL rewriting with US1)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on User Story 1 completion (builds on URL handling from US1)

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003, T004)
- All Foundational tasks marked [P] can run in parallel (T005, T006, T007, T008, T010)
- All tests for a user story marked [P] can run in parallel (within each story)
- Different user stories can be worked on in parallel by different team members (once dependencies are met)

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (TDD approach):
Task: "Contract test for GET / endpoint in tests/contract/test_proxy_api.py"
Task: "Contract test for security (HTTPS-only, TLS validation, local network blocking) in tests/contract/test_security.py"
Task: "Integration test for user journey (submit URL, fetch page, render HTML) in tests/integration/test_user_flows.py"
Task: "Unit test for validator service in tests/unit/test_validator.py"
Task: "Unit test for http_client service in tests/unit/test_http_client.py"

# Wait for all tests to fail (TDD requirement), then implement:
Task: "Implement GET / proxy endpoint in src/api/proxy.py"
# ... continue with implementation tasks
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Access Remote Web Pages)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo MVP if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Access Remote Web Pages)
   - Developer B: Wait for US1 completion, then User Story 2 (Handle Page Resources)
   - Developer C: Wait for US1 completion, then User Story 3 (Handle Navigation and State)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (TDD mandate from constitution)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- TDD approach is constitution-mandated - all tests must be written before implementation
