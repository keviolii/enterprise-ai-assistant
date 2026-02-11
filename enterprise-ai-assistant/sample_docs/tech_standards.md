# Engineering Technical Standards

## API Design Standards

All APIs must follow RESTful conventions. Use JSON for request and response bodies. API versioning is done via URL path (e.g., /api/v1/resource). All endpoints must return appropriate HTTP status codes. Error responses must include a "detail" field with a human-readable message. Rate limiting must be implemented on all public-facing endpoints.

## Code Review Requirements

All code changes require at least one peer review before merging to the main branch. Reviewers should check for correctness, test coverage, security vulnerabilities, and adherence to coding standards. Code reviews should be completed within 24 business hours of submission. Authors must address all review comments before merging.

## Testing Standards

All new features must include unit tests with a minimum of 80% code coverage. Integration tests are required for all API endpoints. End-to-end tests should cover critical user journeys. Tests must pass in the CI/CD pipeline before any merge to the main branch. Load testing is required before major releases.

## Database Standards

PostgreSQL is the standard database for all new services. All schema changes must be managed through migration files (Alembic for Python projects). Indexes must be created for frequently queried columns. All queries must use parameterized statements to prevent SQL injection. Database backups run every 6 hours with 30-day retention.

## Security Standards

All services must implement authentication and authorization. API keys are the minimum requirement; OAuth2 is preferred for user-facing applications. Secrets must never be committed to version control — use environment variables or a secrets manager. All dependencies must be scanned for known vulnerabilities weekly. HTTPS is mandatory for all production endpoints.

## Deployment Standards

All services must be containerized using Docker. Deployments are managed through CI/CD pipelines (GitHub Actions). Blue-green deployment strategy is used for zero-downtime releases. All deployments to production require approval from at least one team lead. Rollback procedures must be documented and tested quarterly.

## Monitoring and Logging

All services must emit structured JSON logs. Application metrics must be exposed via a /metrics endpoint. Alerts must be configured for error rates exceeding 1% and latency exceeding P99 thresholds. On-call engineers must acknowledge alerts within 15 minutes during business hours.
