# API Documentation

The export endpoint is `POST /v1/exports`. It requires an API key and accepts `format` with values `json` or `csv`.

For retries, use exponential backoff with jitter. The maximum retry count is 3.
