# Troubleshooting

- `ForbiddenError`: check the key, that your plan includes API access (the vendor
  says Pro and higher), that the subscription is current and that a thread is free.
- `RateLimitError`: the vendor allows one request per second.
- `BadRequestError`: compare your fields with the
  [API reference](https://app.rush-analytics.com/apiv2/doc/); the message is in
  the exception's `body`.
