# Security

Use the local dashboard on loopback only; do not expose the development HTTP server to the internet. Inputs are processed in memory and not persisted. The UI escapes report data as text and rejects non-local origins. Fonts may be malformed or adversarial; only analyze files you trust. The tool does not provide a malware scanner or sandbox for hostile fonts.

The optional browser CLI opens explicitly supplied pages. Only audit sites you are authorized to inspect, and use a safe browsing environment for untrusted URLs. It is intentionally not exposed as a network API. No telemetry or credentials are included.

Report suspected security issues privately to the repository maintainer once the repository is published; do not post sensitive examples.
