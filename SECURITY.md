# Security

Report a suspected issue privately using GitHub's private vulnerability report
if enabled. Otherwise request a private contact channel without posting the
details publicly. Include the version, impact and a minimal synthetic fixture;
never attach private artwork, API keys, camera/microphone captures, or C2PA
reports with identity information.

Run helpers on trusted local files and use the Chromium probe only with a
trusted loopback app in an isolated test environment. The probe configures
fake media devices and auto-grants the browser's synthetic camera/microphone
permission; it does not grant your app's own consent except for UI controls
you explicitly select. Use no real sensor input. Browser route guards and CSP
observations are diagnostics, not isolation against an untrusted page. They
do not verify OS traffic, WebRTC, or browser-process traffic. Use an independent
network boundary when a no-egress requirement applies.

A file hash proves byte equality, not authorship or permission. The SBOM and
C2PA helpers flag items for human review; a zero exit code is not a clearance
or signature verification. Use independent proof before redistributing assets.

## Local export boundary

Use an isolated account or offline VM for third-party binaries. Verify upstream hashes and licenses before use. A temporary Java home does not isolate code. Never point APP, PYTHONPATH, the PSD path or a model manifest at untrusted content. JVM imports and the Python parser are executable dependencies. Header inspection cannot make hostile binary input safe. Use fresh private output paths and keep inventory filenames, comparison sheets and stderr private. A write failure may leave an incomplete directory.

The optional MCP wrapper exposes a single preconfigured local export over stdio. Do not grant it network access, repository credentials, arbitrary client-controlled paths or a shared writable store. No native MCP bearer token is required by this wrapper. A public branch must contain only source, synthetic tests and documentation. Inspect all staged paths and contents, including author metadata, before pushing.
