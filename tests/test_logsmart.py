"""Tests for LogSmart"""

import pytest
from unittest.mock import patch, MagicMock
from logsmart.log_parser import LogParser
from logsmart.analyzer import LogAnalyzer


class TestLogParser:
    """Test log parsing functionality"""
    
    def test_parse_json_log(self):
        """Test parsing JSON log entries"""
        parser = LogParser()
        line = '{"timestamp": "2024-01-01T10:00:00Z", "level": "ERROR", "message": "Test error"}'
        result = parser._parse_json(line)
        
        assert result is not None
        assert result['level'] == 'ERROR'
        assert result['message'] == 'Test error'
    
    def test_extract_level(self):
        """Test log level extraction"""
        parser = LogParser()
        
        assert parser._extract_level("ERROR: Something failed") == 'ERROR'
        assert parser._extract_level("Warning: Deprecated") == 'WARNING'
        assert parser._extract_level("Just a message") == 'UNKNOWN'


class TestLogAnalyzer:
    """Test log analysis functionality"""
    
    def test_analyze_levels(self):
        """Test level distribution analysis"""
        parser = LogParser()
        analyzer = LogAnalyzer(parser)
        
        entries = [
            {'level': 'ERROR', 'message': 'Error 1'},
            {'level': 'ERROR', 'message': 'Error 2'},
            {'level': 'INFO', 'message': 'Info 1'},
        ]
        
        distribution = analyzer._analyze_levels(entries)
        
        assert distribution['ERROR'] == 2
        assert distribution['INFO'] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])