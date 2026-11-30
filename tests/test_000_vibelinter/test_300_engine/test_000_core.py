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

''' Linting engine configuration, report, and initialization tests. '''


import frigid as immut

from .. import __


# =============================================================================
# Basic Functionality Tests (000-099)
# =============================================================================

def test_000_engine_module_imports():
    ''' Engine module imports successfully. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    assert module is not None


def test_010_engine_configuration_minimal_instantiation():
    ''' EngineConfiguration instantiates with minimal parameters. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] )
    )
    assert config is not None
    assert 'VBL201' in config.enabled_rules


def test_015_engine_configuration_default_values():
    ''' EngineConfiguration uses default values correctly. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] )
    )
    assert config.context_size == 2
    assert config.include_context is True
    assert len( config.rule_parameters ) == 0


def test_020_report_instantiation():
    ''' Report dataclass instantiates with all fields. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    report = module.Report(
        violations = ( ),
        contexts = ( ),
        filename = 'test.py',
        rule_count = 1,
        analysis_duration_ms = 10.5,
    )
    assert report is not None


def test_025_engine_instantiation( mock_registry, minimal_config ):
    ''' Engine instantiates with registry and configuration. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    assert engine is not None
    assert engine.registry_manager is mock_registry
    assert engine.configuration is minimal_config


# =============================================================================
# EngineConfiguration Tests (100-199)
# =============================================================================

def test_100_configuration_with_enabled_rules():
    ''' EngineConfiguration stores enabled_rules frozenset. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    rules = frozenset( [ 'VBL201', 'VBL202' ] )
    config = module.EngineConfiguration( enabled_rules = rules )
    assert config.enabled_rules == rules
    assert isinstance( config.enabled_rules, frozenset )


def test_105_configuration_default_rule_parameters():
    ''' EngineConfiguration uses empty Dictionary for rule_parameters. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] )
    )
    assert isinstance( config.rule_parameters, immut.Dictionary )
    assert len( config.rule_parameters ) == 0


def test_110_configuration_default_context_size():
    ''' EngineConfiguration uses context_size default of 2. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] )
    )
    assert config.context_size == 2


def test_115_configuration_default_include_context():
    ''' EngineConfiguration uses include_context default of True. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] )
    )
    assert config.include_context is True


def test_120_configuration_custom_context_size():
    ''' EngineConfiguration accepts custom context_size. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] ),
        context_size = 5,
    )
    assert config.context_size == 5


def test_125_configuration_custom_include_context():
    ''' EngineConfiguration accepts custom include_context value. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] ),
        include_context = False,
    )
    assert config.include_context is False


def test_130_configuration_custom_rule_parameters():
    ''' EngineConfiguration accepts custom rule_parameters Dictionary. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    params = immut.Dictionary( {
        'VBL201': immut.Dictionary( { 'max_depth': 3 } )
    } )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] ),
        rule_parameters = params,
    )
    assert config.rule_parameters == params


def test_135_configuration_immutable_rule_parameters():
    ''' EngineConfiguration stores immutable rule_parameters. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    params = immut.Dictionary( {
        'VBL201': immut.Dictionary( { 'max_depth': 3 } )
    } )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] ),
        rule_parameters = params,
    )
    assert isinstance( config.rule_parameters, immut.Dictionary )


def test_140_configuration_nested_parameters_immutable():
    ''' Nested rule parameter dictionaries are immutable. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    params = immut.Dictionary( {
        'VBL201': immut.Dictionary( { 'max_depth': 3 } )
    } )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'VBL201' ] ),
        rule_parameters = params,
    )
    rule_params = config.rule_parameters[ 'VBL201' ]
    assert isinstance( rule_params, immut.Dictionary )


# =============================================================================
# Report Dataclass Tests (150-199)
# =============================================================================

