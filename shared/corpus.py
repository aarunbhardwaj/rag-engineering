DOCUMENTS = [
    # ── Product Documentation (docs-01 … docs-09) ─────────────────────────────
    {
        "id": "docs-01",
        "title": "Orion Analytics Platform Overview",
        "content": (
            "Orion Analytics is a cloud-native SaaS platform that provides real-time data analytics, "
            "visualization, and AI-powered insights for business intelligence teams. The platform integrates "
            "with over 50 data sources and offers a unified workspace. Core modules include the Analytics "
            "Engine, Anomaly Detector, Forecasting Engine, Custom Dashboard Builder, and API Gateway. Orion "
            "is built on a microservices architecture, supporting horizontal scaling for enterprise workloads. "
            "The platform exposes a RESTful API (v3) and a GraphQL endpoint for programmatic access. "
            "Organizations can deploy Orion in a shared-cloud SaaS model or in a private-cloud configuration "
            "via Orion Private Cloud."
        ),
        "source": "product-docs",
        "date": "2024-01-10",
        "tags": ["overview", "platform", "architecture", "api"],
        "section": "Getting Started",
    },
    {
        "id": "docs-02",
        "title": "Custom Dashboard Builder",
        "content": (
            "The Custom Dashboard Builder in Orion Analytics allows users to create interactive dashboards "
            "using a drag-and-drop interface. Widgets can be configured with chart type, date range, "
            "aggregation method, and filter expressions. Dashboards support real-time refresh intervals from "
            "5 seconds to 24 hours. Shared dashboards can be exported as PNG images or PDF reports. "
            "Role-based access control allows dashboard owners to share dashboards in view-only or edit mode. "
            "Dashboard templates are available for common use cases including sales funnel, infrastructure "
            "monitoring, and anomaly triage."
        ),
        "source": "product-docs",
        "date": "2024-01-15",
        "tags": ["dashboard", "visualization", "export", "widgets"],
        "section": "Dashboards",
    },
    {
        "id": "docs-03",
        "title": "Anomaly Detection: How It Works",
        "content": (
            "Orion's Anomaly Detection module uses an ensemble of machine learning models to identify unusual "
            "patterns in time-series data. The primary algorithm is a variant of Isolation Forest combined "
            "with LSTM-based sequence modeling. During the training phase, the system builds a statistical "
            "baseline from 30 days of historical data. At inference time, each new data point is scored "
            "against the baseline; points more than 3 standard deviations from the expected range are flagged "
            "as anomalies. Users can configure sensitivity thresholds and set up alert rules based on anomaly "
            "scores. The system automatically retrains weekly to adapt to seasonal trends and data drift."
        ),
        "source": "product-docs",
        "date": "2024-02-01",
        "tags": ["anomaly-detection", "machine-learning", "time-series", "algorithms"],
        "section": "Analytics",
    },
    {
        "id": "docs-04",
        "title": "Forecasting Engine Reference",
        "content": (
            "The Orion Forecasting Engine generates time-series predictions using a hybrid model that combines "
            "Facebook Prophet with gradient boosting residual correction. Users specify a forecast horizon "
            "(1 day to 180 days) and a target metric. The engine automatically detects seasonality components "
            "(daily, weekly, monthly, annual) and incorporates external regressors defined by the user. "
            "Forecast outputs include point estimates, 80 percent confidence bands, and 95 percent confidence "
            "bands. Results are available via the Forecasting API endpoint: GET /api/v3/forecasts/{metric_id}. "
            "Model performance is tracked via MAPE and RMSE metrics visible in the model audit log."
        ),
        "source": "product-docs",
        "date": "2024-02-10",
        "tags": ["forecasting", "time-series", "prophet", "api"],
        "section": "Analytics",
    },
    {
        "id": "docs-05",
        "title": "API Gateway: Authentication and Rate Limiting",
        "content": (
            "All Orion Analytics API endpoints are secured through the API Gateway. Authentication uses OAuth "
            "2.0 with JWT bearer tokens. Tokens expire after 3600 seconds by default; refresh tokens are "
            "valid for 30 days. Rate limits are enforced per API key: 1000 requests per minute for Standard "
            "plan, 5000 for Professional, and 20000 for Enterprise. When you exceed the rate limit, the API "
            "returns HTTP 429 with a Retry-After header specifying the number of seconds to wait. API keys "
            "are managed in Settings > API Keys. Use the header Authorization: Bearer TOKEN on every request."
        ),
        "source": "product-docs",
        "date": "2024-02-20",
        "tags": ["api", "authentication", "rate-limiting", "oauth"],
        "section": "API Reference",
    },
    {
        "id": "docs-06",
        "title": "User Management and Role-Based Access Control",
        "content": (
            "Orion Analytics supports four built-in roles: Viewer, Analyst, Editor, and Admin. Viewers can "
            "access dashboards in read-only mode. Analysts can create and edit reports and run ad-hoc queries. "
            "Editors have full access to dashboards, data connections, and alert rules. Admins can manage "
            "users, billing, API keys, and organization settings. Custom roles can be defined by combining "
            "permissions from a list of 34 granular permissions. SAML 2.0 single sign-on and SCIM user "
            "provisioning are supported for Enterprise accounts. User audit logs are retained for 12 months "
            "and can be exported in CSV format."
        ),
        "source": "product-docs",
        "date": "2024-03-01",
        "tags": ["users", "rbac", "permissions", "security"],
        "section": "Administration",
    },
    {
        "id": "docs-07",
        "title": "Configuring Alert Rules",
        "content": (
            "Alert rules in Orion Analytics define conditions under which notifications are sent to users or "
            "external systems. Each rule specifies a metric, a comparison operator (greater than, less than, "
            "equals, or anomaly-score-exceeds), a threshold value, and a notification channel (email, Slack, "
            "PagerDuty, or webhook). Alert rules can be duplicated and modified across environments using the "
            "API: PUT /api/v3/alerts/{alert_id}. Notifications include a link to the relevant dashboard and "
            "a summary of the triggering data points. Muting schedules prevent alerts during planned "
            "maintenance windows."
        ),
        "source": "product-docs",
        "date": "2024-03-10",
        "tags": ["alerts", "notifications", "monitoring", "webhooks"],
        "section": "Monitoring",
    },
    {
        "id": "docs-08",
        "title": "Setting Up CSV Data Connectors",
        "content": (
            "Orion Analytics can ingest data from CSV files via the CSV Data Connector. To configure a CSV "
            "connector: navigate to Settings > Data Connectors > New Connector, select CSV as the source "
            "type, and upload a sample file for schema inference. Orion will auto-detect column types "
            "(string, integer, float, date, boolean). You can override detected types in the schema editor. "
            "Scheduled imports can be configured to pull from an SFTP endpoint or an S3 bucket at intervals "
            "from 1 minute to 24 hours. For large files (over 1 GB), use the bulk import API endpoint: "
            "POST /api/v3/connectors/{connector_id}/bulk-import with a signed upload URL. The connector "
            "enforces a maximum of 10 million rows per table."
        ),
        "source": "product-docs",
        "date": "2024-03-20",
        "tags": ["data-connectors", "csv", "ingestion", "sftp", "s3"],
        "section": "Data Connectors",
    },
    {
        "id": "docs-09",
        "title": "API and Database Data Connectors",
        "content": (
            "Orion Analytics supports native database connectors for PostgreSQL, MySQL, Snowflake, BigQuery, "
            "and Redshift. To add a database connector: go to Settings > Data Connectors > New Connector, "
            "select your database type, and enter connection credentials. Connections are secured via SSL/TLS; "
            "SSH tunnel connections are supported for on-premises databases. For REST API connectors, configure "
            "the base URL, authentication type (API key, OAuth 2.0, or Basic Auth), and pagination strategy "
            "(cursor, offset, or link header). API connectors support JSONPath and jq expressions for data "
            "extraction. Relationship mapping between tables is auto-detected for relational databases. Custom "
            "SQL queries can be saved as virtual tables in Orion."
        ),
        "source": "product-docs",
        "date": "2024-04-01",
        "tags": ["data-connectors", "database", "api", "postgresql", "snowflake"],
        "section": "Data Connectors",
    },
    # ── Support Articles (support-01 … support-09) ────────────────────────────
    {
        "id": "support-01",
        "title": "Troubleshooting Login and Authentication Issues",
        "content": (
            "If you cannot log in to Orion Analytics, follow these steps: 1. Confirm your email address is "
            "correct. 2. Click Forgot Password and reset via the link sent to your inbox. 3. If using SSO, "
            "contact your identity provider to verify your SAML assertions are correctly configured. "
            "4. Check that your account is not locked — accounts lock after 5 failed attempts for 15 minutes. "
            "5. Clear browser cookies and cache, then retry. If the issue persists after these steps, contact "
            "support at support@orionanalytics.io with your account email and organization ID."
        ),
        "source": "support",
        "date": "2024-01-20",
        "tags": ["login", "authentication", "sso", "troubleshooting"],
        "section": "Account",
    },
    {
        "id": "support-02",
        "title": "Dashboard Loading Slowly or Not Rendering",
        "content": (
            "If your Orion Analytics dashboard takes more than 10 seconds to load: 1. Check widget query "
            "complexity — widgets with unbounded date ranges and no index on the time column are the most "
            "common cause. 2. Reduce widget count — dashboards with more than 25 widgets may experience "
            "rendering delays. 3. Enable query caching: Dashboard Settings > Performance > Enable Cache "
            "(TTL: 5 minutes recommended). 4. Check the Data Connector health indicator — a yellow or red "
            "indicator means the source query is running slowly. If the issue persists across multiple "
            "dashboards, check the platform status page at status.orionanalytics.io."
        ),
        "source": "support",
        "date": "2024-01-25",
        "tags": ["dashboard", "performance", "troubleshooting", "caching"],
        "section": "Dashboards",
    },
    {
        "id": "support-03",
        "title": "Alert Not Triggering When Expected",
        "content": (
            "If your alert rule is not sending notifications despite the condition being met: 1. Verify the "
            "alert rule is enabled (the toggle in the rule list). 2. Check the muting schedule — alerts may "
            "be silenced during a maintenance window. 3. Confirm the notification channel credentials are "
            "valid: go to Settings > Notification Channels and click Test. 4. Check the evaluation interval "
            "— rules evaluate at most every 60 seconds by default; reduce to 15 seconds for high-frequency "
            "data. 5. Inspect the alert firing history in Alerts > History to see if the alert fired but "
            "the notification delivery failed."
        ),
        "source": "support",
        "date": "2024-02-05",
        "tags": ["alerts", "notifications", "troubleshooting"],
        "section": "Monitoring",
    },
    {
        "id": "support-04",
        "title": "Data Sync Delays and Stale Data",
        "content": (
            "If your data connector shows data that is more than 5 minutes behind real time: 1. Check the "
            "connector sync interval in Settings > Data Connectors. For near-real-time data, set the interval "
            "to 1 minute (minimum available). 2. Verify the source system is not rate-limiting Orion — check "
            "the connector error log for HTTP 429 or source-specific throttling errors. 3. For database "
            "connectors, check the indexing on timestamp columns used by Orion incremental sync queries. "
            "4. If using Snowflake, enable the Orion Snowflake Partner Connect option to use native CDC "
            "streams. 5. Contact support if delays exceed 30 minutes and no connector errors are visible."
        ),
        "source": "support",
        "date": "2024-02-15",
        "tags": ["data-sync", "connectors", "troubleshooting", "latency"],
        "section": "Data Connectors",
    },
    {
        "id": "support-05",
        "title": "API Rate Limit Errors (HTTP 429)",
        "content": (
            "When your integration receives HTTP 429 Too Many Requests from the Orion Analytics API: "
            "1. Inspect the Retry-After header in the response — wait that many seconds before retrying. "
            "2. Review your current plan rate limits: Standard (1000/min), Professional (5000/min), "
            "Enterprise (20000/min). 3. Implement exponential backoff starting at 1 second, doubling on "
            "each retry up to 60 seconds. 4. Batch API calls where possible — bulk endpoints accept up to "
            "500 entities per request. 5. Use the API usage dashboard in Settings > API Keys > Usage to "
            "identify which endpoints are consuming the most quota. Upgrade to Enterprise for higher limits."
        ),
        "source": "support",
        "date": "2024-02-20",
        "tags": ["api", "rate-limiting", "http-429", "troubleshooting"],
        "section": "API Reference",
    },
    {
        "id": "support-06",
        "title": "Missing Data Points in Charts",
        "content": (
            "If your chart displays gaps or shows fewer data points than expected: 1. Check the connector's "
            "last successful sync time. If it is older than the sync interval, the connector is failing "
            "silently — review error logs. 2. Verify the date range selector on the widget matches the range "
            "in which data was ingested. 3. For sparse data (weekly events), switch the chart aggregation "
            "from Average to Sum with null-fill set to 0. 4. If using anomaly score overlays, gaps in the "
            "score line indicate the model had insufficient baseline data — ensure at least 30 days of "
            "historical data exists. 5. Check data retention policy settings — some plans retain only 90 "
            "days of raw data."
        ),
        "source": "support",
        "date": "2024-02-25",
        "tags": ["charts", "data-gaps", "troubleshooting", "visualization"],
        "section": "Dashboards",
    },
    {
        "id": "support-07",
        "title": "Error Code OA-4051: Connection Timeout on Data Connector",
        "content": (
            "Error code OA-4051 indicates that the Orion Analytics data connector failed to establish a "
            "connection to the source system within the configured timeout period (default: 30 seconds). "
            "Common causes: 1. The source database or API endpoint is temporarily unavailable or overloaded. "
            "2. A firewall rule is blocking outbound connections from Orion IP ranges (see the IP allowlist "
            "in the Help Center). 3. SSL certificate validation failed — ensure the source endpoint uses a "
            "valid, non-expired certificate. 4. The connection credentials have changed (password rotation "
            "or API key revocation). To resolve: verify the source is reachable, update credentials in "
            "Settings > Data Connectors > Edit, and click Test Connection. If error code OA-4051 recurs "
            "during scheduled syncs after a successful test, reduce sync frequency or increase the timeout "
            "in advanced connector settings."
        ),
        "source": "support",
        "date": "2024-03-05",
        "tags": ["error-code", "OA-4051", "connectivity", "troubleshooting", "data-connector"],
        "section": "Data Connectors",
    },
    {
        "id": "support-08",
        "title": "Dashboard Export Not Working",
        "content": (
            "If the Export button on your dashboard produces no file or shows an error: 1. Confirm your "
            "account role permits exports — Viewer-role accounts cannot export dashboards. 2. For PNG export, "
            "ensure no widget contains a Live Map or embedded iframe element, which are not supported in "
            "static exports. 3. Check the export job queue: go to Settings > Export History. If your export "
            "shows Status: Failed, click View Error to see the specific failure reason. 4. Large dashboards "
            "(more than 30 widgets) may time out during export — try exporting individual widgets using the "
            "widget kebab menu. 5. If you receive a blank export, disable ad-blockers and browser extensions "
            "that intercept canvas rendering. For PDF-specific issues see the PDF export troubleshooting "
            "article."
        ),
        "source": "support",
        "date": "2024-03-15",
        "tags": ["dashboard", "export", "troubleshooting", "pdf", "png"],
        "section": "Dashboards",
    },
    {
        "id": "support-09",
        "title": "PDF Export Error: Rendering Timeout or Blank Pages",
        "content": (
            "PDF export errors in Orion Analytics dashboards fall into three common categories. Rendering "
            "timeout: the PDF renderer waits up to 60 seconds per page; complex dashboards with heavy data "
            "queries may time out. Solution: pre-cache the dashboard by loading it in the browser before "
            "triggering PDF export, or reduce the visible date range. Blank pages: caused by widgets in a "
            "loading or error state at export time — ensure all widgets display data before exporting. Font "
            "embedding issues: custom fonts configured via CSS overrides may not embed in exported PDFs — "
            "switch to system fonts (Arial, Helvetica, or system-ui) in Dashboard Settings > Theme. For "
            "persistent PDF export failures, contact support and include the export job ID from Settings > "
            "Export History."
        ),
        "source": "support",
        "date": "2024-03-20",
        "tags": ["pdf", "export", "troubleshooting", "rendering", "dashboard"],
        "section": "Dashboards",
    },
    # ── Blog Posts (blog-01 … blog-09) ────────────────────────────────────────
    {
        "id": "blog-01",
        "title": "Introducing Orion Analytics: The All-in-One Business Intelligence Platform",
        "content": (
            "We built Orion Analytics because we were tired of stitching together five different tools to get "
            "a single coherent view of our data. Orion brings together ingestion, transformation, "
            "visualization, anomaly detection, and forecasting under one roof, reducing time-to-insight and "
            "data-stack complexity. In this post we walk through the key design decisions: a streaming-first "
            "ingestion layer, a columnar storage engine optimized for analytical queries, and an ML inference "
            "service that runs inside the same data plane as your queries. The result is a platform where "
            "building a dashboard from raw data takes minutes, not days. Orion is now generally available "
            "for teams of all sizes."
        ),
        "source": "blog",
        "date": "2023-09-01",
        "tags": ["announcement", "platform", "architecture", "overview"],
        "section": "Engineering",
    },
    {
        "id": "blog-02",
        "title": "How We Built Anomaly Detection in Orion: An Engineering Deep Dive",
        "content": (
            "Building production-grade anomaly detection is harder than it looks. In this post we describe "
            "the engineering decisions behind Orion's Anomaly Detection module. We evaluated three "
            "approaches: statistical (Z-score and IQR), unsupervised ML (Isolation Forest and One-Class "
            "SVM), and deep learning (LSTM autoencoders). We landed on an ensemble: Isolation Forest for "
            "univariate series because it is fast and parameter-lite, and LSTM autoencoders for multivariate "
            "data where inter-metric correlations matter. The main engineering challenge was latency — we "
            "need inference in under 100ms for real-time alerting. We solved this by pre-computing rolling "
            "baseline statistics offline and caching them in Redis. False positive rate dropped from 12 "
            "percent to 3.1 percent after adding a smoothing layer that suppresses anomalies unless three "
            "consecutive points score above the threshold."
        ),
        "source": "blog",
        "date": "2023-10-15",
        "tags": ["anomaly-detection", "engineering", "machine-learning", "lstm", "isolation-forest"],
        "section": "Engineering",
    },
    {
        "id": "blog-03",
        "title": "Forecasting in Production: Lessons from Scaling the Orion Forecasting Engine",
        "content": (
            "When we first shipped the Forecasting Engine, it handled forecasts for a few hundred metrics. "
            "Today it handles millions daily. The biggest scaling challenge was model management — each "
            "metric gets its own trained Prophet model with residual correction. We moved from on-demand "
            "training to a pre-computed model store backed by a time-series key-value store. Stale model "
            "detection runs as a background job: if a metric's data distribution shifts (KL divergence "
            "greater than 0.15), the model is queued for retraining. We also introduced ensemble merging — "
            "three separately trained models vote via a weighted average where the weight is the inverse of "
            "in-sample MAPE. This cut forecast errors by 18 percent in production."
        ),
        "source": "blog",
        "date": "2023-11-01",
        "tags": ["forecasting", "engineering", "scaling", "prophet", "production"],
        "section": "Engineering",
    },
    {
        "id": "blog-04",
        "title": "Integrating Orion Analytics into Your Modern Data Stack",
        "content": (
            "Orion Analytics sits at the consumption layer of your data stack — it reads from your warehouse "
            "and operational databases. The most common integration patterns are: dbt plus Orion (run dbt "
            "transformations in Snowflake or BigQuery, then point Orion's database connector at the output "
            "schema); Reverse ETL with Census or Hightouch to sync Orion forecast outputs back to your CRM; "
            "and event stream analytics connecting Orion to Kafka or Kinesis via the streaming connector "
            "(Enterprise plan). We also provide a Terraform provider for infrastructure-as-code deployments "
            "of Orion connectors and dashboards, so your analytics infrastructure is version-controlled."
        ),
        "source": "blog",
        "date": "2023-12-01",
        "tags": ["integrations", "data-stack", "dbt", "kafka", "terraform"],
        "section": "Engineering",
    },
    {
        "id": "blog-05",
        "title": "Alert Fatigue and How to Fight It With Orion",
        "content": (
            "Alert fatigue is the silent killer of on-call culture. When every metric has a threshold alert, "
            "engineers start ignoring the noise and miss the signal. In Orion we address this at three "
            "levels. First, use anomaly-score alerts instead of threshold alerts wherever possible: the "
            "model adapts to seasonal patterns, reducing weekend false positives by up to 80 percent. "
            "Second, configure alert deduplication — if the same root cause is triggering five related "
            "metric alerts, group them into a single incident. Third, use alert severity tiers: critical "
            "(PagerDuty, wake someone up), warning (Slack channel), and info (daily digest email). Teams "
            "using all three layers reduce weekly alert volume by 70 percent while maintaining detection "
            "quality."
        ),
        "source": "blog",
        "date": "2024-01-05",
        "tags": ["alerts", "monitoring", "best-practices", "on-call"],
        "section": "Best Practices",
    },
    {
        "id": "blog-06",
        "title": "Building Dashboards That Tell a Story",
        "content": (
            "A great dashboard communicates a narrative, not just numbers. In Orion we encourage a "
            "three-panel layout: a summary row at the top for executives (single KPIs with trend arrows), "
            "a detail section in the middle for analysts (time-series charts and breakdown tables), and a "
            "drill-down section at the bottom for engineers (raw query outputs and anomaly overlays). Use "
            "the Orion annotation feature to add context callouts when a deployment happens and a metric "
            "spikes. Dashboard storytelling also means knowing what to leave out: every widget should answer "
            "a specific question. If you cannot articulate the question a widget answers, remove it."
        ),
        "source": "blog",
        "date": "2024-01-20",
        "tags": ["dashboards", "visualization", "best-practices", "design"],
        "section": "Best Practices",
    },
    {
        "id": "blog-07",
        "title": "Scaling Orion for Enterprise: Multi-Tenancy and Data Isolation",
        "content": (
            "Enterprise deployments of Orion require strict data isolation between business units. Orion "
            "supports three isolation models: shared schema (fast, less isolated), separate schema per "
            "tenant (balanced), and separate database cluster per tenant (maximum isolation, recommended "
            "for regulated industries). For teams with strict compliance requirements (SOC 2, HIPAA, ISO "
            "27001), we recommend the dedicated cluster model paired with customer-managed encryption keys "
            "using AWS KMS or GCP Cloud KMS. Network isolation is enforced via VPC peering or AWS "
            "PrivateLink. All inter-service communication inside an Orion cluster uses mTLS. Our largest "
            "enterprise deployment runs 2,400 tenants on a single cluster with row-level security enforced "
            "at the storage layer."
        ),
        "source": "blog",
        "date": "2024-02-15",
        "tags": ["enterprise", "security", "multi-tenancy", "compliance", "encryption"],
        "section": "Engineering",
    },
    {
        "id": "blog-08",
        "title": "HyDE and Query Expansion: Improving Semantic Search in Analytics Platforms",
        "content": (
            "One underexplored area of analytics platforms is the natural-language search interface where "
            "users type questions and expect relevant dashboards or reports to surface. Traditional keyword "
            "search struggles with intent. Semantic search (dense vector retrieval) is better but still has "
            "a fundamental asymmetry: a short query like 'revenue drop last Tuesday' is geometrically far "
            "from a long dashboard description in embedding space. One approach to close this gap is "
            "Hypothetical Document Embedding (HyDE): instead of embedding the question, we ask an LLM to "
            "write a fake answer passage, then embed that. The fake answer looks like a document, so it "
            "lands closer to real documents in vector space. We saw a 22 percent improvement in top-1 "
            "precision in experiments with Orion's internal search."
        ),
        "source": "blog",
        "date": "2024-03-01",
        "tags": ["search", "rag", "hyde", "semantic-search", "nlp"],
        "section": "Engineering",
    },
    {
        "id": "blog-09",
        "title": "Graph-Based Analytics: Traversing Relationships in Orion Data",
        "content": (
            "Flat tables are great for aggregations but poor for exploring relationships. In Orion's upcoming "
            "Graph Analytics module, users can define relationship schemas between entities — for example, "
            "a Product entity connected to a Revenue metric and a Customer Segment entity. Graph traversal "
            "queries then answer questions like 'Which product categories drove revenue decline for "
            "enterprise customers in Q3?' that would require multiple SQL joins otherwise. Internally we "
            "represent the graph using a compressed adjacency list backed by Apache Arrow. For large graphs "
            "(over 10 million edges), we apply graph partitioning using the METIS algorithm. The Graph "
            "Analytics module is planned for general availability in Q4 2025 alongside the v3.0 release."
        ),
        "source": "blog",
        "date": "2024-04-01",
        "tags": ["graph-analytics", "relationships", "knowledge-graph", "roadmap"],
        "section": "Engineering",
    },
    # ── Changelog Entries (changelog-01 … changelog-09) ──────────────────────
    {
        "id": "changelog-01",
        "title": "Orion Analytics v2.0 Release Notes",
        "content": (
            "Version 2.0 is a major release introducing Anomaly Detection and the Forecasting Engine as "
            "generally available features. Anomaly Detection: moved from beta to GA; added threshold "
            "configuration UI and alert integration. Forecasting Engine: added support for external "
            "regressors and holiday calendars. Dashboard Builder: new drag-and-drop layout engine replacing "
            "the fixed-grid system. API v3: new RESTful API replacing the deprecated v2 API (v2 will be "
            "sunset in 6 months). Data Connectors: added support for Snowflake and BigQuery native "
            "connectors. Bug fixes: resolved 23 reported issues from beta including dashboard rendering "
            "race conditions and connector auth token refresh failures."
        ),
        "source": "changelog",
        "date": "2023-06-01",
        "tags": ["v2.0", "release", "anomaly-detection", "forecasting", "api"],
        "section": "Changelog",
    },
    {
        "id": "changelog-02",
        "title": "Orion Analytics v2.1 Release Notes",
        "content": (
            "Version 2.1 focuses on performance and reliability improvements. Forecasting Engine: up to 3x "
            "faster training time via model parallelization; added MAPE and RMSE tracking to the model "
            "audit log. Dashboard Builder: improved real-time refresh for dashboards with more than 15 "
            "widgets; reduced re-render flicker. Anomaly Detection: reduced false-positive rate by 2.4 "
            "percentage points via improved baseline smoothing. API Gateway: added request-level tracing "
            "via X-Orion-Trace-ID header. Data Connectors: fixed a race condition in incremental sync that "
            "caused duplicate rows under high concurrency. Security: patched three low-severity CVEs in "
            "the export rendering service."
        ),
        "source": "changelog",
        "date": "2023-09-15",
        "tags": ["v2.1", "release", "performance", "forecasting", "security"],
        "section": "Changelog",
    },
    {
        "id": "changelog-03",
        "title": "Orion Analytics v2.3 Release Notes",
        "content": (
            "Version 2.3 introduces the Custom Dashboard Templates library and improvements to the Data "
            "Connectors framework. Custom Dashboard Templates: 12 pre-built templates for common use cases "
            "are now available in the Template Gallery. Data Connectors: REST API connector now supports "
            "OAuth 2.0 PKCE flow for browser-based integrations; added jq expressions for JSON path "
            "extraction. Alert Rules: new multi-condition alerts allow combining up to 5 conditions with "
            "AND/OR logic. Forecasting Engine: added automatic outlier removal during model training. "
            "Anomaly Detection: added multi-metric correlation view to the anomaly triage dashboard. "
            "User Management: SCIM provisioning is now available on Professional and Enterprise plans."
        ),
        "source": "changelog",
        "date": "2023-12-15",
        "tags": ["v2.3", "release", "dashboard-templates", "connectors", "alerts"],
        "section": "Changelog",
    },
    {
        "id": "changelog-04",
        "title": "Orion Analytics v2.4 Release Notes",
        "content": (
            "Version 2.4 introduces significant enhancements to the Anomaly Detection module and the API "
            "Gateway. Anomaly Detection: added multivariate anomaly detection for correlated metrics; new "
            "root-cause attribution feature identifies which sub-metric drove the anomaly. API Gateway: "
            "new rate-limit tiers for Enterprise customers; added API key scoping (read-only, write, admin). "
            "Custom Dashboards: added PDF export scheduling — dashboards can now be automatically emailed "
            "as PDF reports on a configured schedule. Data Connectors: CSV connector now supports automatic "
            "schema evolution when new columns are added. Performance: query execution time reduced by 15 "
            "percent via new columnar index compression."
        ),
        "source": "changelog",
        "date": "2024-02-15",
        "tags": ["v2.4", "release", "anomaly-detection", "api-gateway", "pdf-export"],
        "section": "Changelog",
    },
    {
        "id": "changelog-05",
        "title": "Orion Analytics v2.5 Release Notes",
        "content": (
            "Version 2.5 introduces the Forecasting Engine v2, major updates to Custom Dashboards, and a "
            "new streaming data connector. Forecasting Engine v2: replaced the residual correction layer "
            "with a Temporal Fusion Transformer model for improved accuracy on irregular time series; "
            "forecast confidence intervals are now calibrated via conformal prediction. Custom Dashboards: "
            "new conditional formatting rules allow table cells to change color based on metric thresholds; "
            "added sparkline mini-charts to KPI widgets. Streaming Connector: new Apache Kafka connector "
            "available on Enterprise plan for sub-second data latency. Data Connectors: database connector "
            "now supports incremental CDC via Debezium for PostgreSQL and MySQL."
        ),
        "source": "changelog",
        "date": "2024-05-01",
        "tags": ["v2.5", "release", "forecasting", "streaming", "kafka", "dashboards"],
        "section": "Changelog",
    },
    {
        "id": "changelog-06",
        "title": "Orion Analytics v2.6 Release Notes",
        "content": (
            "Version 2.6 delivers improvements to the API Gateway and Data Connectors and introduces the "
            "Graph Analytics preview. API Gateway: new GraphQL endpoint at /graphql supporting queries "
            "across all Orion data models; WebSocket subscriptions added for real-time dashboard data "
            "feeds. Data Connectors: API connector now supports automatic pagination with link-header, "
            "cursor, and offset strategies; added rate-limit-aware retry logic. Graph Analytics (preview): "
            "users can define entity relationship schemas and run graph traversal queries; available to "
            "Enterprise customers in the early access program. Custom Dashboards: new Sankey chart widget "
            "for flow visualization; improved mobile responsive layout. Anomaly Detection: added "
            "explainability panel showing the top contributing features for each flagged anomaly."
        ),
        "source": "changelog",
        "date": "2024-08-01",
        "tags": ["v2.6", "release", "api-gateway", "graph-analytics", "graphql"],
        "section": "Changelog",
    },
    {
        "id": "changelog-07",
        "title": "Orion Analytics v2.7 Release Notes",
        "content": (
            "Version 2.7 focuses on enterprise security, compliance enhancements, and Forecasting Engine "
            "stability. Security: customer-managed encryption keys (CMEK) are now supported on Enterprise "
            "plan using AWS KMS, GCP Cloud KMS, and Azure Key Vault. Audit logging expanded to cover all "
            "API key operations and connector credential changes. Forecasting Engine: model drift detection "
            "threshold is now configurable per metric; added support for multiple seasonality components "
            "in a single model. Custom Dashboards: new read-only sharing links with optional password "
            "protection; sharing link expiry configurable from 1 hour to 90 days. Data Connectors: Redshift "
            "connector upgraded to use Redshift Data API instead of JDBC."
        ),
        "source": "changelog",
        "date": "2024-10-15",
        "tags": ["v2.7", "release", "security", "forecasting", "cmek"],
        "section": "Changelog",
    },
    {
        "id": "changelog-08",
        "title": "Orion Analytics v2.8 Release Notes",
        "content": (
            "Version 2.8 introduces the Natural Language Query interface (beta), improvements to the Custom "
            "Dashboard Builder, and API Gateway performance upgrades. Natural Language Query (beta): users "
            "can now type questions in plain English to retrieve relevant dashboards, reports, and metrics "
            "using semantic search powered by vector embeddings. Custom Dashboard Builder: drag-to-resize "
            "columns now supports fractional grid units; added a new Heatmap widget for time-of-day and "
            "day-of-week pattern visualization. API Gateway: median latency reduced by 22ms via connection "
            "pooling; added batch endpoint POST /api/v3/metrics/batch. Alert Rules: added label-based "
            "routing so alerts are routed to different channels based on metric labels."
        ),
        "source": "changelog",
        "date": "2025-01-10",
        "tags": ["v2.8", "release", "nlp", "dashboards", "api-gateway", "semantic-search"],
        "section": "Changelog",
    },
    {
        "id": "changelog-09",
        "title": "Orion Analytics v2.9 Release Notes",
        "content": (
            "Version 2.9 delivers major improvements to the Graph Analytics module (now GA on Enterprise), "
            "the Forecasting Engine, and platform-wide performance. Graph Analytics (GA): entity-relationship "
            "schemas fully supported with a visual schema editor; graph traversal queries available via "
            "GET /api/v3/graph/traverse; export to Gephi and Neo4j formats added. Forecasting Engine: "
            "multi-step-ahead forecasting with individual confidence intervals per step; added scenario "
            "modeling for what-if regressor values. Custom Dashboards: AI-generated dashboard layout "
            "suggestions based on connected data schema (beta); improved accessibility with WCAG 2.1 AA "
            "compliance. Data Connectors: dbt Cloud connector added for direct integration with dbt Cloud "
            "jobs and exposures. Performance: 35 percent reduction in p99 query latency."
        ),
        "source": "changelog",
        "date": "2025-03-01",
        "tags": ["v2.9", "release", "graph-analytics", "forecasting", "dbt"],
        "section": "Changelog",
    },
]
