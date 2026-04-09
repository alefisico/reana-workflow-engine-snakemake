# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""REANA-Workflow-Engine-Snakemake runner tests."""

import ast
import os


class TestRunJobs:
    """Tests for the run_jobs function."""

    def test_unlock_called_before_execute_workflow(self):
        """unlock() must be called before execute_workflow() on every run."""
        # Parse the runner.py source to verify call order
        runner_path = os.path.join(
            os.path.dirname(__file__),
            "../reana_workflow_engine_snakemake/runner.py",
        )
        with open(runner_path, "r") as f:
            tree = ast.parse(f.read())

        # Find the run_jobs function
        run_jobs_func = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "run_jobs":
                run_jobs_func = node
                break

        assert run_jobs_func is not None, "run_jobs function not found"

        # Extract the try block from within the with statement
        try_block = None
        for stmt in run_jobs_func.body:
            if isinstance(stmt, ast.With):
                # The try block is inside the with statement
                for substmt in stmt.body:
                    if isinstance(substmt, ast.Try):
                        try_block = substmt
                        break

        assert try_block is not None, "try block not found in run_jobs"

        # Look for unlock() and execute_workflow() calls
        unlock_call_index = None
        execute_workflow_call_index = None

        for i, stmt in enumerate(try_block.body):
            # Check for dag_api.unlock() call
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                call = stmt.value
                if (
                    isinstance(call.func, ast.Attribute)
                    and call.func.attr == "unlock"
                ):
                    unlock_call_index = i

            # Check for dag_api.execute_workflow() call
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                call = stmt.value
                if (
                    isinstance(call.func, ast.Attribute)
                    and call.func.attr == "execute_workflow"
                ):
                    execute_workflow_call_index = i

        # Verify both calls exist
        assert (
            unlock_call_index is not None
        ), "dag_api.unlock() call not found in run_jobs"
        assert (
            execute_workflow_call_index is not None
        ), "dag_api.execute_workflow() call not found in run_jobs"

        # Verify unlock is called before execute_workflow
        assert unlock_call_index < execute_workflow_call_index, (
            "unlock() must be called before execute_workflow()"
        )
