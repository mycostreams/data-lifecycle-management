# Development

```bash
poetry install
poetry run surf-archiver-cli --help
poetry run pytest tests/unit
poetry run pytest tests/integration  # needs Docker: starts localstack for S3
```
