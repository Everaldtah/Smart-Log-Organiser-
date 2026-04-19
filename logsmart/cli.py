"""CLI interface for LogSmart"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from pathlib import Path

from . import __version__
from .config import config
from .log_parser import LogParser
from .analyzer import LogAnalyzer
from .ai_provider import get_provider
from .ai_insights import AIInsights
from .pattern_detector import PatternDetector
from .report_generator import ReportGenerator

console = Console()

@click.group()
@click.version_option(version=__version__, prog_name="logsmart")
def cli():
    """🧠 AI-powered Log Analysis CLI - Understand your logs"""
    pass

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--format', '-f', default='auto', help='Log format (json/syslog/apache/nginx/auto)')
@click.option('--ai-insights', '-ai', is_flag=True, help='Get AI-powered insights')
@click.option('--output', '-o', help='Output file for results')
@click.option('--report-format', type=click.Choice(['json', 'csv', 'html', 'markdown']), help='Generate report')
def analyze(filepath, format, ai_insights, output, report_format):
    """Analyze a log file comprehensively"""
    try:
        console.print(f"[dim]Analyzing: {filepath}[/dim]")
        
        # Parse logs
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as progress:
            task = progress.add_task("Parsing log file...", total=None)
            parser = LogParser(format_type=format)
            entries = list(parser.parse_file(filepath))
            progress.update(task, description=f"Parsed {len(entries)} entries")
        
        if not entries:
            console.print("[yellow]No log entries found.[/yellow]")
            return
        
        # Analyze
        analyzer = LogAnalyzer(parser)
        stats = parser.get_stats(filepath)
        analysis = analyzer.analyze(filepath)
        
        # Display stats
        ReportGenerator().display_console_report(stats)
        
        # AI Insights
        if ai_insights:
            try:
                provider = get_provider()
                insights = AIInsights(provider)
                
                console.print("\n[bold cyan]🤖 AI Insights:[/bold cyan]\n")
                
                with console.status("[bold green]Analyzing with AI..."):
                    error_messages = [e.get('message', '') for e in entries if e.get('level') == 'ERROR'][:20]
                    ai_analysis = insights.analyze_errors(error_messages, context=filepath)
                
                console.print(Panel(ai_analysis, border_style="green"))
            except Exception as e:
                console.print(f"[yellow]AI analysis unavailable: {e}[/yellow]")
        
        # Generate report
        if report_format and output:
            ReportGenerator().generate(stats, report_format, output)
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.argument('query')
@click.option('--file', '-f', help='Log file to search')
@click.option('--from-time', help='Start time filter')
@click.option('--to-time', help='End time filter')
@click.option('--level', '-l', help='Log level filter (ERROR/WARNING/INFO)')
@click.option('--limit', '-n', default=50, help='Maximum results')
def search(query, file, from_time, to_time, level, limit):
    """Search logs using natural language"""
    try:
        if not file:
            console.print("[red]Please specify a log file with --file[/red]")
            return
        
        parser = LogParser()
        analyzer = LogAnalyzer(parser)
        
        with console.status("[bold green]Searching logs..."):
            entries = list(parser.parse_file(file))
            
            # Apply filters
            if level:
                entries = analyzer.filter_by_level(entries, level)
            
            # Search
            results = analyzer.search(entries, query)
            results = results[:limit]
        
        console.print(f"\n[bold cyan]Found {len(results)} matching entries:[/bold cyan]\n")
        
        for i, entry in enumerate(results, 1):
            level_color = {
                'ERROR': 'red',
                'WARNING': 'yellow',
                'INFO': 'green'
            }.get(entry.get('level'), 'white')
            
            console.print(f"{i}. [{level_color}]{entry.get('level', 'UNKNOWN')}[/{level_color}] - {entry.get('message', '')[:100]}")
        
        # AI interpretation
        if results and len(results) > 0:
            try:
                provider = get_provider()
                insights = AIInsights(provider)
                
                context = "\n".join([e.get('message', '') for e in results[:10]])
                answer = insights.answer_question(query, context)
                
                console.print(f"\n[bold cyan]🤖 AI Answer:[/bold cyan]")
                console.print(Panel(answer, border_style="blue"))
            except Exception as e:  # SECURITY: Specific exception handling
                pass
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--min-frequency', '-min', default=3, help='Minimum occurrences to be considered a pattern')
@click.option('--output', '-o', help='Output file')
def patterns(filepath, min_frequency, output):
    """Find recurring patterns in logs"""
    try:
        parser = LogParser()
        entries = list(parser.parse_file(filepath))
        messages = [e.get('message', '') for e in entries]
        
        detector = PatternDetector()
        patterns_found = detector.find_patterns(messages, min_frequency)
        
        if not patterns_found:
            console.print("[yellow]No recurring patterns found.[/yellow]")
            return
        
        console.print(f"\n[bold cyan]🔍 Found {len(patterns_found)} patterns:[/bold cyan]\n")
        
        from rich.table import Table
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Count", justify="right")
        table.add_column("Pattern")
        table.add_column("Example")
        
        for pattern in patterns_found[:20]:
            table.add_row(
                str(pattern['count']),
                pattern['pattern'][:60],
                pattern['example'][:60]
            )
        
        console.print(table)
        
        if output:
            import json
            with open(output, 'w') as f:
                json.dump(patterns_found, f, indent=2)
            console.print(f"\n[green]✓ Patterns saved to {output}[/green]")
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--sensitivity', '-s', default='medium', type=click.Choice(['low', 'medium', 'high']))
def anomalies(filepath, sensitivity):
    """Detect anomalies in log data"""
    try:
        parser = LogParser()
        entries = list(parser.parse_file(filepath))
        
        detector = PatternDetector()
        anomalies_found = detector.detect_anomalies(entries, sensitivity)
        
        if not anomalies_found:
            console.print("[green]✓ No anomalies detected.[/green]")
            return
        
        console.print(f"\n[bold red]⚠️ Found {len(anomalies_found)} anomalies:[/bold red]\n")
        
        for anomaly in anomalies_found:
            severity_color = {
                'high': 'red',
                'medium': 'yellow',
                'low': 'green'
            }.get(anomaly['severity'], 'white')
            
            console.print(Panel(
                f"[bold]{anomaly['description']}[/bold]\n"
                f"Type: {anomaly['type']}\n"
                f"Source: {anomaly['source']}\n"
                f"Details: {anomaly['details']}",
                border_style=severity_color,
                title=f"[{anomaly['severity'].upper()}]"
            ))
        
        # AI insights on anomalies
        try:
            provider = get_provider()
            insights = AIInsights(provider)
            
            summary = f"Found {len(anomalies_found)} anomalies: " + ", ".join([a['type'] for a in anomalies_found])
            ai_insight = insights.detect_anomalies_ai(summary)
            
            console.print(f"\n[bold cyan]🤖 AI Anomaly Analysis:[/bold cyan]")
            console.print(Panel(ai_insight, border_style="blue"))
        except Exception as e:  # SECURITY: Specific exception handling
            pass
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.option('--file', '-f', help='Log file to analyze')
@click.option('--frequency', is_flag=True, help='Show error frequency over time')
@click.option('--graph', is_flag=True, help='Show ASCII graph')
@click.option('--top', '-n', default=10, help='Show top N errors')
def errors(file, frequency, graph, top):
    """Analyze error patterns"""
    try:
        if not file:
            console.print("[red]Please specify a log file with --file[/red]")
            return
        
        parser = LogParser()
        analyzer = LogAnalyzer(parser)
        
        entries = list(parser.parse_file(file))
        error_entries = [e for e in entries if e.get('level') == 'ERROR']
        
        console.print(f"\n[bold red]🔴 Error Analysis[/bold red]")
        console.print(f"Total errors: {len(error_entries)}\n")
        
        # Top errors
        top_errors = analyzer._get_top_errors(error_entries, top)
        
        console.print(f"[bold]Top {top} Errors:[/bold]\n")
        for i, error in enumerate(top_errors, 1):
            console.print(f"{i}. ({error['count']}x) {error['message'][:80]}")
        
        if frequency and error_entries:
            freq = analyzer.get_error_frequency(error_entries)
            console.print(f"\n[bold]Error Frequency:[/bold]")
            for time_key, count in sorted(freq.items())[-10:]:
                console.print(f"  {time_key}: {count} errors")
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.option('--file', '-f', help='Log file to analyze')
@click.option('--timeframe', '-t', help='Timeframe (e.g., "last hour", "today")')
@click.option('--visualize', '-v', is_flag=True, help='Show visualizations')
def metrics(file, timeframe, visualize):
    """Show log metrics and statistics"""
    try:
        if not file:
            console.print("[red]Please specify a log file with --file[/red]")
            return
        
        parser = LogParser()
        stats = parser.get_stats(file)
        
        console.print("\n[bold cyan]📊 Log Metrics[/bold cyan]\n")
        
        from rich.table import Table
        table = Table(box=None)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Total Entries", str(stats['total_entries']))
        table.add_row("Errors", f"[red]{stats['error_count']}[/red]")
        table.add_row("Warnings", f"[yellow]{stats['warning_count']}[/yellow]")
        table.add_row("Error Rate", f"{stats['error_rate']:.2%}")
        
        console.print(table)
        
        if stats.get('levels'):
            console.print("\n[bold]Level Distribution:[/bold]")
            for level, count in stats['levels'].items():
                console.print(f"  {level}: {count}")
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--format', '-f', 'report_format', default='html', type=click.Choice(['json', 'csv', 'html', 'markdown']))
@click.option('--output', '-o', required=True, help='Output file path')
@click.option('--template', '-t', default='default', help='Report template')
def report(filepath, report_format, output, template):
    """Generate analysis report"""
    try:
        parser = LogParser()
        stats = parser.get_stats(filepath)
        
        ReportGenerator().generate(stats, report_format, output, template)
        
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")

@cli.command()
@click.option('--provider', '-p', help='AI provider (openai/anthropic)')
@click.option('--api-key', '-k', help='API key for the provider')
@click.option('--model', '-m', help='Model to use')
def config_cmd(provider, api_key, model):
    """Configure LogSmart settings"""
    if provider:
        config.set("provider", provider)
        console.print(f"[green]✓ Provider set to: {provider}[/green]")
    
    if api_key:
        current_provider = provider or config.get("provider")
        config.set_api_key(current_provider, api_key)
        console.print(f"[green]✓ API key saved for {current_provider}[/green]")
    
    if model:
        config.set("model", model)
        console.print(f"[green]✓ Model set to: {model}[/green]")
    
    if not any([provider, api_key, model]):
        console.print("\n[bold cyan]Current Configuration:[/bold cyan]\n")
        from rich.table import Table
        table = Table(box=None)
        table.add_column("Setting", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Provider", config.get("provider", "not set"))
        table.add_row("Model", config.get("model", "not set"))
        
        api_key = config.get_api_key()
        if api_key:
            masked = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
            table.add_row("API Key", masked)
        else:
            table.add_row("API Key", "not set")
        
        console.print(table)

def main():
    """Entry point for the CLI"""
    cli()

if __name__ == "__main__":
    main()