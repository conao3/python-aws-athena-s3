import base64
import os
import subprocess
import sys
import unittest
from pathlib import Path
from uuid import UUID

import pyarrow
from pydantic import ValidationError
from src.main import index


def request(operation, **fields):
    return {
        "@type": operation,
        "identity": {"principal": "synthetic-principal"},
        "queryId": "query-1",
        "catalogName": "catalog-1",
        **fields,
    }


def arrow_buffer(encoded):
    return pyarrow.py_buffer(base64.b64decode(encoded, validate=True))


class TestHandler(unittest.TestCase):
    def test_ping_request(self):
        self.assertEqual(
            index.handler(request("PingRequest"), None),
            {
                "@type": "PingResponse",
                "catalogName": "catalog-1",
                "queryId": "query-1",
                "sourceType": "athena_python_sdk",
                "capabilities": 24,
                "serDeVersion": 4,
            },
        )

    def test_missing_type(self):
        for event in ({}, {"@type": None}):
            with (
                self.subTest(event=event),
                self.assertRaisesRegex(ValueError, "Missing required argument"),
            ):
                index.handler(event, None)

    def test_invalid_event_shape(self):
        for event in (None, [], "PingRequest", 42):
            with (
                self.subTest(event=event),
                self.assertRaisesRegex(TypeError, "JSON object"),
            ):
                index.handler(event, None)

    def test_non_string_type(self):
        for value in ([], {}, 42, False):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(TypeError, "@type must be a string"),
            ):
                index.handler({"@type": value}, None)

    def test_unknown_type_does_not_echo_input(self):
        with self.assertRaisesRegex(ValueError, "Unknown type") as error:
            index.handler({"@type": "SyntheticUnknownRequest"}, None)
        self.assertNotIn("SyntheticUnknownRequest", str(error.exception))

    def test_model_validation_does_not_echo_input(self):
        with self.assertRaises(ValidationError) as error:
            index.handler(
                request("PingRequest", catalogName=["synthetic-secret"]), None
            )
        self.assertIn("catalogName", str(error.exception))
        self.assertNotIn("synthetic-secret", str(error.exception))

    def test_logs_only_the_operation(self):
        with self.assertLogs("src", "INFO") as logs:
            index.handler(request("PingRequest"), None)
        self.assertEqual(
            [record.getMessage() for record in logs.records], ["Handled PingRequest"]
        )

    def test_list_schemas(self):
        self.assertEqual(
            index.handler(request("ListSchemasRequest"), None),
            {
                "@type": "ListSchemasResponse",
                "catalogName": "catalog-1",
                "schemas": ["s3"],
            },
        )

    def test_list_tables_without_pagination(self):
        expected = {
            "@type": "ListTablesResponse",
            "catalogName": "catalog-1",
            "tables": [
                {"schemaName": "s3", "tableName": name}
                for name in ("customers", "organizations", "people")
            ],
            "nextToken": None,
        }
        for fields in (
            {},
            {"pageSize": None, "nextToken": None},
            {"pageSize": 0, "nextToken": ""},
            {"pageSize": -1},
            {"pageSize": -1, "nextToken": None},
            {"pageSize": 3},
            {"pageSize": 100},
        ):
            with self.subTest(fields=fields):
                self.assertEqual(
                    index.handler(
                        request("ListTablesRequest", schemaName="s3", **fields), None
                    ),
                    expected,
                )

    def test_list_tables_pages(self):
        token = None
        tokens = []
        names = []
        for expected in ("customers", "organizations", "people"):
            response = index.handler(
                request(
                    "ListTablesRequest", schemaName="s3", nextToken=token, pageSize=1
                ),
                None,
            )
            self.assertEqual(response["catalogName"], "catalog-1")
            self.assertEqual(
                response["tables"], [{"schemaName": "s3", "tableName": expected}]
            )
            names.append(response["tables"][0]["tableName"])
            token = response["nextToken"]
            tokens.append(token)

        self.assertEqual(names, ["customers", "organizations", "people"])
        self.assertTrue(all(isinstance(t, str) and t for t in tokens[:2]))
        self.assertNotEqual(tokens[0], tokens[1])
        self.assertIsNone(tokens[-1])

    def test_list_tables_resume_without_page_size(self):
        first = index.handler(
            request("ListTablesRequest", schemaName="s3", pageSize=2), None
        )
        self.assertEqual(
            [table["tableName"] for table in first["tables"]],
            ["customers", "organizations"],
        )
        for fields in ({}, {"pageSize": 0}, {"pageSize": -1}):
            with self.subTest(fields=fields):
                last = index.handler(
                    request(
                        "ListTablesRequest",
                        schemaName="s3",
                        nextToken=first["nextToken"],
                        **fields,
                    ),
                    None,
                )
                self.assertEqual(
                    last["tables"], [{"schemaName": "s3", "tableName": "people"}]
                )
                self.assertIsNone(last["nextToken"])

    def test_invalid_pagination(self):
        for fields in (
            {"pageSize": -2},
            {"nextToken": "not-a-token"},
            {"nextToken": "3"},
            {"nextToken": 1},
        ):
            with (
                self.subTest(fields=fields),
                self.assertRaisesRegex(ValueError, "pageSize|nextToken"),
            ):
                index.handler(
                    request("ListTablesRequest", schemaName="s3", **fields), None
                )

    def test_get_table_has_decodable_arrow_schema(self):
        table = {"schemaName": "s3", "tableName": "customers"}
        result = index.handler(request("GetTableRequest", tableName=table), None)
        self.assertEqual(result["@type"], "GetTableResponse")
        self.assertEqual(result["catalogName"], "catalog-1")
        self.assertEqual(result["tableName"], table)
        self.assertEqual(result["partitionColumns"], [])
        self.assertEqual(
            pyarrow.ipc.read_schema(arrow_buffer(result["schema"])),
            pyarrow.schema([("id", pyarrow.string()), ("name", pyarrow.string())]),
        )

    def test_get_table_layout_has_decodable_empty_parts(self):
        table = {"schemaName": "s3", "tableName": "customers"}
        event = request(
            "GetTableLayoutRequest",
            tableName=table,
            schema=index.handler(request("GetTableRequest", tableName=table), None)[
                "schema"
            ],
            constraints={},
            partitionColumns=[],
        )
        result = index.handler(event, None)
        self.assertEqual(result["@type"], "GetTableLayoutResponse")
        self.assertEqual(result["catalogName"], "catalog-1")
        self.assertEqual(result["tableName"], table)
        self.assertEqual(UUID(result["partitions"]["aId"]).version, 4)
        schema = pyarrow.ipc.read_schema(arrow_buffer(result["partitions"]["schema"]))
        batch = pyarrow.ipc.read_record_batch(
            arrow_buffer(result["partitions"]["records"]), schema
        )
        self.assertEqual(schema, pyarrow.schema([]))
        self.assertEqual(batch.num_columns, 0)
        self.assertEqual(batch.num_rows, 0)

    def test_lambda_bootstrap_outside_source_directory(self):
        test_dir = Path(__file__).resolve().parent
        env = {
            "LAMBDA_TASK_ROOT": str(test_dir.parent),
            "PYTHONPATH": str(test_dir.parent),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        if "LD_LIBRARY_PATH" in os.environ:
            env["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH"]
        script = (
            "from src.main.index import handler\n"
            "result = handler(dict(identity={}, queryId='test', catalogName='test', "
            "**{'@type': 'PingRequest'}), None)\n"
            "assert result['@type'] == 'PingResponse'\n"
        )
        run = subprocess.run(
            [sys.executable, "-c", script],
            cwd=test_dir,
            check=False,
            timeout=20,
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("Handled PingRequest", run.stderr)


if __name__ == "__main__":
    unittest.main()