def test_150_report_instantiation_with_all_fields():
    ''' Report instantiates with all required fields. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    violations_module = __.cache_import_module(
        f"{__.PACKAGE_NAME}.rules.violations" )
    violation = violations_module.Violation(
        rule_id = 'TEST001',
        filename = 'test.py',
        line = 1,
        column = 1,
        message = 'Test',
        severity = 'error',
    )
    context = violations_module.ViolationContext(
        violation = violation,
        context_lines = ( 'line 1', ),
        context_start_line = 1,
    )
    report = module.Report(
        violations = ( violation, ),
        contexts = ( context, ),
        filename = 'test.py',
        rule_count = 1,
        analysis_duration_ms = 10.5,
    )
    assert report.violations == ( violation, )
    assert report.contexts == ( context, )
    assert report.filename == 'test.py'
    assert report.rule_count == 1
    assert report.analysis_duration_ms == 10.5


def test_155_report_stores_violations_as_tuple():
    ''' Report stores violations as tuple. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    violations_module = __.cache_import_module(
        f"{__.PACKAGE_NAME}.rules.violations" )
    violation = violations_module.Violation(
        rule_id = 'TEST001',
        filename = 'test.py',
        line = 1,
        column = 1,
        message = 'Test',
        severity = 'error',
    )
    report = module.Report(
        violations = ( violation, ),
        contexts = ( ),
        filename = 'test.py',
        rule_count = 1,
        analysis_duration_ms = 10.5,
    )
    assert isinstance( report.violations, tuple )


def test_160_report_stores_contexts_as_tuple():
    ''' Report stores contexts as tuple. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    report = module.Report(
        violations = ( ),
        contexts = ( ),
        filename = 'test.py',
        rule_count = 1,
        analysis_duration_ms = 10.5,
    )
    assert isinstance( report.contexts, tuple )


def test_165_report_stores_filename_string():
    ''' Report stores filename string. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    report = module.Report(
        violations = ( ),
        contexts = ( ),
        filename = 'test.py',
        rule_count = 1,
        analysis_duration_ms = 10.5,
    )
    assert report.filename == 'test.py'
    assert isinstance( report.filename, str )


def test_170_report_stores_rule_count_integer():
    ''' Report stores rule_count integer. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    report = module.Report(
        violations = ( ),
        contexts = ( ),
        filename = 'test.py',
        rule_count = 5,
        analysis_duration_ms = 10.5,
    )
    assert report.rule_count == 5
    assert isinstance( report.rule_count, int )


def test_175_report_stores_analysis_duration_float():
    ''' Report stores analysis_duration_ms float. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    report = module.Report(
        violations = ( ),
        contexts = ( ),
        filename = 'test.py',
        rule_count = 1,
        analysis_duration_ms = 12.345,
    )
    assert report.analysis_duration_ms == 12.345
    assert isinstance( report.analysis_duration_ms, float )


# =============================================================================
# Engine Initialization Tests (200-249)
# =============================================================================

def test_200_engine_initializes_with_registry_manager( mock_registry, minimal_config ):
    ''' Engine initializes with registry_manager. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    assert engine.registry_manager is not None


def test_205_engine_initializes_with_configuration( mock_registry, minimal_config ):
    ''' Engine initializes with configuration. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    assert engine.configuration is not None


def test_210_engine_stores_registry_manager_attribute( mock_registry, minimal_config ):
    ''' Engine stores registry_manager as instance attribute. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    assert engine.registry_manager is mock_registry


def test_215_engine_stores_configuration_attribute( mock_registry, minimal_config ):
    ''' Engine stores configuration as instance attribute. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    engine = module.Engine( mock_registry, minimal_config )
    assert engine.configuration is minimal_config


def test_220_engine_works_with_minimal_configuration( mock_registry ):
    ''' Engine works with minimal configuration. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] )
    )
    engine = module.Engine( mock_registry, config )
    assert engine is not None


def test_225_engine_works_with_complex_configuration( mock_registry ):
    ''' Engine works with complex configuration. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    config = module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001', 'TEST002' ] ),
        rule_parameters = immut.Dictionary( {
            'TEST001': immut.Dictionary( { 'max_depth': 5 } )
        } ),
        context_size = 3,
        include_context = False,
    )
    engine = module.Engine( mock_registry, config )
    assert engine is not None
