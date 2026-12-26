# Stage 1 audit

All tracked source and tests under app/function/m1, layer packaging, deployment script and template, root build configuration and CI. Paths relative to app/function/m1 unless repository paths are shown.

All 15 tests can fail. No fixed sleeps or comments that merely restate code found.

The Lambda handler adapts the two-argument runtime signature. The bootstrap subprocess verifies logging outside the source directory. Both serve distinct purposes.

## Findings for independent verification

### 1. Redundant assertion

`test/test_handler.py:123-145`

Each page already has to equal the singleton containing the expected name. Collecting names and checking the same sequence again adds no coverage. Token assertions remain independent.

### 2. Redundant wrappers

`src/method/{ping_request,list_schemas_request}.py:8-9`

Both Argument subclasses inherit MetadataRequest unchanged. Check class identity and validation error titles before considering aliases.

### 3. Duplicated logic

`src/method/get_table_request.py:22-25, src/method/get_table_layout_request.py:28-31`

Both responses manually rebuild the same TableName fields. TableName.model_dump(by_alias=True) expresses this mapping. Check both wire keys.

### 4. Unused logging path

`src/logging.conf.yml:9-22, src/__init__.py:24-29`

No logger attaches consoleDbHandler, the sole consumer of dbFormatter. The configured JSON formatter is active. Check external users of src.Formatter before removal.

### 5. Unused dependency

`pyproject.toml, app/function-layer/m1/pyproject.toml`

Neither source nor tests import humps. Both projects install pyhumps and the layer packages it. Alias generation uses pydantic.alias_generators.to_camel.

### 6. Catalog consistency

`src/method/list_tables_request.py:35-43, get_table_request.py:16-35, get_table_layout_request.py:21-37`

ListTables for schema missing returns all three names under missing. GetTable for s3.missing returns the demo schema. Layout also echoes arbitrary names. This disagrees with discovery for the static catalog. Confirm intended handling of unknown names before treating this as a defect.

### 7. CLI argument bug

`deploy/sh/090_application:29-31`

A trailing --env, --prefix or --profile reads an unset $2 under set -u. The shell aborts before displaying usage. Check the remaining argument count before reading a value.
