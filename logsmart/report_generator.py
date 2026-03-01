"""Report generation for LogSmart"""

import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()


class ReportGenerator:
    """Generate reports in various formats"""
    
    def __init__(self):
        self.templates = {
            'default': self._default_template,
            'security': self._security_template,
            'performance': self._performance_template,
        }
    
    def generate(self, analysis_data: Dict, format_type: str, output_path: str, template: str = 'default'):
        """Generate report in specified format"""
        if format_type == 'json':
            self._generate_json(analysis_data, output_path)
        elif format_type == 'csv':
            self._generate_csv(analysis_data, output_path)
        elif format_type == 'html':
            self._generate_html(analysis_data, output_path, template)
        elif format_type == 'markdown':
            self._generate_markdown(analysis_data, output_path)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
        
        console.print(f"[green]✓ Report generated: {output_path}[/green]")
    
    def _generate_json(self, data: Dict, output_path: str):
        """Generate JSON report"""
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def _generate_csv(self, data: Dict, output_path: str):
        """Generate CSV report"""
        # Flatten data for CSV
        rows = []
        if 'top_errors' in data:
            for error in data['top_errors']:
                rows.append({
                    'type': 'error',
                    'message': error.get('message', ''),
                    'count': error.get('count', 0)
                })
        
        if rows:
            with open(output_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
    
    def _generate_html(self, data: Dict, output_path: str, template: str):
        """Generate HTML report"""
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>LogSmart Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 2px solid #007acc; padding-bottom: 10px; }}
        h2 {{ color: #555; margin-top: 30px; }}
        .stat-box {{ display: inline-block; margin: 10px; padding: 20px; background: #f0f0f0; border-radius: 5px; min-width: 150px; }}
        .stat-value {{ font-size: 32px; font-weight: bold; color: #007acc; }}
        .stat-label {{ color: #666; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #007acc; color: white; }}
        tr:hover {{ background: #f5f5f5; }}
        .error {{ color: #d32f2f; }}
        .warning {{ color: #f57c00; }}
        .info {{ color: #388e3c; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 LogSmart Analysis Report</h1>
        <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <h2>📈 Summary Statistics</h2>
        <div class="stat-box">
            <div class="stat-value">{data.get('total_entries', 0)}</div>
            <div class="stat-label">Total Entries</div>
        </div>
        <div class="stat-box">
            <div class="stat-value error">{data.get('error_count', 0)}</div>
            <div class="stat-label">Errors</div>
        </div>
        <div class="stat-box">
            <div class="stat-value warning">{data.get('warning_count', 0)}</div>
            <div class="stat-label">Warnings</div>
        </div>
        
        <h2>🔴 Top Errors</h2>
        <table>
            <tr><th>Message</th><th>Count</th></tr>
            {self._generate_error_rows(data.get('top_errors', []))}
        </table>
    </div>
</body>
</html>"""
        
        with open(output_path, 'w') as f:
            f.write(html_content)
    
    def _generate_error_rows(self, errors: List[Dict]) -> str:
        """Generate HTML table rows for errors"""
        rows = ""
        for error in errors[:10]:
            msg = error.get('message', '')[:100]
            count = error.get('count', 0)
            rows += f"<tr><td>{msg}</td><td>{count}</td></tr>"
        return rows
    
    def _generate_markdown(self, data: Dict, output_path: str):
        """Generate Markdown report"""
        md_content = f"""# LogSmart Analysis Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

- **Total Entries:** {data.get('total_entries', 0)}
- **Errors:** {data.get('error_count', 0)}
- **Warnings:** {data.get('warning_count', 0)}
- **Error Rate:** {data.get('error_rate', 0):.2%}

## Top Errors

| Message | Count |
|---------|-------|
"""
        
        for error in data.get('top_errors', [])[:10]:
            msg = error.get('message', '')[:80].replace('|', '\\|')
            count = error.get('count', 0)
            md_content += f"| {msg} | {count} |\n"
        
        with open(output_path, 'w') as f:
            f.write(md_content)
    
    def _default_template(self, data: Dict) -> str:
        """Default report template"""
        return "default"
    
    def _security_template(self, data: Dict) -> str:
        """Security-focused template"""
        return "security"
    
    def _performance_template(self, data: Dict) -> str:
        """Performance-focused template"""
        return "performance"
    
    def display_console_report(self, data: Dict):
        """Display report in console"""
        console.print("\n[bold cyan]📊 Log Analysis Report[/bold cyan]\n")
        
        # Stats table
        stats_table = Table(title="Summary Statistics", box=box.ROUNDED)
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", style="green")
        
        stats_table.add_row("Total Entries", str(data.get('total_entries', 0)))
        stats_table.add_row("Errors", str(data.get('error_count', 0)))
        stats_table.add_row("Warnings", str(data.get('warning_count', 0)))
        stats_table.add_row("Error Rate", f"{data.get('error_rate', 0):.2%}")
        
        console.print(stats_table)
        
        # Top errors
        if data.get('top_errors'):
            console.print("\n[bold red]🔴 Top Errors:[/bold red]")
            error_table = Table(box=box.SIMPLE)
            error_table.add_column("Message", style="white")
            error_table.add_column("Count", style="red", justify="right")
            
            for error in data['top_errors'][:5]:
                msg = error.get('message', '')[:60]
                if len(error.get('message', '')) > 60:
                    msg += "..."
                error_table.add_row(msg, str(error.get('count', 0)))
            
            console.print(error_table)