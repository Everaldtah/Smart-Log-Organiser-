"""AI-powered insights for LogSmart"""

from typing import Dict, List, Any
from .ai_provider import get_provider


class AIInsights:
    """Generate AI-powered insights from logs"""
    
    def __init__(self, provider=None):
        self.provider = provider or get_provider()
    
    def analyze_errors(self, error_messages: List[str], context: str = "") -> str:
        """AI analysis of error patterns"""
        if not error_messages:
            return "No errors found to analyze."
        
        errors_text = "\n".join([f"- {msg}" for msg in error_messages[:20]])
        
        prompt = f"""Analyze these error messages from a log file and provide insights.

Context: {context if context else "Application logs"}

Error Messages:
{errors_text}

Provide a comprehensive analysis including:
1. **Root Cause Analysis** - What likely caused these errors?
2. **Pattern Recognition** - Are there common patterns?
3. **Impact Assessment** - How severe is this issue?
4. **Recommended Actions** - What should be done to fix this?
5. **Prevention** - How to prevent this in the future?

Format your response in clear sections with actionable insights."""

        return self.provider.generate_text(prompt, max_tokens=1200)
    
    def summarize_logs(self, stats: Dict, sample_entries: List[str]) -> str:
        """Generate AI summary of log data"""
        entries_sample = "\n".join([f"- {e}" for e in sample_entries[:10]])
        
        prompt = f"""Summarize this log analysis data:

Statistics:
- Total entries: {stats.get('total_entries', 0)}
- Error count: {stats.get('error_count', 0)}
- Warning count: {stats.get('warning_count', 0)}
- Error rate: {stats.get('error_rate', 0):.2%}

Level distribution: {stats.get('levels', {})}

Sample entries:
{entries_sample}

Provide:
1. **Executive Summary** - 2-3 sentence overview
2. **Key Findings** - Most important observations
3. **Areas of Concern** - What needs attention
4. **Recommendations** - Actionable next steps"""

        return self.provider.generate_text(prompt, max_tokens=800)
    
    def answer_question(self, question: str, log_context: str) -> str:
        """Answer natural language questions about logs"""
        prompt = f"""Based on the following log data, answer this question:

Question: {question}

Log Context:
{log_context[:4000]}

Provide a clear, concise answer based on the log data. If the information isn't available, say so."""

        return self.provider.generate_text(prompt, max_tokens=600)
    
    def detect_anomalies_ai(self, entries_summary: str) -> str:
        """Use AI to detect anomalies"""
        prompt = f"""Analyze this log summary and identify any anomalies or unusual patterns:

{entries_summary}

Look for:
1. Unusual error spikes
2. Strange patterns or sequences
3. Unexpected behavior
4. Potential security issues
5. Performance degradation signs

Report any anomalies found with explanations."""

        return self.provider.generate_text(prompt, max_tokens=800)
    
    def suggest_monitoring(self, error_patterns: List[str]) -> str:
        """Suggest monitoring and alerting rules"""
        patterns_text = "\n".join([f"- {p}" for p in error_patterns[:15]])
        
        prompt = f"""Based on these error patterns, suggest monitoring and alerting rules:

Error Patterns:
{patterns_text}

Provide:
1. **Critical Alerts** - Immediate action required
2. **Warning Thresholds** - Early warning signs
3. **SLI/SLO Recommendations** - Service level indicators
4. **Dashboard Suggestions** - Key metrics to visualize
5. **Runbook Suggestions** - How to respond to these alerts"""

        return self.provider.generate_text(prompt, max_tokens=1000)