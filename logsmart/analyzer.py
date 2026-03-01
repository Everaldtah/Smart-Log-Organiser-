"""Log analysis engine for LogSmart"""

from collections import Counter
from typing import Dict, List, Any
from .log_parser import LogParser


class LogAnalyzer:
    """Analyze log data and extract insights"""
    
    def __init__(self, parser: LogParser = None):
        self.parser = parser or LogParser()
    
    def analyze(self, filepath: str) -> Dict[str, Any]:
        """Comprehensive log analysis"""
        entries = list(self.parser.parse_file(filepath))
        
        if not entries:
            return {"error": "No log entries found"}
        
        return {
            'total_entries': len(entries),
            'time_range': self._get_time_range(entries),
            'level_distribution': self._analyze_levels(entries),
            'top_errors': self._get_top_errors(entries),
            'top_sources': self._get_top_sources(entries),
            'error_messages': self._get_error_messages(entries),
            'hourly_distribution': self._hourly_distribution(entries),
        }
    
    def _get_time_range(self, entries: List[Dict]) -> Dict:
        """Get time range of log entries"""
        timestamps = [e.get('timestamp') for e in entries if e.get('timestamp')]
        if not timestamps:
            return {'start': None, 'end': None}
        return {'start': timestamps[0], 'end': timestamps[-1]}
    
    def _analyze_levels(self, entries: List[Dict]) -> Dict:
        """Analyze log level distribution"""
        levels = [e.get('level', 'UNKNOWN') for e in entries]
        return dict(Counter(levels))
    
    def _get_top_errors(self, entries: List[Dict], n: int = 10) -> List[Dict]:
        """Get most common error messages"""
        error_entries = [e for e in entries if e.get('level') == 'ERROR']
        messages = [e.get('message', '') for e in error_entries]
        
        counter = Counter(messages)
        return [
            {'message': msg, 'count': count}
            for msg, count in counter.most_common(n)
        ]
    
    def _get_top_sources(self, entries: List[Dict], n: int = 10) -> List[Dict]:
        """Get most active log sources"""
        sources = [e.get('source', 'unknown') for e in entries]
        counter = Counter(sources)
        return [
            {'source': src, 'count': count}
            for src, count in counter.most_common(n)
        ]
    
    def _get_error_messages(self, entries: List[Dict]) -> List[str]:
        """Extract unique error messages"""
        errors = set()
        for entry in entries:
            if entry.get('level') == 'ERROR':
                msg = entry.get('message', '')
                # Truncate long messages
                if len(msg) > 200:
                    msg = msg[:200] + "..."
                errors.add(msg)
        return list(errors)[:50]  # Limit to 50 unique errors
    
    def _hourly_distribution(self, entries: List[Dict]) -> Dict:
        """Get hourly distribution of log entries"""
        hours = []
        for entry in entries:
            ts = entry.get('timestamp')
            if ts:
                # Try to extract hour from timestamp
                # This is a simplified version
                hours.append(ts[:13] if len(ts) > 13 else ts)
        
        return dict(Counter(hours))
    
    def search(self, entries: List[Dict], query: str, case_sensitive: bool = False) -> List[Dict]:
        """Search log entries"""
        results = []
        query = query if case_sensitive else query.lower()
        
        for entry in entries:
            message = entry.get('message', '')
            search_text = message if case_sensitive else message.lower()
            
            if query in search_text:
                results.append(entry)
        
        return results
    
    def filter_by_level(self, entries: List[Dict], level: str) -> List[Dict]:
        """Filter entries by log level"""
        return [e for e in entries if e.get('level') == level]
    
    def filter_by_time_range(self, entries: List[Dict], start_time: str, end_time: str) -> List[Dict]:
        """Filter entries by time range"""
        return [
            e for e in entries
            if start_time <= str(e.get('timestamp', '')) <= end_time
        ]
    
    def get_error_frequency(self, entries: List[Dict]) -> Dict:
        """Calculate error frequency over time"""
        error_entries = [e for e in entries if e.get('level') == 'ERROR']
        
        # Group by timestamp prefix (date + hour)
        time_groups = {}
        for entry in error_entries:
            ts = entry.get('timestamp', '')
            if ts:
                time_key = ts[:13]  # YYYY-MM-DD HH
                time_groups[time_key] = time_groups.get(time_key, 0) + 1
        
        return time_groups