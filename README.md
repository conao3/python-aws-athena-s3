<p align="center"><img src="docs/assets/banner.png" alt="aws-athena-s3: Query S3 data in Amazon Athena with a Python Lambda connector" width="880"></p>
<p align="center"><strong>Query S3 data in Amazon Athena with a Python Lambda connector</strong></p>
<p align="center"><a href="https://github.com/conao3/python-aws-athena-s3/actions/workflows/ci.yml"><img src="https://github.com/conao3/python-aws-athena-s3/actions/workflows/ci.yml/badge.svg?branch=master" alt="CI"></a> <a href="https://github.com/conao3/python-aws-athena-s3/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-aws-athena-s3?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#installation">Installation</a> | <a href="#development">Development</a> | <a href="#deployment">Deployment</a> | <a href="#license">License</a></p>
<h1>aws-athena-s3</h1>

An AWS Athena Federated Query connector prototype for S3 data sources, implemented as an AWS Lambda function in Python.

## Overview

The Lambda implements the metadata portion of the Athena Query Federation SDK protocol for a static demo catalog. It does not discover S3 objects, generate splits, or read records, so it cannot yet run end-to-end queries against S3.

### Supported Operations

- **PingRequest** - Connector handshake (no external connectivity check)
- **ListSchemasRequest** - List the demo schema, `s3`
- **ListTablesRequest** - List demo tables, with optional pagination
- **GetTableRequest** - Return the demo Arrow schema (`id` and `name` as strings)
- **GetTableLayoutRequest** - Return an empty Arrow partitions block

### Table pagination

`ListTablesRequest` returns all demo tables by default. Send a positive
`pageSize` to limit the number of tables in a response. If `nextToken` is not
`null`, pass it back unchanged in a follow-up request for the same catalog and
schema. A missing, `null`, zero, or `-1` `pageSize` returns all remaining tables;
`-1` is the unlimited page size of the Athena Query Federation SDK. Sizes below
`-1` and invalid nonempty tokens are rejected.

The Lambda logs the name of each handled operation, not the full event or
response.

## Requirements

- Nix with flakes enabled (`nix develop` provides Python 3.14, Poetry with poetry-plugin-export, gcc, and make)
- AWS credentials with appropriate permissions for deployment only

## Installation

```bash
# Clone the repository
git clone https://github.com/conao3/python-aws-athena-s3.git
cd python-aws-athena-s3

# Enter the development shell and install dependencies
nix develop
poetry install
```

## Development

Run the formatter check, the lockfile checks, the tests, and the Lambda layer build:

```bash
nix develop --command make check
```

Format the sources with `make format`. With dependencies already installed,
run just the offline Lambda tests:

```bash
cd app/function/m1
poetry run python -m unittest discover -s test -t .
```

These tests invoke the Lambda handler with synthetic events and round-trip the
Arrow payloads locally; they do not call AWS.

## Deployment

Deploy to AWS using the provided deployment script:

```bash
./deploy/sh/090_application --env dev --prefix athena-s3 --profile <your-aws-profile>
```

## Project Structure

```
python-aws-athena-s3/
├── app/
│   └── function/
│       └── m1/
│           └── src/
│               ├── main/        # Lambda handler entry point
│               ├── method/      # Request type handlers
│               └── subr/        # Utility functions
├── deploy/
│   ├── cfn/                     # CloudFormation templates
│   └── sh/                      # Deployment scripts
└── pyproject.toml
```

## Dependencies

- [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) - AWS SDK for Python
- [PyArrow](https://arrow.apache.org/docs/python/) - Apache Arrow for columnar data
- [AWS Lambda Powertools](https://docs.powertools.aws.dev/lambda/python/latest/) - Utilities for Lambda functions
- [Pydantic](https://docs.pydantic.dev/) - Data validation and settings management

## License

This project is licensed under the Apache License 2.0. See the LICENSE file for details.

## Author

Naoya Yamashita ([@conao3](https://github.com/conao3))
