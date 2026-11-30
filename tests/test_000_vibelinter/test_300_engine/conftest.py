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

''' Shared fixtures and mock rules for engine tests. '''


import frigid as immut
import libcst
import libcst.metadata
import pytest

from .. import __


# =============================================================================
# Mock Rules for Testing
# =============================================================================

# Load base rule at module level for inheritance
_base_module = __.cache_import_module( f"{__.PACKAGE_NAME}.rules.base" )

class MockViolationRule( _base_module.BaseRule ):
    ''' Test rule that produces predictable violations on function definitions. '''

    def __init__(
        self, filename: str,
        wrapper: libcst.metadata.MetadataWrapper,
        source_lines: tuple[ str, ... ],
        **kwargs
    ) -> None:
        super( ).__init__( filename, wrapper, source_lines )
        self._functions_seen = 0
        self.parameters = kwargs

    @property
    def rule_id( self ) -> str:
        return 'TEST001'

    def visit_FunctionDef( self, node: libcst.FunctionDef ) -> None:
        ''' Produces violation for each function definition. '''
        self._functions_seen += 1
        self._produce_violation( node, 'Test violation', 'error' )

    def _analyze_collections( self ) -> None:
        ''' No collection analysis needed for this test rule. '''
        pass


class MockCleanRule( _base_module.BaseRule ):
    ''' Test rule that never produces violations. '''

    def __init__(
        self, filename: str,
        wrapper: libcst.metadata.MetadataWrapper,
        source_lines: tuple[ str, ... ]
    ) -> None:
        super( ).__init__( filename, wrapper, source_lines )

    @property
    def rule_id( self ) -> str:
        return 'TEST002'

    def _analyze_collections( self ) -> None:
        ''' No violations produced. '''
        pass


class MockFailingRule( _base_module.BaseRule ):
    ''' Test rule that raises exception during execution. '''

    def __init__(
        self, filename: str,
        wrapper: libcst.metadata.MetadataWrapper,
        source_lines: tuple[ str, ... ]
    ) -> None:
        super( ).__init__( filename, wrapper, source_lines )

    @property
    def rule_id( self ) -> str:
        return 'TEST003'

    def visit_Module( self, node: libcst.Module ) -> None:
        ''' Raises exception during visit. '''
        raise RuntimeError( 'Test rule execution failure' )

    def _analyze_collections( self ) -> None:
        ''' Not reached due to exception. '''
        pass


class MockInstantiationFailingRule:
    ''' Test rule that raises exception during instantiation. '''

    def __init__(
        self, filename: str,
        wrapper: libcst.metadata.MetadataWrapper,
        source_lines: tuple[ str, ... ]
    ) -> None:
        raise RuntimeError( 'Test rule instantiation failure' )


# =============================================================================
# Test Fixtures
# =============================================================================

@pytest.fixture
def mock_registry():
    ''' Creates mock rule registry with test rules. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.rules.registry" )
    registry = {
        'TEST001': module.RuleDescriptor(
            vbl_code = 'TEST001',
            descriptive_name = 'test-violation',
            description = 'Test rule that produces violations',
            category = 'test',
            subcategory = 'mock',
            rule_class = MockViolationRule,
        ),
        'TEST002': module.RuleDescriptor(
            vbl_code = 'TEST002',
            descriptive_name = 'test-clean',
            description = 'Test rule that produces no violations',
            category = 'test',
            subcategory = 'mock',
            rule_class = MockCleanRule,
        ),
        'TEST003': module.RuleDescriptor(
            vbl_code = 'TEST003',
            descriptive_name = 'test-failing',
            description = 'Test rule that fails during execution',
            category = 'test',
            subcategory = 'mock',
            rule_class = MockFailingRule,
        ),
        'TEST004': module.RuleDescriptor(
            vbl_code = 'TEST004',
            descriptive_name = 'test-instantiation-failing',
            description = 'Test rule that fails during instantiation',
            category = 'test',
            subcategory = 'mock',
            rule_class = MockInstantiationFailingRule,
        ),
    }
    return module.RuleRegistryManager( registry )


@pytest.fixture
def minimal_config():
    ''' Creates minimal engine configuration. '''
    module = __.cache_import_module( f"{__.PACKAGE_NAME}.engine" )
    return module.EngineConfiguration(
        enabled_rules = frozenset( [ 'TEST001' ] ),
        rule_parameters = immut.Dictionary( ),
    )

