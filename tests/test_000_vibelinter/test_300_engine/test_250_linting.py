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


# ruff: noqa: E501

''' Linting engine file, source, and batch linting tests. '''


from pathlib import Path

import pytest

from pyfakefs.fake_filesystem_unittest import Patcher

from .. import __


# =============================================================================
# Single-File Linting Tests (250-349)
# =============================================================================

def test_250_lint_file_reads_valid_python( mock_registry, minimal_config ):
    ''' lint_file reads and lints valid Python file. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/valid.py',
            contents = 'def test_function():\n    pass\n'
        )
        report = engine.lint_file( Path( '/test/valid.py' ) )
        assert isinstance( report, module.Report )


def test_255_lint_file_returns_report_with_violations( mock_registry, minimal_config ):
    ''' lint_file returns Report with violations. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/valid.py',
            contents = 'def test_function():\n    pass\n'
        )
        report = engine.lint_file( Path( '/test/valid.py' ) )
        assert len( report.violations ) > 0


def test_260_lint_file_returns_empty_violations_for_clean_code( mock_registry ):
    ''' lint_file returns Report with empty violations for clean code. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST002' ] )
    )
    engine = module.Engine( mock_registry, config )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/clean.py',
            contents = 'x = 1\n'
        )
        report = engine.lint_file( Path( '/test/clean.py' ) )
        assert len( report.violations ) == 0


def test_265_lint_file_passes_path_as_filename( mock_registry, minimal_config ):
    ''' lint_file passes file path as filename to lint_source. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/sample.py',
            contents = 'x = 1\n'
        )
        report = engine.lint_file( Path( '/test/sample.py' ) )
        # Compare path parts to handle Windows/Unix separator differences
        assert Path( report.filename ).parts == Path( '/test/sample.py' ).parts


def test_270_lint_file_reads_utf8_encoding( mock_registry, minimal_config ):
    ''' lint_file reads file with UTF-8 encoding. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/unicode.py',
            contents = '# -*- coding: utf-8 -*-\nx = "Hello 世界"\n',
            encoding = 'utf-8'
        )
        report = engine.lint_file( Path( '/test/unicode.py' ) )
        assert isinstance( report, module.Report )


def test_275_lint_file_propagates_exceptions( mock_registry ):
    ''' lint_file propagates exceptions from lint_source. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST003' ] )
    )
    engine = module.Engine( mock_registry, config )
    exceptions = __.cache_import_module( f"{__.PACKAGE_NAME}.exceptions" )
    with Patcher( ) as patcher:
        patcher.fs.create_file(
            '/test/failing.py',
            contents = 'x = 1\n'
        )
        with pytest.raises( exceptions.RuleExecuteFailure ):
            engine.lint_file( Path( '/test/failing.py' ) )


def test_280_lint_source_parses_valid_python( mock_registry, minimal_config ):
    ''' lint_source parses valid Python source code. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( 'x = 1\n', 'test.py' )
    assert isinstance( report, module.Report )


def test_285_lint_source_returns_report_with_violations( mock_registry, minimal_config ):
    ''' lint_source returns Report with violations from rules. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    assert len( report.violations ) > 0


def test_290_lint_source_returns_empty_violations_clean_code( mock_registry ):
    ''' lint_source returns Report with empty violations for clean code. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST002' ] )
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'x = 1\n', 'test.py' )
    assert len( report.violations ) == 0


def test_295_lint_source_includes_all_enabled_rules_in_count( mock_registry ):
    ''' lint_source includes all enabled rules in rule_count. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001', 'TEST002' ] )
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'x = 1\n', 'test.py' )
    assert report.rule_count == 2


def test_300_lint_source_measures_analysis_duration( mock_registry, minimal_config ):
    ''' lint_source measures analysis_duration_ms accurately. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( 'x = 1\n', 'test.py' )
    assert report.analysis_duration_ms > 0
    assert isinstance( report.analysis_duration_ms, float )


def test_305_lint_source_uses_provided_filename( mock_registry, minimal_config ):
    ''' lint_source uses provided filename in Report. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( 'x = 1\n', 'custom.py' )
    assert report.filename == 'custom.py'


def test_310_lint_source_uses_default_filename( mock_registry, minimal_config ):
    ''' lint_source uses default filename when not provided. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( 'x = 1\n' )
    assert report.filename == '<string>'


def test_315_lint_source_extracts_contexts_when_enabled( mock_registry ):
    ''' lint_source extracts contexts when include_context is True. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] ),
        include_context = True,
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    assert len( report.contexts ) > 0


def test_320_lint_source_omits_contexts_when_disabled( mock_registry ):
    ''' lint_source omits contexts when include_context is False. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] ),
        include_context = False,
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    assert len( report.contexts ) == 0


def test_325_lint_source_sorts_violations_by_line_column( mock_registry, minimal_config ):
    ''' lint_source sorts violations by line then column. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    source = '''def first():
    pass

def second():
    pass

def third():
    pass
'''
    report = engine.lint_source( source, 'test.py' )
    if len( report.violations ) > 1:
        for i in range( len( report.violations ) - 1 ):
            v1, v2 = report.violations[ i ], report.violations[ i + 1 ]
            assert (v1.line, v1.column) <= (v2.line, v2.column)


