# Stage 2 independent disproof

Reviewed commit 0c7a0c0c5e0460c73b1482f90d895617ad5fe004.

3 survived, 2 disproved, 2 vetoed. Counts cover the seven numbered findings.

## 1. Redundant assertion (survived)

`test/test_handler.py:123-145`

In test_list_tables_pages each iteration compares the entire singleton page to the next literal name before appending that same string. Any missing, duplicated or reordered table already fails there. Remove only the names accumulator, append and final equality. Keep the page comparisons, token chaining, nonempty distinct tokens and final null check.

## 2. Redundant wrappers (vetoed)

`src/method/{ping_request,list_schemas_request}.py:8-9`

Ping and ListSchemas validate through distinct public Argument classes. Calling model_validate({}) on each produced ValidationError.title of Argument, versus MetadataRequest on the proposed alias. Aliasing also collapses class identity for importers. Keep both subclasses.

## 3. Duplicated logic (disproved)

`src/method/get_table_request.py:22-25, src/method/get_table_layout_request.py:28-31`

Both get handlers explicitly select two wire keys. Both ArgumentTable aliases round-tripped schemaName and tableName with model_dump(by_alias=True), as expected from _models.to_camel. The existing Arrow tests check the returned table. Dumping all model fields would couple responses to future request fields. No current defect or measured gain.

## 4. Unused logging path (vetoed)

`src/logging.conf.yml:9-22, src/__init__.py:24-29`

The Lambda bootstrap loads logging.conf.yml via dictConfig. Only consoleHandler was attached to src at runtime, and no configured logger routes to consoleDbHandler. But dbFormatter references the public src.Formatter, whose Lambda newline conversion differs from JsonFormatter. Preserve the import and behavior for external logging configurations. YAML-only pruning has no demonstrated user benefit.

## 5. Unused dependency (survived)

`pyproject.toml, app/function-layer/m1/pyproject.toml`

Only the two manifests and their own lock entries reference pyhumps outside the audit. Neither lock has a reverse dependency. _models uses Pydantic to_camel. The layer Makefile installs the export and strips boto packages only. The SAM template attaches this layer to FunctionMainM1 with no declared export or documented humps contract. All 15 tests passed with humps absent, including the Lambda subprocess. Remove the direct dependency from both projects and refresh both locks. External reuse of the layer is not visible here.

## 6. Catalog consistency (disproved)

`src/method/list_tables_request.py:35-43, get_table_request.py:16-35, get_table_layout_request.py:21-37`

Through src.main.index.handler, ListTables(missing) returned the three names under missing and both GetTable and GetTableLayout echoed s3.missing. The README promises demo metadata and an empty layout. Neither it nor tests specify rejection, empty results or a particular error for unknown names. Enforcing discovery as an allowlist would change accepted requests without a defined contract.

## 7. CLI argument bug (survived)

`deploy/sh/090_application:29-31`

Invoking bash deploy/sh/090_application with each of --env, --prefix and --profile alone exited 1 at lines 29, 30 and 31 respectively with $2: unbound variable and no usage. --help printed usage and exited 0. Check the remaining count before each value read and use the existing usage error path. Preserve valid calls and help. No SAM command ran.

## Baseline

Read all six Stage 1 files. In app/function/m1, python -B -m unittest discover -s test -t . passed 15/15 in an isolated CPython 3.14.10 environment with the nine baseline.json pins. No fixed sleeps found. The bootstrap child checks logging from a different directory. Preserve its 20 second timeout and the Lambda adapter.

## Arrow reuse (disproved for deployment)

Repeated the 10wh.md warm handler comparison on s3.customers with 12 alternating AB/BA pairs of 10000 calls per arm. Checked matching responses, retaining validation, fresh containers and UUID4 generation. Geometric mean original/cached ratios (lower endpoints of paired log 95% t intervals) were 2.614x (2.301x) for GetTable and 1.880x (1.652x) for layout locally. With LAMBDA_TASK_ROOT set before import and consoleHandler writing JSON to /dev/null, these fell to 1.381x (1.304x) and 1.371x (1.214x). Neither meets 1.5x with configured logging even excluding network and cold starts. Keep encode_object and both handlers unchanged.

## CI cache (disproved as a verified win)

ci.yml runs one nix develop make check job. The layer Makefile exports and installs into a fresh target. The two ci-wins.md pip pairs omit cache restore/save and the rest of the job. No demonstrated net CI gain or deterministic test speedup. Keep the workflow and actions.lock unchanged.

WORKFLOW_ACTIONS_LOCK_NEEDED: no
