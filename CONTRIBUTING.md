# Contributing

Run the backend tests from `backend` with `python -m unittest discover -s tests -v`.

From `web`, run `npm ci --no-audit`, `npm run lint`, `npm test` and `npm run build`.

For Android, use Gradle 8.14 and JDK 17 or newer from `android` to run `gradle :app:testDebugUnitTest :app:assembleDebug`.

Describe changes, test results and platform limitations in the pull request. Keep generated files and machine-specific reports out of commits.
