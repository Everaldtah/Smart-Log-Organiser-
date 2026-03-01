"""Log parsing engine for LogSmart"""

import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Iterator
from pathlib import Path


class LogParser:
    """Parse various log formats"""
    
    # Common log patterns
    PATTERNS = {
        'syslog': r'^(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+(\S+)\s+(.*?):\s*(.*)$',
        'apache_common': r'^(\S+)\s+(\S+)\s+(\S+)\s+\[([^\]]+)\]\s+"([^"]+)"\s+(\d{3})\s+(\S+)',
        'apache_error': r'^\[([^\]]+)\]\s+\[(\w+)\]\s+\[(\w+)\]\s+(.*)$',
        'nginx': r'^(\S+)\s+-\s+(\S+)\s+\[([^\]]+)\]\s+"([^"]+)"\s+(\d{3})\s+(\d+)\s+"([^"]*)"\s+"([^"]*)"',
    }
    
    def __init__(self, format_type: str = 'auto'):
        self.format_type = format_type
    
    def parse_file(self, filepath: str, format_type: str = None) -> Iterator[Dict]:
        """Parse a log file and yield structured entries"""
        format_type = format_type or self.format_type
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"Log file not found: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                parsed = self._parse_line(line, format_type)
                if parsed:
                    parsed['line_number'] = line_num
                    parsed['raw'] = line
                    yield parsed
    
    def _parse_line(self, line: str, format_type: str) -> Optional[Dict]:
        """Parse a single log line"""
        if format_type == 'json':
            return self._parse_json(line)
        elif format_type == 'auto':
            # Try to auto-detect format
            return self._auto_detect(line)
        elif format_type in self.PATTERNS:
            return self._parse_with_pattern(line, format_type)
        else:
            # Return as plain text
            return {'message': line, 'timestamp': None, 'level': 'UNKNOWN'}
    
    def _parse_json(self, line: str) -> Optional[Dict]:
        """Parse JSON log entry"""
        try:
            data = json.loads(line)
            # Normalize common fields
            result = {
                'message': data.get('message', data.get('msg', str(data))),
                'timestamp': data.get('timestamp', data.get('time', data.get('@timestamp'))),
                'level': data.get('level', data.get('severity', 'UNKNOWN')),
                'source': data.get('source', data.get('logger', 'unknown')),
            }
            # Add any additional fields
            for key, value in data.items():
                if key not in result:
                    result[key] = value
            return result
        except json.JSONDecodeError:
            return None
    
    def _parse_with_pattern(self, line: str, pattern_name: str) -> Optional[Dict]:
        """Parse using regex pattern"""
        pattern = self.PATTERNS.get(pattern_name)
        if not pattern:
            return None
        
        match = re.match(pattern, line)
        if match:
            groups = match.groups()
            if pattern_name == 'syslog':
                return {
                    'timestamp': groups[0],
                    'hostname': groups[1],
                    'source': groups[2],
                    'message': groups[3],
                    'level': self._extract_level(groups[3])
                }
            elif pattern_name in ['apache_common', 'nginx']:
                return {
                    'ip': groups[0],
                    'timestamp': groups[2],
                    'request': groups[3],
                    'status_code': int(groups[4]),
                    'level': 'ERROR' if int(groups[4]) >= 500 else 'INFO'
                }
            elif pattern_name == 'apache_error':
                return {
                    'timestamp': groups[0],
                    'level': groups[1],
                    'source': groups[2],
                    'message': groups[3]
                }
        return None
    
    def _auto_detect(self, line: str) -> Optional[Dict]:
        """Auto-detect log format"""
        # Try JSON first
        json_result = self._parse_json(line)
        if json_result:
            return json_result
        
        # Try pattern matching
        for pattern_name in self.PATTERNS:
            result = self._parse_with_pattern(line, pattern_name)
            if result:
                return result
        
        # Fallback: try to extract timestamp and level
        return self._extract_basic_info(line)
    
    def _extract_basic_info(self, line: str) -> Dict:
        """Extract basic info from unstructured log"""
        # Common timestamp patterns
        timestamp_patterns = [
            r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}',
            r'\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2}',
            r'\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}',
        ]
        
        timestamp = None
        for pattern in timestamp_patterns:
            match = re.search(pattern, line)
            if match:
                timestamp = match.group(0)
                break
        
        # Extract log level
        level = self._extract_level(line)
        
        return {
            'message': line,
            'timestamp': timestamp,
            'level': level
        }
    
    def _extract_level(self, message: str) -> str:
        """Extract log level from message"""
        level_patterns = {
            'ERROR': r'\b(ERROR|CRITICAL|FATAL|EXCEPTION)\b',
            'WARNING': r'\b(WARN|WARNING)\b',
            'INFO': r'\b(INFO|INFORMATION)\b',
            'DEBUG': r'\b(DEBUG|TRACE)\b',
        }
        
        message_upper = message.upper()
        for level, pattern in level_patterns.items():
            if re.search(pattern, message_upper):
                return level
        
        return 'UNKNOWN'
    
    def get_stats(self, filepath: str) -> Dict:
        """Get basic statistics about log file"""
        total_lines = 0
        error_count = 0
        warning_count = 0
        levels = {}
        
        for entry in self.parse_file(filepath):
            total_lines += 1
            level = entry.get('level', 'UNKNOWN')
            levels[level] = levels.get(level, 0) + 1
            
            if level == 'ERROR':
                error_count += 1
            elif level == 'WARNING':
                warning_count += 1
        
        return {
            'total_entries': total_lines,
            'error_count': error_count,
            'warning_count': warning_count,
            'levels': levels,
            'error_rate': error_count / total_lines if total_lines > 0 else 0
        }