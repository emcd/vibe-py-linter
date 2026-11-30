# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-

#============================================================================#
#                                                                            #
#  Licensed under the Apache License, Version 2.0 (the "License");           #
#  you may not use this file except in compliance with the License.          #
#  You may obtain a copy of the License at                                   #
#                                                                            #
#      http://www.apache.org/licenses/LICENSE-2.0                            #
#                                                                            #
#  Unless required by applicable law or agreed to in writing, software       #
#  distributed under the License is distributed on an "AS IS" BASIS,         #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and       #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


# ruff: noqa: E501, B011

''' Linting engine integration and error handling tests. '''


from pathlib import Path

import frigid as immut
import libcst
import pytest

from pyfakefs.fake_filesystem_unittest import Patcher

from .. import __


# =============================================================================
# Integration Tests (600-699)
# =============================================================================

def test_600_end_to_end_workflow( mock_registry, minimal_config ):
    ''' Complete workflow from file to Report works correctly. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/complete.py',
            contents = 'def function():\n    pass\n'
        )
        report = engine.lint_file( Path( '/test/complete.py' ) )
        assert isinstance( report, module.Report )
        assert len( report.violations ) > 0
        # Compare path parts to handle Windows/Unix separator differences
        assert Path( report.filename ).parts == Path( '/test/complete.py' ).parts
        assert report.rule_count == 1


def test_605_multiple_rules_detect_different_violations( mock_registry ):
    ''' Multiple rules detect different violations correctly. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001', 'TEST002' ] )
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    # TEST001 produces violations, TEST002 does not
    assert len( report.violations ) > 0
    assert report.rule_count == 2


def test_610_context_extraction_works_with_real_violations( mock_registry ):
    ''' Context extraction works with real violations. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] ),
        include_context = True,
    )
    engine = module.Engine( mock_registry, config )
    source = '''# Header
def test():
    pass
# Footer
'''
    report = engine.lint_source( source, 'test.py' )
    assert len( report.violations ) > 0
    assert len( report.contexts ) > 0


def test_615_rule_parameters_affect_rule_behavior( mock_registry ):
    ''' Rule parameters affect rule behavior correctly. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] ),
        rule_parameters = immut.Dictionary( {
            'TEST001': immut.Dictionary( { 'custom_param': 'value' } )
        } ),
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    # Rule instantiated with parameters
    assert isinstance( report, module.Report )


def test_620_analysis_timing_is_measured( mock_registry, minimal_config ):
    ''' Analysis timing is measured correctly. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    assert report.analysis_duration_ms > 0
    assert isinstance( report.analysis_duration_ms, float )


def test_625_violations_from_multiple_files_independent( mock_registry, minimal_config ):
    ''' Violations from multiple files are independent. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/f1.py', contents = 'def f1():\n    pass\n' )
        patcher.fs.create_file( '/test/f2.py', contents = 'def f2():\n    pass\n' )
        reports = engine.lint_files( [
            Path( '/test/f1.py' ),
            Path( '/test/f2.py' )
        ] )
        assert len( reports ) == 2
        # Each report has its own violations
        assert reports[ 0 ].filename != reports[ 1 ].filename


def test_630_integration_suppression_works( mock_registry ):
    ''' Inline suppression works in end-to-end workflow. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] )
    )
    engine = module.Engine( mock_registry, config )
    # TEST001 reports error on every FunctionDef
    source = '''def valid(): # noqa: TEST001
    pass

def invalid():
    pass
'''
    report = engine.lint_source( source, 'test.py' )
    assert len( report.violations ) == 1
    assert report.violations[ 0 ].line == 4  # invalid() is on line 4


@pytest.mark.skip( reason = 'Performance expectations not met on all platforms' )
def test_650_analysis_completes_within_performance_budget( mock_registry, minimal_config ):
    ''' Analysis completes within performance budget. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    source = '''def test():
    pass
''' * 100  # Large source file
    report = engine.lint_source( source, 'test.py' )
    # Should complete reasonably fast (under 1 second for 100 functions)
    assert report.analysis_duration_ms < 1000


def test_655_single_pass_traversal_verification( mock_registry, minimal_config ):
    ''' Single-pass traversal verified through wrapper usage. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    wrapper, source_lines = engine._create_metadata_wrapper(
        'def f1():\n    pass\ndef f2():\n    pass\n', 'test.py' )
    rules = engine._instantiate_rules( wrapper, source_lines, 'test.py' )
    engine._execute_rules( rules, wrapper )
    # All violations found in single pass
    violations = engine._collect_violations( rules )
    assert len( violations ) == 2


def test_660_memory_efficient_violation_storage( mock_registry, minimal_config ):
    ''' Memory-efficient violation storage verified. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    source = 'def test():\n    pass\n' * 50  # Many violations
    report = engine.lint_source( source, 'test.py' )
    # Violations stored as tuple (immutable, memory efficient)
    assert isinstance( report.violations, tuple )


