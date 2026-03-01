"""Pattern detection for LogSmart"""

import re
from collections import Counter, defaultdict
from typing import Dict, List, Tuple
import hashlib


class PatternDetector:
    """Detect patterns and anomalies in logs"""
    
    def __init__(self):
        self.common_patterns = {}
    
    def find_patterns(self, messages: List[str], min_frequency: int = 3) -> List[Dict]:
        """Find recurring patterns in log messages"""
        # Normalize messages by replacing variable parts
        normalized = []
        for msg in messages:
            norm = self._normalize_message(msg)
            normalized.append(norm)
        
        # Count patterns
        pattern_counts = Counter(normalized)
        
        # Filter by minimum frequency
        patterns = [
            {
                'pattern': pattern,
                'count': count,
                'example': self._find_example(messages, pattern)
            }
            for pattern, count in pattern_counts.most_common()
            if count >= min_frequency
        ]
        
        return patterns
    
    def _normalize_message(self, message: str) -> str:
        """Normalize message by replacing variable parts with placeholders"""
        # Replace common variable patterns
        normalized = message
        
        # UUIDs
        normalized = re.sub(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b', '{UUID}', normalized, flags=re.I)
        
        # IP addresses
        normalized = re.sub(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', '{IP}', normalized)
        
        # Numbers (but keep small numbers that might be meaningful)
        normalized = re.sub(r'\b\d{5,}\b', '{NUM}', normalized)
        
        # Timestamps in various formats
        normalized = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?', '{TIMESTAMP}', normalized)
        
        # File paths
        normalized = re.sub(r'/[a-zA-Z0-9_/.-]+', '{PATH}', normalized)
        
        # Email addresses
        normalized = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '{EMAIL}', normalized)
        
        # URLs
        normalized = re.sub(r'https?://[^\s]+', '{URL}', normalized)
        
        return normalized
    
    def _find_example(self, messages: List[str], pattern: str) -> str:
        """Find an original message that matches the pattern"""
        for msg in messages:
            if self._normalize_message(msg) == pattern:
                return msg
        return ""
    
    def detect_anomalies(self, entries: List[Dict], sensitivity: str = "medium") -> List[Dict]:
        """Detect anomalous log entries"""
        anomalies = []
        
        # Calculate thresholds based on sensitivity
        if sensitivity == "high":
            threshold_multiplier = 2.0
        elif sensitivity == "medium":
            threshold_multiplier = 3.0
        else:  # low
            threshold_multiplier = 5.0
        
        # Group by source
        source_counts = defaultdict(list)
        for entry in entries:
            source = entry.get('source', 'unknown')
            source_counts[source].append(entry)
        
        # Check for anomalies in each source
        for source, source_entries in source_counts.items():
            # Check error rate spikes
            error_count = sum(1 for e in source_entries if e.get('level') == 'ERROR')
            error_rate = error_count / len(source_entries) if source_entries else 0
            
            # Anomaly: High error rate
            if error_rate > 0.3:  # More than 30% errors
                anomalies.append({
                    'type': 'high_error_rate',
                    'source': source,
                    'severity': 'high' if error_rate > 0.5 else 'medium',
                    'description': f"Error rate of {error_rate:.1%} detected in {source}",
                    'details': f"{error_count} errors out of {len(source_entries)} entries"
                })
            
            # Check for burst patterns (many logs in short time)
            if len(source_entries) > 100:
                anomalies.append({
                    'type': 'log_burst',
                    'source': source,
                    'severity': 'medium',
                    'description': f"High log volume: {len(source_entries)} entries from {source}",
                    'details': "Possible burst or loop condition"
                })
        
        # Check for new error types
        error_messages = [e.get('message', '') for e in entries if e.get('level') == 'ERROR']
        unique_errors = set(self._normalize_message(msg) for msg in error_messages)
        
        if len(unique_errors) > len(error_messages) * 0.5 and len(error_messages) > 10:
            anomalies.append({
                'type': 'diverse_errors',
                'source': 'multiple',
                'severity': 'high',
                'description': f"{len(unique_errors)} unique error types detected",
                'details': "High variety of errors suggests systemic issues"
            })
        
        return anomalies
    
    def extract_error_signatures(self, error_messages: List[str]) -> Dict[str, int]:
        """Extract error signatures for grouping similar errors"""
        signatures = Counter()
        
        for msg in error_messages:
            # Create signature by keeping structure but removing variables
            signature = self._create_signature(msg)
            signatures[signature] += 1
        
        return dict(signatures)
    
    def _create_signature(self, message: str) -> str:
        """Create a signature for an error message"""
        # Remove specific values but keep structure
        sig = self._normalize_message(message)
        
        # Create hash for grouping
        return sig[:100]  # Truncate for readability