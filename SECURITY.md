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