def test_330_lint_source_includes_violations_from_multiple_rules( mock_registry ):
    ''' lint_source includes violations from multiple rules. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001', 'TEST002' ] )
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'def test():\n    pass\n', 'test.py' )
    # TEST001 produces violations, TEST002 does not
    assert len( report.violations ) > 0


def test_335_lint_source_passes_context_size_to_extraction( mock_registry ):
    ''' lint_source passes context_size to context extraction. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] ),
        context_size = 3,
        include_context = True,
    )
    engine = module.Engine( mock_registry, config )
    source = '''line1 = 1
line2 = 2
line3 = 3
def test():
    pass
line6 = 6
line7 = 7
'''
    report = engine.lint_source( source, 'test.py' )
    if report.contexts:
        # Context should include lines around the violation
        assert len( report.contexts[ 0 ].context_lines ) > 0


def test_340_lint_source_skips_context_extraction_no_violations( mock_registry ):
    ''' lint_source skips context extraction when no violations. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST002' ] ),
        include_context = True,
    )
    engine = module.Engine( mock_registry, config )
    report = engine.lint_source( 'x = 1\n', 'test.py' )
    assert len( report.contexts ) == 0


def test_345_lint_source_handles_empty_source_gracefully( mock_registry, minimal_config ):
    ''' lint_source handles empty source code gracefully. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    report = engine.lint_source( '', 'test.py' )
    assert isinstance( report, module.Report )
    assert len( report.violations ) == 0


# =============================================================================
# Multi-File Linting Tests (530-599)
# =============================================================================

def test_530_lint_files_lints_single_file( mock_registry, minimal_config ):
    ''' lint_files lints single file. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/file1.py', contents = 'x = 1\n' )
        reports = engine.lint_files( [ Path( '/test/file1.py' ) ] )
        assert len( reports ) == 1


def test_535_lint_files_lints_multiple_files( mock_registry, minimal_config ):
    ''' lint_files lints multiple files. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/file1.py', contents = 'x = 1\n' )
        patcher.fs.create_file( '/test/file2.py', contents = 'y = 2\n' )
        reports = engine.lint_files( [
            Path( '/test/file1.py' ),
            Path( '/test/file2.py' )
        ] )
        assert len( reports ) == 2


def test_540_lint_files_returns_tuple_of_reports( mock_registry, minimal_config ):
    ''' lint_files returns tuple of Reports. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/file1.py', contents = 'x = 1\n' )
        reports = engine.lint_files( [ Path( '/test/file1.py' ) ] )
        assert isinstance( reports, tuple )


def test_545_lint_files_returns_report_for_each_file( mock_registry, minimal_config ):
    ''' lint_files returns Report for each file. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/file1.py', contents = 'x = 1\n' )
        patcher.fs.create_file( '/test/file2.py', contents = 'y = 2\n' )
        reports = engine.lint_files( [
            Path( '/test/file1.py' ),
            Path( '/test/file2.py' )
        ] )
        assert all( isinstance( r, module.Report ) for r in reports )


def test_550_lint_files_continues_after_file_error( mock_registry ):
    ''' lint_files continues after file error. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] )
    )
    engine = module.Engine( mock_registry, config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/bad.py', contents = 'def broken(\n' )
        patcher.fs.create_file( '/test/good.py', contents = 'x = 1\n' )
        reports = engine.lint_files( [
            Path( '/test/bad.py' ),
            Path( '/test/good.py' )
        ] )
        # Should have skipped bad.py but processed good.py
        assert len( reports ) == 1
        # Compare path parts to handle Windows/Unix separator differences
        assert Path( reports[ 0 ].filename ).parts == Path( '/test/good.py' ).parts


def test_555_lint_files_skips_file_with_exception( mock_registry ):
    ''' lint_files skips file that raises exception. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST003' ] )
    )
    engine = module.Engine( mock_registry, config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/file1.py', contents = 'x = 1\n' )
        reports = engine.lint_files( [ Path( '/test/file1.py' ) ] )
        # File should be skipped due to rule execution failure
        assert len( reports ) == 0


def test_560_lint_files_returns_empty_tuple_for_empty_list( mock_registry, minimal_config ):
    ''' lint_files returns empty tuple for empty file list. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    reports = engine.lint_files( [ ] )
    assert reports == ( )


def test_565_lint_files_preserves_file_order( mock_registry, minimal_config ):
    ''' lint_files preserves file order in results. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/a.py', contents = 'x = 1\n' )
        patcher.fs.create_file( '/test/b.py', contents = 'y = 2\n' )
        patcher.fs.create_file( '/test/c.py', contents = 'z = 3\n' )
        reports = engine.lint_files( [
            Path( '/test/a.py' ),
            Path( '/test/b.py' ),
            Path( '/test/c.py' )
        ] )
        # Compare path parts to handle Windows/Unix separator differences
        assert Path( reports[ 0 ].filename ).parts == Path( '/test/a.py' ).parts
        assert Path( reports[ 1 ].filename ).parts == Path( '/test/b.py' ).parts
        assert Path( reports[ 2 ].filename ).parts == Path( '/test/c.py' ).parts


def test_570_lint_files_handles_mix_of_valid_invalid( mock_registry ):
    ''' lint_files handles mix of valid and invalid files. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] )
    )
    engine = module.Engine( mock_registry, config )
    with Patcher( ) as patcher:
        patcher.fs.create_file( '/test/valid.py', contents = 'x = 1\n' )
        patcher.fs.create_file( '/test/invalid.py', contents = 'def broken(\n' )
        patcher.fs.create_file( '/test/also_valid.py', contents = 'y = 2\n' )
        reports = engine.lint_files( [
            Path( '/test/valid.py' ),
            Path( '/test/invalid.py' ),
            Path( '/test/also_valid.py' )
        ] )
        # Should have processed 2 valid files
        assert len( reports ) == 2