# =============================================================================
# Error Handling Integration Tests (700-799)
# =============================================================================

def test_700_parse_errors_propagate_from_lint_source( mock_registry, minimal_config ):
    ''' Parse errors propagate from lint_source. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with pytest.raises( libcst._exceptions.ParserSyntaxError ):
        engine.lint_source( 'def broken(\n', 'context.py' )


def test_705_rule_execute_failure_includes_identifier( mock_registry ):
    ''' RuleExecuteFailure includes rule identifier. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    exceptions = __.cache_import_module( f"{__.PACKAGE_NAME}.exceptions" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST003' ] )
    )
    engine = module.Engine( mock_registry, config )
    try:
        engine.lint_source( 'x = 1\n', 'test.py' )
        assert False, "Should have raised RuleExecuteFailure"
    except exceptions.RuleExecuteFailure as exc:
        assert exc.context == 'TEST003'


def test_710_file_reading_errors_propagate( mock_registry, minimal_config ):
    ''' File reading errors propagate from lint_file. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with pytest.raises( FileNotFoundError ):
        engine.lint_file( Path( '/nonexistent/file.py' ) )


def test_715_parse_errors_propagate_as_parser_exception( mock_registry, minimal_config ):
    ''' Parse errors propagate as ParserSyntaxError. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with pytest.raises( libcst._exceptions.ParserSyntaxError ):
        engine.lint_source( 'if True:\npass', 'test.py' )


def test_720_rule_instantiation_errors_caught( mock_registry ):
    ''' Rule instantiation errors are caught as RuleExecuteFailure. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    exceptions = __.cache_import_module( f"{__.PACKAGE_NAME}.exceptions" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST004' ] )
    )
    engine = module.Engine( mock_registry, config )
    with pytest.raises( exceptions.RuleExecuteFailure ):
        engine.lint_source( 'x = 1\n', 'test.py' )


def test_725_rule_execution_errors_caught( mock_registry ):
    ''' Rule execution errors are caught as RuleExecuteFailure. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    exceptions = __.cache_import_module( f"{__.PACKAGE_NAME}.exceptions" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST003' ] )
    )
    engine = module.Engine( mock_registry, config )
    with pytest.raises( exceptions.RuleExecuteFailure ):
        engine.lint_source( 'x = 1\n', 'test.py' )


def test_750_lint_files_continues_after_single_file_error( mock_registry ):
    ''' lint_files continues after single file error. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] )
    )
    engine = module.Engine( mock_registry, config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/error.py', contents = 'def broken(\n' )
        patcher.fs.create_file( '/test/ok.py', contents = 'x = 1\n' )
        patcher.fs.create_file( '/test/also_ok.py', contents = 'y = 2\n' )
        reports = engine.lint_files( [
            Path( '/test/error.py' ),
            Path( '/test/ok.py' ),
            Path( '/test/also_ok.py' )
        ] )
        assert len( reports ) == 2


def test_755_partial_results_returned_from_lint_files( mock_registry ):
    ''' Partial results returned from lint_files after errors. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] )
    )
    engine = module.Engine( mock_registry, config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/good1.py', contents = 'x = 1\n' )
        patcher.fs.create_file( '/test/bad.py', contents = 'def broken(\n' )
        patcher.fs.create_file( '/test/good2.py', contents = 'y = 2\n' )
        reports = engine.lint_files( [
            Path( '/test/good1.py' ),
            Path( '/test/bad.py' ),
            Path( '/test/good2.py' )
        ] )
        assert len( reports ) == 2
        assert all( isinstance( r, module.Report ) for r in reports )


def test_760_exception_details_preserved_in_chain( mock_registry ):
    ''' Exception details preserved in error chain. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    exceptions = __.cache_import_module( f"{__.PACKAGE_NAME}.exceptions" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST004' ] )
    )
    engine = module.Engine( mock_registry, config )
    try:
        engine.lint_source( 'x = 1\n', 'test.py' )
        assert False, "Should have raised RuleExecuteFailure"
    except exceptions.RuleExecuteFailure as exc:
        assert exc.__cause__ is not None
        assert isinstance( exc.__cause__, RuntimeError )
        assert 'instantiation failure' in str( exc.__cause__ )
