<p align="center"><img src="docs/assets/banner.png" alt="aws-athena-s3: Query S3 data in Amazon Athena with a Python Lambda connector" width="880"></p>
<p align="center"><strong>Query S3 data in Amazon Athena with a Python Lambda connector</strong></p>
<p align="center"><a href="https://github.com/conao3/python-aws-athena-s3/actions/workflows/ci.yml"><img src="https://github.com/conao3/python-aws-athena-s3/actions/workflows/ci.yml/badge.svg?branch=master" alt="CI"></a> <a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-aws-athena-s3" alt="License"></a> <a href="https://github.com/conao3/python-aws-athena-s3/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-aws-athena-s3?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#installation">Installation</a> | <a href="#scope">Scope</a> | <a href="#development">Development</a> | <a href="#license">License</a></p>

Building an Amazon Athena Federated Query connector normally starts with the Java SDK, which adds JVM boilerplate when prototyping custom data sources. `aws-athena-s3` is a prototype Athena Federated Query connector written in Python for AWS Lambda. It implements the Athena metadata request protocol so you can inspect schemas, tables, and layouts directly in Python.

## Installation

Clone the repository and enter the Nix development shell before installing dependencies with Poetry:

```bash
git clone https://github.com/conao3/python-aws-athena-s3.git
cd python-aws-athena-s3
nix develop
poetry install
```

## Scope

The Lambda handler currently implements the Athena metadata protocol requests:

| Request Type | Status |
| --- | --- |
| `PingRequest` | Implemented |
| `ListSchemasRequest` | Implemented |
| `ListTablesRequest` | Implemented |
| `GetTableRequest` | Implemented |
| `GetTableLayoutRequest` | Implemented |
| Split and record reading (`GetSplitsRequest`, `ReadRecordsRequest`) | Planned |

Example metadata response shape for a `PingRequest`:

```json
{
  "@type": "PingResponse",
  "catalogName": "s3",
  "queryId": "example-query-id",
  "sourceType": "python-aws-athena-s3",
  "capabilities": 23
}
```

## Development

Run the full lint, type-check, and test suite from inside the development environment:

```bash
make check
```

## License

Licensed under the [Apache License 2.0](LICENSE). Copyright (c) conao3.
