# Smart Log Organizer (logsmart)

🧠 AI-powered log analysis CLI tool that reads your logs, finds patterns, detects anomalies, and tells you what's wrong.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-0.1.0-orange.svg)

## ✨ Features

- 🤖 **AI Error Analysis** - Intelligent error detection and root cause analysis
- 📊 **Pattern Recognition** - Automatically identify recurring patterns
- ⚠️ **Anomaly Detection** - Spot unusual behavior in your logs
- 📈 **Log Metrics** - Comprehensive statistics and insights
- 🔍 **Smart Search** - Natural language queries for log data
- 🚨 **Alert Generation** - Create alerts based on log patterns
- 📁 **Multi-format Support** - JSON, syslog, Apache, Nginx, custom formats
- 🔄 **Real-time Streaming** - Monitor logs as they arrive
- 📤 **Export Reports** - JSON, CSV, HTML, PDF reports

## 🚀 Quick Start

### Installation

```bash
# Install from source
git clone https://github.com/Everaldtah/Smart-Log-Organiser-.git
cd Smart-Log-Organiser-
pip install -e .

# Or via pip (coming soon)
pip install logsmart
```

### Configuration

Set your AI provider API key:

```bash
# OpenAI
export OPENAI_API_KEY="your-key-here"

# Anthropic (Claude)
export ANTHROPIC_API_KEY="your-key-here"
```

## 📖 Usage

### Analyze a Log File

```bash
# Basic analysis
logsmart analyze /var/log/nginx/error.log

# With specific format
logsmart analyze app.log --format json

# Get AI insights
logsmart analyze server.log --ai-insights
```

### Search Logs

```bash
# Natural language search
logsmart search "show me all database connection errors"

# Pattern search
logsmart search "error" --file app.log

# Time range search
logsmart search "failed login" --from "2024-01-01" --to "2024-01-31"
```

### Real-time Monitoring

```bash
# Stream and analyze logs in real-time
logsmart stream /var/log/app.log

# With anomaly detection
logsmart stream access.log --detect-anomalies
```

### Pattern Detection

```bash
# Find recurring patterns
logsmart patterns error.log

# Detect anomalies
logsmart anomalies server.log

# Error frequency analysis
logsmart errors --frequency --graph
```

### Generate Reports

```bash
# HTML report
logsmart report access.log --format html --output report.html

# JSON export for further processing
logsmart report app.log --format json --output data.json

# PDF report with graphs
logsmart report nginx.log --format pdf --output analysis.pdf
```

## 🛠️ Commands Reference

| Command | Description | Options |
|---------|-------------|---------|
| `logsmart analyze` | Analyze log file | `--format`, `--ai-insights`, `--output` |
| `logsmart search` | Search with NLP | `--from`, `--to`, `--level`, `--limit` |
| `logsmart stream` | Real-time monitoring | `--detect-anomalies`, `--alert` |
| `logsmart patterns` | Find patterns | `--min-frequency`, `--output` |
| `logsmart anomalies` | Detect anomalies | `--sensitivity`, `--time-window` |
| `logsmart errors` | Error analysis | `--frequency`, `--graph`, `--top` |
| `logsmart metrics` | Log statistics | `--timeframe`, `--visualize` |
| `logsmart report` | Generate reports | `--format`, `--template` |
| `logsmart config` | Configure settings | `--provider`, `--api-key`, `--model` |

## 🔧 Supported Log Formats

- **JSON** - Structured JSON logs
- **Syslog** - Standard syslog format
- **Apache** - Apache access/error logs
- **Nginx** - Nginx access/error logs
- **CSV** - Comma-separated values
- **Custom** - Define your own patterns

## ⚙️ Configuration

### Config File

Stored in `~/.logsmart/config.json`:

```json
{
  "provider": "openai",
  "model": "gpt-4",
  "max_tokens": 1000,
  "default_format": "auto",
  "anomaly_sensitivity": "medium",
  "max_file_size_mb": 100
}
```

### Environment Variables

- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key
- `LOGSMART_PROVIDER` - Default AI provider
- `LOGSMART_MODEL` - Default model

## 📊 Example Workflows

### 1. Debugging Production Issues

```bash
# Analyze recent errors
logsmart analyze /var/log/app/error.log --ai-insights

# Search for specific error pattern
logsmart search "database timeout" --file error.log --from "last 24 hours"

# Get error frequency
logsmart errors --frequency --graph
```

### 2. Security Audit

```bash
# Find suspicious activity
logsmart search "failed authentication" --level ERROR

# Detect anomalies in access logs
logsmart anomalies access.log --sensitivity high

# Generate security report
logsmart report auth.log --format pdf --template security
```

### 3. Performance Monitoring

```bash
# Stream and monitor logs
logsmart stream /var/log/nginx/access.log --detect-anomalies

# Get response time metrics
logsmart metrics access.log --timeframe "last hour"

# Find slow requests
logsmart search "response_time > 1000ms" --file access.log
```

## 🏗️ Architecture

```
logsmart/
├── logsmart/
│   ├── __init__.py
│   ├── cli.py              # Click CLI interface
│   ├── ai_provider.py      # AI provider abstractions
│   ├── log_parser.py       # Log parsing engine
│   ├── analyzer.py         # Log analysis engine
│   ├── pattern_detector.py # Pattern recognition
│   ├── anomaly_detector.py # Anomaly detection
│   ├── error_analyzer.py   # Error analysis
│   ├── report_generator.py # Report generation
│   ├── stream_monitor.py   # Real-time streaming
│   └── config.py           # Configuration
├── tests/
├── templates/              # Report templates
├── requirements.txt
├── setup.py
└── README.md
```

## 🧪 Development

```bash
# Clone repo
git clone https://github.com/Everaldtah/Smart-Log-Organiser-.git
cd Smart-Log-Organiser-

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -e .

# Run tests
pytest

# Run locally
logsmart --help
```

## 📝 Log Format Examples

### JSON Format
```json
{"timestamp": "2024-01-01T10:00:00Z", "level": "ERROR", "message": "Database connection failed"}
```

### Syslog Format
```
Jan  1 10:00:00 server app[1234]: ERROR: Connection timeout
```

### Apache Format
```
127.0.0.1 - - [01/Jan/2024:10:00:00 +0000] "GET /api/users HTTP/1.1" 500 42
```

## 🎯 Roadmap

### v0.1.0 (Current)
- ✅ Core log parsing engine
- ✅ AI-powered analysis
- ✅ Pattern detection
- ✅ Anomaly detection
- ✅ Search functionality
- ✅ Report generation

### v0.2.0 (Planned)
- [ ] Real-time dashboard
- [ ] Log aggregation from multiple sources
- [ ] Custom alert rules
- [ ] Integration with Slack/Discord
- [ ] Webhook support

### v0.3.0 (Planned)
- [ ] Machine learning models
- [ ] Predictive analytics
- [ ] Log correlation across services
- [ ] Cloud storage integration
- [ ] Team collaboration features

## 🤝 Contributing

Contributions welcome! Please read our [Contributing Guide](CONTRIBUTING.md).

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI and Anthropic for AI APIs
- Click team for CLI framework
- Rich team for beautiful terminal output

## 📞 Support

- 🐛 [Report Issues](https://github.com/Everaldtah/Smart-Log-Organiser-/issues)
- 💡 [Request Features](https://github.com/Everaldtah/Smart-Log-Organiser-/discussions)

---

Built with ❤️ by [Everald Labs](https://github.com/Everaldtah)

**Star ⭐ this repo if you find it helpful!**
