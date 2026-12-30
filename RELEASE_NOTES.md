# OC release notes

Changes since [OC RELEASE.2026-12-15T19-14-39Z](https://github.com/soulteary/oc/releases/tag/RELEASE.2026-12-15T19-14-39Z).

- Use [OtterIO SDK v7.3.6](https://github.com/soulteary/otterio-sdk/releases/tag/v7.3.6) for S3 operations, including its fixes for multipart checksums and endpoint handling.
- Update crc64nvme to v1.1.7 and md5-simd to v1.2.5. The server and admin module follows [OtterIO 4eace1e3aebb](https://github.com/soulteary/otterio/commit/4eace1e3aebb5e91125f633674a06d36fc86de73).
- Refresh the shared CLI framework to v3.17.1 and align builds and checks on Go 1.27.5.

The argument adapter preserves literal separators and empty arguments when flag parsing is disabled.

The Go module remains `github.com/soulteary/mc`. The [compatibility manifest](https://github.com/soulteary/oc/blob/main/docs/compatibility.json) records the build dependencies. Select a server and client pair covered by the [release acceptance procedure](https://github.com/soulteary/oc/blob/main/docs/console-release-acceptance.md).
